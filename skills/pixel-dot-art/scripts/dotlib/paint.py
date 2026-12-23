"""Lit pixel painter -- the default way this skill draws.

You place shapes (which dots), give each a form (which way it faces) and a
material (what it is made of). Light is computed from that, never painted, and
always lands in a few hard-edged tones: no gradients, no outlines.

    c = Canvas(80, 80)
    c.add(ellipse(40, 40, 18, 18), Matte('#c8281e', shiny=.5))
    c.save('apple', 'out/')

Colours are free (any #hex). The colour you give a material is the colour its
lit side shows; shadow, light and bounce tones follow from the Light.
Python standard library only.
"""
import json
import math
import os

from . import imageio as IO
from .color import rgb_to_oklab


# ---- colour (linear light) -------------------------------------------------
def lin(c):
    """'#rrggbb' (or an already linear tuple) -> linear rgb"""
    if not isinstance(c, str):
        return tuple(c)
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)


def to_rgb(c):
    out = []
    for x in c:
        x = min(1., max(0., x))
        out.append(int(round(255 * (x * 12.92 if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))))
    return tuple(out)


def mul(a, b):
    return tuple(x * y for x, y in zip(a, b))


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(lin(a), lin(b)))


def vivid(c, k):
    """push a colour away from grey"""
    g = lum(c)
    return tuple(max(0., g + (x - g) * k) for x in c)


def lum(c):
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.
    return tuple(x / n for x in v)


# ---- shapes ----------------------------------------------------------------
class Shape:
    """A set of dots, each with the direction its surface faces (x right, y down, z to the viewer)."""

    def __init__(self, px=None):
        self.px = px or {}

    def __or__(self, o):
        return Shape({**self.px, **o.px})

    def __and__(self, o):
        return Shape({p: n for p, n in self.px.items() if p in o.px})

    def __sub__(self, o):
        return Shape({p: n for p, n in self.px.items() if p not in o.px})

    def __contains__(self, p):
        return p in self.px

    def where(self, fn):
        return Shape({p: n for p, n in self.px.items() if fn(p[0] + .5, p[1] + .5)})

    def shift(self, dx, dy):
        return Shape({(x + dx, y + dy): n for (x, y), n in self.px.items()})

    def bend(self, fn):
        """fn(x, y) -> (dx, dy) added to the facing: folds, dents, ridges"""
        out = {}
        for (x, y), n in self.px.items():
            d = fn(x + .5, y + .5)
            out[x, y] = unit((n[0] + d[0], n[1] + d[1], n[2]))
        return Shape(out)

    def tilt(self, dx, dy):
        return self.bend(lambda x, y: (dx, dy))

    def box(self):
        xs = [p[0] for p in self.px]
        ys = [p[1] for p in self.px]
        return min(xs), min(ys), max(xs) + 1, max(ys) + 1

    # -- forms: how the surface turns
    def ball(self, cx=None, cy=None, rx=None, ry=None):
        x0, y0, x1, y1 = self.box()
        cx, cy = (x0 + x1) / 2 if cx is None else cx, (y0 + y1) / 2 if cy is None else cy
        rx, ry = rx or (x1 - x0) / 2, ry or (y1 - y0) / 2
        out = {}
        for x, y in self.px:
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            r = math.hypot(u, v)
            if r > .98:
                u, v, r = u * .98 / r, v * .98 / r, .98
            out[x, y] = (u, v, math.sqrt(1 - r * r))
        return Shape(out)

    def tube(self, lean=0., belly=.45):
        """round left to right: torsos, skirts, boots, necks. belly bows it a little top to bottom,
        so tone edges run diagonally instead of as upright stripes"""
        rows = {}
        for x, y in self.px:
            a, b = rows.get(y, (x, x))
            rows[y] = (min(a, x), max(b, x))
        ys = sorted(rows)
        out = {}
        for x, y in self.px:
            near = [rows[k] for k in range(y - 2, y + 3) if k in rows]
            a = sum(r[0] for r in near) / len(near)
            b = sum(r[1] for r in near) / len(near) + 1
            u = max(-.98, min(.98, (x + .5 - (a + b) / 2) / max(.5, (b - a) / 2)))
            v = lean + belly * (2 * (y - ys[0] + .5) / len(ys) - 1)
            out[x, y] = unit((u, v, math.sqrt(1 - u * u)))
        return Shape(out) if ys else self

    def puff(self, edge=None):
        """rises from the outline like a cushion; edge = width of the rounded rim in dots"""
        d = _distance(self.px)
        R = edge or max(d.values(), default=1)
        h = {p: math.sqrt(max(0., 1 - (1 - min(v / R, 1)) ** 2)) * R for p, v in d.items()}
        for _ in range(2):
            h = {(x, y): (h[x, y] + h.get((x + 1, y), 0) + h.get((x - 1, y), 0)
                          + h.get((x, y + 1), 0) + h.get((x, y - 1), 0)) / 5 for x, y in h}
        return Shape({(x, y): unit(((h.get((x - 1, y), 0) - h.get((x + 1, y), 0)) / 2,
                                    (h.get((x, y - 1), 0) - h.get((x, y + 1), 0)) / 2, .9)) for x, y in h})

    def flat(self, nx=0., ny=0.):
        n = unit((nx, ny, math.sqrt(max(.05, 1 - nx * nx - ny * ny))))
        return Shape({p: n for p in self.px})


