"""The plan of a costume: the pictures an artist needs, and one page that holds them with the 3D model to turn."""
import base64
import html
import json
import os
from collections import Counter

from . import SKILL, scene, tiny
from dotlib import imageio as IO

VIEWS = {'front': 0.785, 'side': -0.785, 'back': 3.927}         # radians around the figure, from the game view
TILT = -0.16
WORDS = {
    'ko': {'views': {'game': '게임 시점', 'front': '정면', 'side': '옆', 'back': '뒤'}, 'size': '게임 크기', 'draw': '구조도', 'model': '3D 모델',
           'hint': '끌면 돌아갑니다. 부위 단추로 껐다 켤 수 있습니다.', 'colors': '재질과 다섯 톤', 'parts': '부위', 'looks': '색 변형'},
    'en': {'views': {'game': 'Game view', 'front': 'Front', 'side': 'Side', 'back': 'Back'}, 'size': 'Game size', 'draw': 'Structure', 'model': '3D model',
           'hint': 'Drag to turn it. The part buttons switch parts off and on.', 'colors': 'Materials and their five tones', 'parts': 'Parts', 'looks': 'Color looks'},
}
CSS = """
*{box-sizing:border-box}body{margin:0;background:#ece9f2;color:#2c1f52;font:16px/1.6 "Pretendard","Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif;word-break:keep-all}
main{max-width:1180px;margin:0 auto;padding:36px 20px 72px}h1{font-size:2.4rem;line-height:1.15;margin:0}header p{max-width:44em;margin:10px 0 0;font-size:1.1rem}h2{font-size:1.3rem;margin:44px 0 14px}
img{max-width:100%;display:block}.px{image-rendering:pixelated}.panel{background:#dcd8e8;padding:20px}
.top{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:28px;margin-top:28px;align-items:start}.hero{display:flex;justify-content:center}.hero img{height:auto}
.looks,.three{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}.three{grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
figure{margin:0;text-align:center;font-weight:700}figure img{margin:0 auto 6px}dl{display:grid;grid-template-columns:5em 1fr;gap:8px 14px;margin:24px 0 0}dt{font-weight:800}dd{margin:0}
#view3d{width:100%;height:min(70vh,640px);display:block;touch-action:none;cursor:grab}.keys{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 0}
button{font:inherit;font-size:.95rem;padding:7px 14px;border:1.5px solid #2c1f52;background:none;color:inherit;border-radius:6px;cursor:pointer}button[aria-pressed=true]{background:#2c1f52;color:#fff}button:focus-visible{outline:3px solid #ec5a92;outline-offset:2px}
.ramp{display:flex;align-items:center;gap:14px;margin:7px 0}.ramp span{display:flex}.ramp i{width:34px;height:26px}.ramps{display:grid;gap:0 32px;grid-template-columns:repeat(auto-fit,minmax(280px,1fr))}
@media(max-width:760px){.top{grid-template-columns:minmax(0,1fr)}h1{font-size:1.9rem}}
"""


