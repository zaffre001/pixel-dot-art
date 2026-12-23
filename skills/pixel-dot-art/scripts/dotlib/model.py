"""Reference models: a figure or a place is first built in three dimensions (three.js), then drawn from that model in dots.

build()     opens the model file in Chrome without a window, and saves what each dot of each view shows (part, facing, nearness, folds) as NAME.ref
Reference   reads a NAME.ref; its views put their parts into a Frame (dotlib/lit.py). This half needs nothing but Python

The model gives form, overlap and depth. Colours, tones and everything smaller than two dots (eyes, a mouth, rivets) are still decided in the drawing script.
"""
import base64
import glob
import http.server
import json
import math
import os
import re
import secrets
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import zlib

from .cel import groups
from .lit import BASE, SHADE, Shape, unit

KIT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'model')
MODULES = {'three': 'vendor/three.module.min.js', 'orbit': 'vendor/OrbitControls.js', 'solid': 'solid.js', 'body': 'body.js', 'scene': 'scene.js', 'page': 'page.js', 'viewer': 'viewer.js'}


# ---- reading a model ---------------------------------------------------------------------------------------------------------
class Reference:
    """Reference(__file__) reads the .ref with the name of the script; ref['lift'] is one view."""

    def __init__(self, path):
        path = os.path.splitext(os.path.abspath(path))[0] + '.ref'
        if not os.path.exists(path):
            raise SystemExit(f'{path} not found -- build it first: dot.py model {os.path.splitext(path)[0]}.js')
        with open(path, 'rb') as f:
            raw = zlib.decompress(f.read())
        n = struct.unpack('<I', raw[:4])[0]
        self.head, self.body = json.loads(raw[4:4 + n]), raw[4 + n:]

    def __getitem__(self, name):
        if name not in self.head:
            raise SystemExit(f'the model has no view {name!r}; it has: {", ".join(self.head)}')
        return View(self.head[name], self.body)

    def __iter__(self):
        return iter(self.head)