def _distance(px):
    big = 1e9
    d = {}
    for x, y in sorted(px, key=lambda p: (p[1], p[0])):
        d[x, y] = min(d.get((x - 1, y), 0) + 1, d.get((x, y - 1), 0) + 1,
                      d.get((x - 1, y - 1), 0) + 1.414, d.get((x + 1, y - 1), 0) + 1.414, big)
    for x, y in sorted(px, key=lambda p: (-p[1], -p[0])):
        d[x, y] = min(d[x, y], d.get((x + 1, y), 0) + 1, d.get((x, y + 1), 0) + 1,
                      d.get((x + 1, y + 1), 0) + 1.414, d.get((x - 1, y + 1), 0) + 1.414)
    return {p: v - .5 for p, v in d.items()}


def _fill(poly):
    """dots at least half covered by a polygon"""
    cov = {}
    sub = 5
    y0, y1 = math.floor(min(p[1] for p in poly)), math.ceil(max(p[1] for p in poly))
    for row in range(y0 * sub, y1 * sub):
        y = (row + .5) / sub
        xs = sorted((x2 - x1) * (y - ya) / (yb - ya) + x1
                    for (x1, ya), (x2, yb) in zip(poly, poly[1:] + poly[:1]) if (ya > y) != (yb > y))
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(math.floor(a), math.ceil(b)):
                c = min(b, x + 1) - max(a, x)
                if c > 0:
                    k = (x, row // sub)
                    cov[k] = cov.get(k, 0) + c
    return {p: (0., 0., 1.) for p, c in cov.items() if c >= sub / 2}


def curve(pts, closed=True, n=8):
    """smooth line through the points; (x, y, 0) makes that point a sharp corner"""
    m = len(pts)
    out = []
    for i in range(m if closed else m - 1):
        p0, p1, p2, p3 = (pts[(i + k) % m] if closed else pts[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        s1 = p1[2] if len(p1) > 2 else 1
        s2 = p2[2] if len(p2) > 2 else 1
        for k in range(n):
            t = k / n
            a, b, c, d = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2
            out.append(tuple(a * p1[j] + b * s1 * (p2[j] - p0[j]) / 2 + c * p2[j] + d * s2 * (p3[j] - p1[j]) / 2
                             for j in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1][:2]))
    return out


def blob(pts):
    """smooth closed outline (default form: puff)"""
    return Shape(_fill(curve(pts))).puff()


def poly(pts):
    """straight-edged outline, facing the viewer"""
    return Shape(_fill([tuple(p[:2]) for p in pts]))


def rect(x, y, w, h):
    return poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])


def ellipse(cx, cy, rx, ry, rot=0.):
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    s = _fill([(cx + rx * math.cos(t) * ca - ry * math.sin(t) * sa, cy + rx * math.cos(t) * sa + ry * math.sin(t) * ca)
               for t in (k * math.pi / 24 for k in range(48))])
    k = min(rx, ry)
    out = {}
    for x, y in s:
        dx, dy = x + .5 - cx, y + .5 - cy
        u, v = (dx * ca + dy * sa) / rx, (-dx * sa + dy * ca) / ry
        z = math.sqrt(max(.02, 1 - u * u - v * v))
        out[x, y] = unit((k * (u / rx * ca - v / ry * sa), k * (u / rx * sa + v / ry * ca), z))
    return Shape(out)