def grid(body, unit=6):
    """A body in grey with coordinates and joints, to read places from: (w, h, pixels)."""
    xs, ys = [x for x, _ in body.dots], [y for _, y in body.dots]
    x0, y0, x1, y1 = min(xs) - 22, min(ys) - 14, max(xs) + 22, max(ys) + 10
    w, h = (x1 - x0) * unit, (y1 - y0) * unit
    px = [(205, 210, 215, 255)] * (w * h)

    def box(x, y, bw, bh, c):
        for j in range(max(0, y), min(h, y + bh)):
            for i in range(max(0, x), min(w, x + bw)):
                px[j * w + i] = c

    put = lambda x, y, c: box(x, y, 1, 1, c)
    for (x, y), c in body.dots.items():
        g = int(105 + 120 * body.light[c])
        box((x - x0) * unit, (y - y0) * unit, unit, unit, (g, g, g, 255))
    for x in range(-(-x0 // 10) * 10, x1, 10):
        box((x - x0) * unit, 0, 1, h, (225, 90, 90, 255))
        tiny.write(put, (x - x0) * unit + 3, 3, x, (170, 20, 20, 255), 2)
    for y in range(-(-y0 // 10) * 10, y1, 10):
        box(0, (y - y0) * unit, w, 1, (100, 130, 235, 255))
        tiny.write(put, 3, (y - y0) * unit + 3, y, (30, 40, 170, 255), 2)
    for a, b in body.joints.values():
        box(int((a - x0 + 0.5) * unit) - 2, int((b - y0 + 0.5) * unit) - 2, 5, 5, (20, 150, 70, 255))
    return w, h, px


def compare(body, figure, path, unit=6):
    """The 3D figure over the body it stands for; returns the share of each that the other covers, and how much of the hips and
    thighs and of the arms is the same part in both: trunk, limb in front or limb behind."""
    parts = {r: (k, k, k) for k, r in enumerate(('torso', 'leg_l', 'leg_r', 'arm_l', 'arm_r', 'skin'), 1)}
    flat = {**{k: '#090909' for k in ('foot_l', 'foot_r', 'ink', 'iris', 'white', 'brow', 'blush')},
            **{k: '#%02x%02x%02x' % c for k, c in parts.items()}}
    files, _ = scene.shoot({**figure, 'rough': flat}, scene.looks_of({'materials': {}}), None, [scene.job('figure'), scene.job('parts', doll='rough')])
    name = {c: r for r, c in parts.items()}
    seen = {p: name.get(c) for p, c in scene.read(files['parts']).items()}
    own, fig = set(body.dots), set(scene.read(files['figure']))
    both, J, limbs = own & fig, body.joints, ('arm_l', 'arm_r')
    legs = {p for p in both if body.region[p] in ('torso', 'leg_l', 'leg_r') and seen.get(p) in ('torso', 'leg_l', 'leg_r') and body.groin
            and body.groin[0][1] - 4 <= p[1] <= (J['crotch'][1] + min(J['knee_l'][1], J['knee_r'][1])) / 2}
    arms = {p for p in both if body.region[p][:4] not in ('head', 'neck', 'hand') and seen.get(p) not in (None, 'skin') and (body.region[p] in limbs or seen.get(p) in limbs)}
    wrong = {p for p in legs | arms if seen[p] != body.region[p]}
    xs, ys = [x for x, _ in own | fig], [y for _, y in own | fig]
    x0, y0, w, h = min(xs) - 3, min(ys) - 3, max(xs) - min(xs) + 7, max(ys) - min(ys) + 7
    px = [(236, 233, 242, 255)] * (w * h)
    for (x, y) in own | fig:
        px[(y - y0) * w + x - x0] = ((240, 190, 40, 255) if (x, y) in wrong else (150, 148, 165, 255) if (x, y) in both
                                     else (224, 72, 96, 255) if (x, y) in own else (70, 130, 220, 255))
    IO.write_png(path, *IO.upscale(w, h, px, unit))
    alike = lambda band: round(1 - len(wrong & band) / len(band), 3)
    return {'body_covered': round(len(both) / len(own), 3), 'figure_on_body': round(len(both) / len(fig), 3),
            **({'hips_and_thighs_alike': alike(legs)} if legs else {}), **({'arms_alike': alike(arms)} if arms else {})}


def eye(body):
    """Where the big drawings look: all of a tall body with room for a hat, the same view as ever for a small one."""
    ys, xs = [y for _, y in body.dots], [x for x, _ in body.dots]
    top, end = min(ys), max(ys)
    return {'x': 57, 'y': 90, 'height': 118} if top >= 45 and end <= 149 else {'x': round((min(xs) + max(xs)) / 2), 'y': round((top - 16 + end + 6) / 2), 'height': max(118, end - top + 30)}


def crop(pic, pad=2):
    xs, ys = [x for x, _ in pic], [y for _, y in pic]
    x0, y0 = min(xs) - pad, min(ys) - pad
    w, h = max(xs) - x0 + pad + 1, max(ys) - y0 + pad + 1
    px = [(0, 0, 0, 0)] * (w * h)
    for (x, y), c in pic.items():
        px[(y - y0) * w + x - x0] = tuple(c[:3]) + (255,)
    return w, h, px


def check(dresser, worn, parts):
    """Numbers to read before looking."""
    pic, skin = worn
    b = dresser.b
    xs, bx = [x for x, _ in pic], [x for x, _ in b.dots]
    seen = Counter(b.region[p] for p in skin if p in b.region)
    n = Counter(b.region.values())
    n.subtract({'hand_' + s: len(dresser.grip(s)) for s in 'lr'})       # covered on purpose, by the thing they hold
    for s in 'lr':
        seen['hand_' + s] -= len(dresser.grip(s) & skin)
    area = sum(parts.values()) or 1
    return {'dots': len(pic), 'width_of_body': round((max(xs) - min(xs) + 1) / (max(bx) - min(bx) + 1), 2),
            'stray_dots': sum(p not in skin and dresser.lone(pic, p) for p in pic), 'colors': len(set(pic.values())),
            'own_dots': {r: f'{seen[r]}/{n[r]}' for r in ('head', 'hand_l', 'hand_r')},
            'outside_body': dresser.outside(pic),
            'part_share': {k: round(v / area, 2) for k, v in sorted(parts.items(), key=lambda q: -q[1])}}


def _uri(path, kind='image/png'):
    with open(path, 'rb') as f:
        return f'data:{kind};base64,' + base64.b64encode(f.read()).decode()


def page(costume, model, figure, looks, files, lang, path, eye):
    T, esc = WORDS[lang], html.escape
    names = {k: (v[0] if isinstance(v, list) else v) for k, v in (costume.get('parts') or {}).items()}
    three = scene.find_three()
    js = lambda p: _uri(p, 'text/javascript')
    with open(os.path.join(three, 'three.module.js'), encoding='utf-8') as f:       # the module build reads its core by a relative name
        main = f.read().replace("'./three.core.js'", "'three/core'").replace('"./three.core.js"', '"three/core"')
    imports = {'three': 'data:text/javascript;base64,' + base64.b64encode(main.encode()).decode(), 'three/core': js(os.path.join(three, 'three.core.js')), 'costume': js(model)}
    imports.update({'dot3d/' + n: js(os.path.join(SKILL, 'three', n + '.js')) for n in ('rig', 'kit', 'look', 'doll', 'stage')})
    views = [[T['views']['game'], 0, 0]] + [[T['views'][k], t, TILT] for k, t in VIEWS.items()]
    data = {'spec': figure, 'looks': looks, 'ground': '#ece9f2', 'parts': [[k, n] for k, n in names.items()], 'views': {**eye, 'list': views}}
    img = lambda f, alt, extra='': f'<img src="{_uri(f)}" alt="{esc(alt)}"{extra}>'
    with open(os.path.join(SKILL, 'three', 'viewer.js'), encoding='utf-8') as f:
        viewer = f.read()
    more = ''.join(f'<figure class="panel">{img(files["look"][n][1], n)}{esc(n)}</figure>' for n in list(looks)[1:])
    text = ''.join(f'<dt>{esc(v[0])}</dt><dd>{esc(v[1])}</dd>' for v in (costume.get('parts') or {}).values() if isinstance(v, list))
    ramps = ''.join(f'<div class="ramp"><span>{"".join(f"<i style=background:{c}></i>" for c in r)}</span>{esc(k)}</div>' for k, r in next(iter(looks.values())).items() if k in costume['materials'] and k != 'body')
    title = esc(costume.get('title') or costume['name'])
    out = f'''<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{CSS}</style>
<script type="importmap">{json.dumps({"imports": imports})}</script></head><body><main>
<header><h1>{title}</h1><p>{esc(costume.get("concept", ""))}</p></header>
<div class="top"><div class="hero panel">{img(files["big"], title)}</div><div>
<div class="looks">{more}<figure class="panel">{img(files["worn"], T["size"], ' class="px"')}{T["size"]}</figure></div><dl>{text}</dl></div></div>
<h2>{T["draw"]}</h2><div class="three">{"".join(f'<figure>{img(files["view_" + k], T["views"][k])}{T["views"][k]}</figure>' for k in VIEWS)}</div>
<h2>{T["model"]}</h2><p>{T["hint"]}</p><canvas id="view3d"></canvas><div class="keys" id="views"></div><div class="keys" id="looks3d"></div><div class="keys" id="parts3d"></div>
<h2>{T["colors"]}</h2><div class="ramps">{ramps}</div>
</main><script>window.DOT3D={json.dumps(data, ensure_ascii=False)}</script><script type="module">{viewer}</script></body></html>'''
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)