class View:
    """One picture of a model. w, h: its size.   parts: names.   px: {(x, y): (part number, facing, nearness, fold)}"""

    def __init__(self, head, body):
        self.w, self.h, self.marks, self.info = head['w'], head['h'], head['marks'], head['parts']
        self.parts = [p[0] for p in self.info]
        n, o = self.w * self.h, head['at']
        ids, nx, ny, near, fold = (list(struct.unpack_from(f'<{n}{c}', body, o + n * k)) for k, c in ((0, 'B'), (1, 'b'), (2, 'b'), (3, 'H'), (5, 'b')))
        self.px, ids = {}, _pinholes(bytearray(ids), self.w, self.h, {i + 1 for i, p in enumerate(self.info) if p[2]}, (nx, ny, near, fold))
        for i, k in enumerate(ids):
            if k:
                a, b = nx[i] / 127, ny[i] / 127
                self.px.setdefault(self.parts[k - 1], {})[i % self.w, i // self.w] = ((a, b, math.sqrt(max(0., 1 - a * a - b * b))), near[i] / 32, fold[i] / 50)

    def put(self, f, mats, look=None, only=None, dx=0, dy=0, base=20):
        """Put every part of the view into the Frame f, moved by (dx, dy).
        mats: {name in the model: Mat}.   only: the parts to put (names, or the group in front of the '/').
        look: {part: settings}; for a part of a group 'smith/apron' counts before 'apron', and '*' is for all. Settings:
          fold    how deep a crease must be to be drawn as a dark line (0 = none; figures .55, places none)
          crease  how many tones darker that line is (1)          soft   how often the form is smoothed first (cloth 1-6)
          join    a part it belongs to: no shadow between them    line   draw an outline (figures yes, places no)
          far    1-3: a far arm or leg, a layer behind (Frame.put)  top, wide, flat as in Frame.put
          calm, sheen   a face; the hair of a head               lines  how long a crease must be to be drawn (hair 5, others none): these three only in the simple way (cel.py)
          and off, thick, least, face, texture, fix, tone, mat as in Frame.put; off may be a number or fn(x, y)"""
        look, self.base = look or {}, base
        for name, mat, figure in self.info:
            if name not in self.px or only and not {name, name.split('/')[0]} & set(only):
                continue
            k = {**look.get('*', {}), **look.get(name.split('/')[-1], {}), **look.get(name, {})}
            got = self.px[name]
            fold = k.pop('fold', .55 if figure else 0)
            cut, soft = _thin(got, fold) if fold else (), k.pop('soft', 0)
            calm, sheen, lines = k.pop('calm', False), k.pop('sheen', False), k.pop('lines', None)
            if f.simple:                                                                # cel.py finds the large form by itself and draws only long creases
                lines = (5 if getattr(k.get('mat') or mats[mat], 'kind', '') == 'hair' else 0) if lines is None else lines
                cut, soft = {q for g in groups(cut) if lines and len(g) >= lines for q in g}, 0
                k.update(calm=calm, sheen=sheen)
            form = _smooth(got, soft)
            crease, off, line, m = k.pop('crease', 1), k.pop('off', 0), k.pop('line', figure), k.pop('mat', None) or mats[mat]
            join = k.pop('join', name)
            if join != name and '/' in name and '/' not in join:
                join = name.split('/')[0] + '/' + join
            f.put(Shape({(x + dx, y + dy): n for (x, y), n in form.items()}), m, near=lambda x, y: got[x - dx, y - dy][1] + base, part=join, actor=line, figure=name.split('/')[0] if figure else name if line else None,
                  off=lambda x, y: (off(x, y) if callable(off) else off) - (crease if (x - dx, y - dy) in cut else 0), **{'thick': 9, **k})
        return f

    def at(self, mark):
        """the dot of a mark; for a mark with several points a list of them. (Marks also know how near they are: see self.marks)"""
        def dot(p):
            return (math.floor(p[0]), math.floor(p[1])) if isinstance(p[0], (int, float)) else [dot(q) for q in p]
        return dot(self.marks[mark])

    def side(self, mark, day, dx=0, dy=0):
        """fn(x, y) -> how many dots a place lies off a long axis (a mark of two points or more), + on the side of the light.
        A blade, a feather, a leaf or a scale is split along it: one half light, the other in shade."""
        (x0, y0), (x1, y1) = self.marks[mark][0][:2], self.marks[mark][-1][:2]
        d = math.hypot(x1 - x0, y1 - y0) or 1
        a, b = (y1 - y0) / d, (x0 - x1) / d
        if a * day.key[0] + b * day.key[1] < 0:
            a, b = -a, -b
        return lambda x, y: (x + .5 - dx - x0) * a + (y + .5 - dy - y0) * b

    def facing(self, part, soft=0):
        """{(x, y): direction the surface faces}, to lay tones that the light alone does not make (glass, jelly)"""
        return _smooth(self.px[part], soft)

    def glint(self, f, part, mat, rows=('w',), step=BASE, dx=0, dy=0):
        """A reflection: laid where the surface throws the key light at the viewer. Metal, wet and glazed things; a few are enough."""
        half = unit((f.day.key[0], f.day.key[1], f.day.key[2] + 1))
        if part in self.px:
            x, y = max(sorted(self.px[part]), key=lambda q: round(sum(a * b for a, b in zip(self.px[part][q][0], half)), 2) + .001 * self.px[part][q][1])
            f.dots(x + dx, y + dy, rows, {'w': (mat, step)})

    def along(self, pts, part):
        """the dots of a part that a line through the points of a mark runs over, as far as they can be seen from here"""
        out = []
        for (x0, y0, z0), (x1, y1, z1) in zip(pts, pts[1:]):
            n = max(1, math.ceil(max(abs(x1 - x0), abs(y1 - y0))))
            for i in range(n + 1):
                t = i / n
                q, z = (math.floor(x0 + (x1 - x0) * t), math.floor(y0 + (y1 - y0) * t)), z0 + (z1 - z0) * t
                if q in self.px.get(part, ()) and z > self.px[part][q][1] - 1.4 and q not in out:
                    out.append(q)
        return out

    def line(self, f, pts, part, mat, step=SHADE, dx=0, dy=0):
        """A line of one tone on the surface of a part, through the points of a mark."""
        for x, y in self.along(pts, part):
            f.dots(x + dx, y + dy, ['k'], {'k': (mat, step)})

    def fingers(self, f, mark, part, dx=0, dy=0):
        """The lines between four fingers, one tone darker than the skin they lie on. Where a finger is under two dots wide only the outer
        two are drawn, under one dot none: lines without room between them turn a hand into a dark lump."""
        gaps = self.marks[mark]
        room = math.dist(gaps[0][1][:2], gaps[1][1][:2])
        for x, y in {q for g in (gaps if room >= 2 else gaps[::2] if room >= 1 else ()) for q in self.along(g if room >= 2 else g[1:], part)}:
            f.off[(y + dy) * f.w + x + dx] -= 1


def _pinholes(ids, w, h, figure, planes, most=3):
    """Where a figure lets one to three dots of what is behind it shine through, the hole closes: at this size it looks like a stray dot."""
    for i in range(w * h):
        if ids[i] in figure or i % w == 0 or not (ids[i - 1] in figure and i >= w and ids[i - w] in figure):
            continue                                                                    # a hole is met first at its top left dot
        hole, edge, todo = {i}, [], [i]
        while todo and len(hole) <= most:
            q = todo.pop()
            x, y = q % w, q // w
            if x in (0, w - 1) or y in (0, h - 1):
                hole = range(most + 1)                                                  # open to the border of the picture
                break
            for r in (q - 1, q + 1, q - w, q + w):
                if ids[r] in figure:
                    edge.append(r)
                elif r not in hole:
                    hole.add(r)
                    todo.append(r)
        if len(hole) <= most:
            back = min(edge, key=lambda r: planes[2][r])                                # the part that lies farthest back shows in the gap
            for q in hole:
                ids[q] = ids[back]
                for k, plane in enumerate(planes):
                    plane[q] = plane[back]
    return ids


def _thin(px, limit):
    """creases one dot wide: only the deepest dot across the fold"""
    def deep(x, y):
        return px[x, y][2] if (x, y) in px else 0
    return {(x, y) for x, y in px if deep(x, y) < -limit and (deep(x, y) <= min(deep(x - 1, y), deep(x + 1, y)) or deep(x, y) <= min(deep(x, y - 1), deep(x, y + 1)))}


def _smooth(px, times):
    n = {q: v[0] for q, v in px.items()}
    for _ in range(times):
        new = {}
        for (x, y), v in n.items():
            z, s = px[x, y][1], [0, 0, 0]
            for q in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
                if q in n and abs(px[q][1] - z) < 3:
                    s = [a + b for a, b in zip(s, n[q])]
            new[x, y] = unit(s)
        n = new
    return n


# ---- building a model ----------------------------------------------------------------------------------------------------------
def find_chrome():
    """Chrome, Chromium or Edge. The environment variable CHROME names another one."""
    home = os.path.expanduser('~')
    names = [os.environ.get('CHROME'), 'google-chrome', 'google-chrome-stable', 'chromium', 'chromium-browser', 'chrome', 'microsoft-edge', 'msedge']
    for n in names:
        if n and (shutil.which(n) or os.path.exists(n)):
            return shutil.which(n) or n
    places = ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
              '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', home + '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']
    for root in (os.environ.get(k) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')):
        if root:
            places += [os.path.join(root, 'Google', 'Chrome', 'Application', 'chrome.exe'), os.path.join(root, 'Microsoft', 'Edge', 'Application', 'msedge.exe')]
    for cache in (home + '/.cache/ms-playwright', home + '/Library/Caches/ms-playwright', os.path.join(os.environ.get('LOCALAPPDATA', home), 'ms-playwright')):
        places += sorted(glob.glob(cache + '/chromium-*/chrome-*/chrome*') + glob.glob(cache + '/chromium-*/chrome-*/*.app/Contents/MacOS/*'), reverse=True)
    return next((p for p in places if os.path.isfile(p) and os.access(p, os.X_OK)), None)


def build(path, only=None, wait=120):
    """Open the model file in Chrome and read every view (or the one called `only`). -> ({view: head}, bytes, {view: sheet png})"""
    chrome = find_chrome()
    if not chrome:
        raise SystemExit('no Chrome, Chromium or Edge found. Install one, or name it in the environment variable CHROME. '
                         'Without it a picture can still be drawn from shapes alone (references/model.md, last section), and an existing .ref can still be painted.')
    here, name, key = os.path.dirname(os.path.abspath(path)), os.path.basename(path), secrets.token_hex(8)
    got, done, views = [], threading.Event(), {}
    maps = {k: f'/{key}/kit/{v}' for k, v in MODULES.items()}
    html = (f'<!doctype html><meta charset="utf-8"><script type="importmap">{json.dumps({"imports": maps})}</script><script type="module">'
            "const fail = (e) => fetch('fail', { method: 'POST', body: JSON.stringify(String(e && (e.stack || e.message) || e)) });"
            "addEventListener('unhandledrejection', (e) => fail(e.reason)); addEventListener('error', (e) => fail(e.error || e.message));"
            f"import('page').then((p) => p.run({json.dumps(f'/{key}/work/{name}')}, {json.dumps(only)})).catch(fail);</script>")

    class Desk(http.server.BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            p = self.path.split('?')[0].split('/')
            root = {'kit': KIT, 'work': here}.get(p[2]) if len(p) > 3 and p[1] == key else None
            file = os.path.realpath(os.path.join(root, *p[3:])) if root else None
            if self.path == f'/{key}/':
                body, kind = html.encode(), 'text/html'
            elif file and file.endswith('.js') and file.startswith(os.path.realpath(root) + os.sep) and os.path.isfile(file):
                body, kind = open(file, 'rb').read(), 'text/javascript'
            else:
                return self.send_error(404)
            self.send_response(200)
            self.send_header('Content-Type', kind + '; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_POST(self):
            body = self.rfile.read(int(self.headers['Content-Length']))
            if not self.path.startswith(f'/{key}/'):
                return self.send_error(404)
            got.append((self.path.split('/')[-1], json.loads(body)))
            self.send_response(204)
            self.end_headers()
            if got[-1][0] != 'view':
                done.set()

    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Desk)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    room = tempfile.mkdtemp(prefix='dot-model-')
    flags = ['--headless=new', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--no-proxy-server', '--user-data-dir=' + room,
             '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']     # drawn by the processor, so that the graphics card makes no difference
    if hasattr(os, 'geteuid') and os.geteuid() == 0:
        flags.append('--no-sandbox')                                          # in a container run by root Chrome does not start otherwise; only our own files are opened
    with open(os.path.join(room, 'log'), 'w+', encoding='utf-8', errors='replace') as log:
        p = subprocess.Popen([chrome, *flags, f'http://127.0.0.1:{server.server_port}/{key}/'], stdout=log, stderr=subprocess.STDOUT)
        try:
            for _ in range(wait * 5):
                if done.wait(.2) or p.poll() not in (None, 0):
                    break
        finally:
            p.terminate()
            try:
                p.wait(5)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            server.shutdown()
            server.server_close()
        log.seek(0)
        said = log.read()[-1500:]
    shutil.rmtree(room, ignore_errors=True)
    if not got or got[-1][0] != 'done':
        raise SystemExit(f'{path}: ' + (got[-1][1].replace(f'http://127.0.0.1:{server.server_port}/{key}/', '') if got and got[-1][0] == 'fail' else f'the browser gave no answer.\n{said}'))
    body, sheets = b'', {}
    for _, v in got[:-1]:
        views[v['name']] = {'w': v['w'], 'h': v['h'], 'at': len(body), 'parts': v['parts'], 'marks': v['marks']}
        body += b''.join(base64.b64decode(b) for b in v['planes'])
        sheets[v['name']] = base64.b64decode(v['sheet'])
        print(f"{v['name']}: {v['w']}x{v['h']}, {len(v['parts'])} parts, {v['faces']} faces, model {v['ms'][0]} ms, reading {v['ms'][1]} ms")
    if not views:
        raise SystemExit(f'{path} has no view {only!r}')
    return views, body, sheets


def save(path, views, body):
    head = json.dumps(views, separators=(',', ':'), ensure_ascii=False).encode()
    with open(path, 'wb') as f:
        f.write(zlib.compress(struct.pack('<I', len(head)) + head + body, 9))


def viewer(path, out):
    """one page that holds the model and everything it needs; it opens without a server"""
    here, mods, queue = os.path.dirname(os.path.abspath(path)), {}, []

    def local(name, base):
        file = os.path.normpath(os.path.join(base, name))
        key = 'work/' + os.path.relpath(file, here).replace(os.sep, '/')
        if key not in mods:
            mods[key] = None
            queue.append((key, file))
        return key
    start = local(os.path.basename(path), here)
    while queue:
        key, file = queue.pop()
        with open(file, encoding='utf-8') as f:
            mods[key] = re.sub(r"""(from\s*|import\s*\(\s*|import\s+)(['"])(\.[^'"]*)\2""", lambda m, b=os.path.dirname(file): m[1] + "'" + local(m[3], b) + "'", f.read())
    for k, v in MODULES.items():
        if k != 'page':
            with open(os.path.join(KIT, v), encoding='utf-8') as f:
                mods[k] = f.read()
    maps = {k: 'data:text/javascript;base64,' + base64.b64encode(v.encode()).decode() for k, v in mods.items()}
    title = os.path.splitext(os.path.basename(path))[0]
    with open(out, 'w', encoding='utf-8') as f:
        f.write(f"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>html,body{{margin:0;height:100%;overflow:hidden;background:#d8e2e8;color:#22283a;font:15px/1.4 system-ui,sans-serif}}canvas{{display:block;width:100vw;height:100vh;touch-action:none}}
nav{{position:fixed;left:12px;right:12px;bottom:12px;display:flex;flex-wrap:wrap;gap:6px}}button{{font:inherit;min-height:40px;padding:0 14px;border:1px solid #22283a55;border-radius:6px;background:#f6f8fa;color:inherit;cursor:pointer}}
button[aria-pressed=true]{{background:#22283a;color:#fff}}button:focus-visible{{outline:3px solid #d9822b;outline-offset:2px}}#wait{{position:fixed;inset:0;display:grid;place-items:center}}</style>
<canvas id="c" aria-label="{title}: drag to turn"></canvas><div id="wait">...</div><nav id="nav"></nav>
<script type="importmap">{json.dumps({'imports': maps})}</script><script type="module">import {{ views }} from '{start}'; import {{ open }} from 'viewer'; open(views);</script>""")


def main(args):
    views, body, sheets = build(args.model, args.view)
    stem = os.path.splitext(args.model)[0]
    if not args.view:                                  # a single view is only a look; the .ref always holds all of them
        save(stem + '.ref', views, body)
        print('->', stem + '.ref')
    os.makedirs(args.out, exist_ok=True)
    for name, png in sheets.items():
        file = os.path.join(args.out, f'{os.path.basename(stem)}_{name}_model.png')
        with open(file, 'wb') as f:
            f.write(png)
        print('->', file)
    if args.viewer:
        file = os.path.join(args.out, os.path.basename(stem) + '_model.html')
        viewer(args.model, file)
        print('->', file)
    sys.stdout.flush()