def limb(pts, smooth=True):
    """thick stroke through (x, y, width): arms, legs, tails, stems"""
    if smooth and len(pts) > 2:
        line = curve([p[:2] for p in pts], closed=False)
        ws = []
        for a, b in zip(pts, pts[1:]):
            ws += [a[2] + (b[2] - a[2]) * k / 8 for k in range(8)]
        ws.append(pts[-1][2])
        line = [(x, y, w) for (x, y), w in zip(line, ws)]
    else:
        line = [tuple(p) for p in pts]
    out = {}
    x0, x1 = min(p[0] - p[2] for p in line), max(p[0] + p[2] for p in line)
    y0, y1 = min(p[1] - p[2] for p in line), max(p[1] + p[2] for p in line)
    for y in range(math.floor(y0), math.ceil(y1)):
        for x in range(math.floor(x0), math.ceil(x1)):
            best = None
            for (ax, ay, aw), (bx, by, bw) in zip(line, line[1:]):
                dx, dy = bx - ax, by - ay
                t = min(1., max(0., ((x + .5 - ax) * dx + (y + .5 - ay) * dy) / ((dx * dx + dy * dy) or 1.)))
                r = (aw + (bw - aw) * t) / 2
                u, v = (x + .5 - ax - dx * t) / r, (y + .5 - ay - dy * t) / r
                q = u * u + v * v
                if best is None or q < best[0]:
                    best = (q, u, v)
            if best[0] <= 1:
                out[x, y] = unit((best[1], best[2], math.sqrt(max(.02, 1 - best[0]))))
    return Shape(out)


# ---- light -----------------------------------------------------------------
class Light:
    """key: the lamp or sun (upper left). sky: the light that fills shadows. ground: light thrown back up."""

    def __init__(self, key='#fff3dc', sky='#93a4ee', ground='#d79a72', direction=(-.58, -.62, .53), ambient=.40):
        self.dir = unit(direction)
        k, s, g = lin(key), lin(sky), lin(ground)
        self.key = tuple(x / lum(k) for x in k)
        self.sky = tuple(x / lum(s) for x in s)
        self.ground = tuple(x / lum(g) for x in g)
        self.ambient = ambient

    def tone(self, color, key, sky, ground=0.):
        e = tuple(key * a + sky * b + ground * c for a, b, c in zip(self.key, self.sky, self.ground))
        return mul(lin(color), e)


# ---- materials -------------------------------------------------------------
DEEP, SHADE, BOUNCE, SKYLIT, HALF, BASE, LIT, GLINT = range(8)


class Matte:
    """cloth, skin, wood, fruit. shiny 0..1 adds a small glint. warm: light glowing through at the shadow edge (skin)."""

    def __init__(self, color, shiny=0., warm=0., soft=False):
        self.color, self.shiny, self.warm, self.soft = lin(color), shiny, warm, soft

    def tones(self, L):
        a, m = self.color, L.ambient
        t = {DEEP: L.tone(a, .02, m * .52), SHADE: L.tone(a, .05, m * .95), BOUNCE: L.tone(a, .07, m * .75, m * .75),
             SKYLIT: L.tone(a, .10, m * 1.35), HALF: L.tone(a, .42, m * .8), BASE: L.tone(a, .86, .14),
             LIT: L.tone(a, 1.16, .16)}
        # a shadow is not the colour plus grey: light bouncing inside the material keeps it rich
        rich = tuple(x ** 1.5 for x in a)
        for k, v in ((DEEP, .20), (SHADE, .42), (BOUNCE, .50), (SKYLIT, .52), (HALF, .66)):
            t[k] = mix(t[k], tuple(v * x for x in rich), .55)
        if self.warm:
            for k, w in ((SHADE, .5), (BOUNCE, .5), (SKYLIT, .4), (HALF, 1.), (DEEP, .3)):
                t[k] = tuple(x + self.warm * w * y for x, y in zip(t[k], mul(a, (.34, .07, .05))))
        t[LIT] = mix(t[LIT], mul((1, 1, 1), L.key), .04)
        t[GLINT] = mix(t[LIT], tuple(min(1.1, x) for x in L.key), .45 + .5 * self.shiny)
        return t

    def index(self, n, nl, shadow, L):
        if shadow or nl < .16:
            if shadow and nl < -.05:
                return DEEP
            if n[1] > .55:
                return BOUNCE
            return SKYLIT if n[1] < -.38 else SHADE
        if nl < .40:
            return HALF
        if self.shiny and nl > 1 - .035 - .05 * self.shiny:
            return GLINT
        return LIT if nl > (.90 if not self.soft else .97) else BASE


class Hair(Matte):
    """locks of hair: calm tones, so that strands read as planes and not as stripes"""

    def index(self, n, nl, shadow, L):
        if nl < (.34 if shadow else .02):
            return SHADE
        if shadow or nl < .36:
            return HALF
        return LIT if nl > .88 else BASE

    def tones(self, L):
        t = super().tones(L)
        t[HALF] = mix(t[HALF], t[BASE], .35)
        t[SHADE] = mix(t[SHADE], t[HALF], .42)
        return t


class Metal(Matte):
    """polished metal: strong contrast, a dark band where it turns, then light again from the ground"""

    def __init__(self, color, shiny=1.):
        super().__init__(color, shiny)

    def tones(self, L):
        a, m = self.color, L.ambient
        t = super().tones(L)
        t.update({DEEP: L.tone(a, .01, m * .30), SHADE: L.tone(a, .02, m * .55), HALF: L.tone(a, .10, m * 1.55),
                  BOUNCE: L.tone(a, .12, m * .7, m * 1.3), SKYLIT: L.tone(a, .25, m * 1.9),
                  LIT: mix(L.tone(a, 1.1, .3), L.sky, .22)})
        t[GLINT] = mix(t[LIT], tuple(min(1.1, x) for x in L.key), .9)
        return t

    def index(self, n, nl, shadow, L):
        if shadow:
            return DEEP if nl < .2 else SHADE
        if nl > .945:
            return GLINT
        if nl > .76:
            return LIT
        if nl > .42:
            return BASE
        if nl > .20:
            return HALF
        if nl > -.22:
            return SHADE
        return BOUNCE


class Ramp:
    """free colour list picked by fn(x, y, normal) -> 0..1. For what lights itself or lets light through:
    jelly, liquid, glass, flames, skies."""

    def __init__(self, colors, fn, shade=.45):
        self.colors, self.fn, self.shade = [lin(c) for c in colors], fn, shade

    def tones(self, L):
        t = dict(enumerate(self.colors))
        for i, c in enumerate(self.colors):
            t[100 + i] = mul(c, tuple(self.shade * x for x in L.sky)) if self.shade < 1 else c
        return t

    def at(self, x, y, n, shadow):
        i = min(len(self.colors) - 1, max(0, int(self.fn(x + .5, y + .5, n) * len(self.colors))))
        return 100 + i if shadow and self.shade < 1 else i


class Flat(Ramp):
    """one unlit colour"""

    def __init__(self, color):
        super().__init__([color], lambda x, y, n: 0, shade=1)


# ---- canvas ----------------------------------------------------------------
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))


class Canvas:
    def __init__(self, w, h, light=None, bg=None):
        self.w, self.h = w, h
        self.light = light or Light()
        self.bg = bg                      # None (transparent) | '#hex' | fn(x, y) -> '#hex' or None
        self.layers = []
        self.marks = {}

    def add(self, shape, material, group=None, cast=2, light=0., shade=None, rim=0.):
        """Later shapes are in front. Shapes of one group do not shade each other.
        cast: length in dots of the shadow it throws on what is behind. light: brighten or darken (-.3 .. .3).
        shade: a Shape that keeps this one in shadow (a hat over a face). rim: strength of light on its sunny edge."""
        self.layers.append({'s': shape, 'm': material, 'g': group if group is not None else object(),
                            'cast': cast, 'light': light, 'shade': shade, 'rim': rim})
        return shape

    def dots(self, x, y, rows, legend, flip=False):
        """place dots by hand, on top of everything: eyes, mouths, glints. '.' and space are empty."""
        for j, r in enumerate(rows):
            r = r[::-1] if flip else r
            for i, ch in enumerate(r):
                if ch not in '. ':
                    self.marks[int(round(x)) + i, int(round(y)) + j] = lin(legend[ch])

    # -- resolve
    def _render(self):
        L, W, H = self.light, self.w, self.h
        top = {}
        for i, l in enumerate(self.layers):
            for p in l['s'].px:
                if 0 <= p[0] < W and 0 <= p[1] < H:
                    top[p] = i
        d2 = math.hypot(L.dir[0], L.dir[1]) or 1.
        ux, uy = L.dir[0] / d2, L.dir[1] / d2
        far = max((l['cast'] for l in self.layers), default=0)
        idx = {}
        for (x, y), i in top.items():
            l = self.layers[i]
            n = l['s'].px[x, y]
            sh = bool(l['shade'] and (x, y) in l['shade'])
            for k in range(1, far + 1):
                if sh:
                    break
                j = top.get((x + int(round(ux * k)), y + int(round(uy * k))))
                sh = j is not None and j > i and self.layers[j]['cast'] >= k and self.layers[j]['g'] is not l['g'] \
                    and self.layers[j]['g'] != l['g']
            m = l['m']
            nl = sum(a * b for a, b in zip(n, L.dir)) + l['light']
            idx[x, y] = m.at(x, y, n, sh) if isinstance(m, Ramp) else m.index(n, nl, sh, L)
        self._settle(top, idx)
        tones = [l['m'].tones(L) for l in self.layers]
        out = {p: tones[i][idx[p]] for p, i in top.items()}
        # keep overlapping parts apart where their colours would melt together
        lab = {}
        def LAB(c):
            if c not in lab:
                lab[c] = rgb_to_oklab(to_rgb(c))
            return lab[c]
        fix = {}
        for (x, y), i in top.items():
            m = self.layers[i]['m']
            if isinstance(m, Ramp):
                continue
            for dx, dy in N4:
                j = top.get((x + dx, y + dy))
                if j is not None and j > i and self.layers[j]['g'] != self.layers[i]['g'] \
                        and not (isinstance(m, Hair) and isinstance(self.layers[j]['m'], Hair)) and math.dist(LAB(out[x, y]), LAB(out[x + dx, y + dy])) < .085:
                    k = idx[x, y]
                    fix[x, y] = tones[i][SHADE if k >= HALF else DEEP]
        out.update(fix)
        self._lone(out, LAB)
        for i, l in enumerate(self.layers):      # sunny edge
            if not l['rim']:
                continue
            for x, y in l['s'].px:
                if top.get((x, y)) == i and top.get((x + (1 if ux > 0 else -1), y), -1) < i:
                    out[x, y] = mix(out[x, y], tuple(min(1.1, v) for v in L.key), l['rim'])
        out = {p: to_rgb(c) for p, c in out.items()}
        out.update({p: to_rgb(c) for p, c in self.marks.items() if 0 <= p[0] < W and 0 <= p[1] < H})
        return out

    def _lone(self, out, LAB):
        """no single dots: one that matches none of its neighbours takes the colour most of them have"""
        for _ in range(3):
            change = {}
            for (x, y), c in out.items():
                near = [out[x + a, y + b] for a, b in N8 if (x + a, y + b) in out and (x + a, y + b) not in self.marks]
                if near and (x, y) not in self.marks and all(math.dist(LAB(c), LAB(q)) > .08 for q in near):
                    change[x, y] = max(near, key=lambda q: (near.count(q), -math.dist(LAB(c), LAB(q))))
            if not change:
                break
            out.update(change)

    @staticmethod
    def _settle(top, idx):
        """tones become clean clusters: no lone dots, no one-dot notches inside a shape"""
        for _ in range(3):
            change = {}
            for (x, y), i in top.items():
                near = [idx[x + a, y + b] for a, b in N8 if top.get((x + a, y + b)) == i]
                if len(near) < 3:
                    continue
                k = idx[x, y]
                best = max(set(near), key=lambda v: (near.count(v), -abs(v - k)))
                same4 = sum(top.get((x + a, y + b)) == i and idx[x + a, y + b] == k for a, b in N4)
                if best != k and (same4 == 0 or near.count(best) >= 6 or (same4 == 1 and near.count(k) <= 2)):
                    change[x, y] = best
            if not change:
                break
            idx.update(change)

    def pixels(self):
        px = self._render()
        out = []
        for y in range(self.h):
            for x in range(self.w):
                c = px.get((x, y))
                if c is None:
                    b = self.bg(x + .5, y + .5) if callable(self.bg) else self.bg
                    out.append((*to_rgb(lin(b)), 255) if b else (0, 0, 0, 0))
                else:
                    out.append((*c, 255))
        return out

    def report(self, px=None):
        px = px or self.pixels()
        W, H = self.w, self.h
        lab = {c: rgb_to_oklab(c[:3]) for c in set(px) if c[3]}
        lone = []
        for y in range(H):
            for x in range(W):
                c = px[y * W + x]
                if not c[3] or (x, y) in self.marks:
                    continue
                near = [px[(y + b) * W + x + a] for a, b in N8 if 0 <= x + a < W and 0 <= y + b < H]
                if all(not q[3] or math.dist(lab[c], lab[q]) > .08 for q in near):
                    lone.append([x, y])
        return {'grid': [W, H], 'colors': len(lab), 'orphan_dots': len(lone), 'orphans_at': lone[:20]}

    def save(self, name, out='out', base=512):
        os.makedirs(out, exist_ok=True)
        px = self.pixels()
        unit_px = max(1, base // self.w)
        IO.write_png(os.path.join(out, f'{name}.png'), self.w, self.h, px)
        IO.write_png(os.path.join(out, f'{name}@{unit_px}x.png'), *IO.upscale(self.w, self.h, px, unit_px))
        rep = {'name': name, **self.report(px), 'unit': unit_px}
        with open(os.path.join(out, f'{name}_report.json'), 'w', encoding='utf-8') as f:
            json.dump(rep, f, indent=1, ensure_ascii=False)
        return rep
