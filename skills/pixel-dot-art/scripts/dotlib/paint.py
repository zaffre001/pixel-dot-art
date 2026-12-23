"""Full-colour sprite painter -- the default way this skill draws.

You place shapes (which dots), give each a form (which way it faces) and a
material (a colour). The painter works out the rest the way a sprite artist would:
  - light comes from the front, a little above and to the left, so every part is bright in its middle
  - cel shading: one light tone and one hard-edged shade per colour, whose hue turns toward red, violet or blue
  - every part gets a one-dot outline in a dark tone of its own colour
  - parts in front throw a short soft shadow on what is behind them

Colours are free (any #hex) but few: the colour of a material is its light tone, the painter adds one shade and one
outline tone, and near-identical tones of different materials are merged.
Python standard library only.
"""
import json
import math
import os

from . import imageio as IO
from .color import rgb_to_oklab


# ---- colour ----------------------------------------------------------------
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)


def _lab_rgb(L, a, b):
    l, m, s = (L + .3963377774 * a + .2158037573 * b) ** 3, (L - .1055613458 * a - .0638541728 * b) ** 3, \
              (L - .0894841775 * a - 1.2914855480 * b) ** 3
    lin = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
           -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
    return tuple(12.92 * x if x <= .0031308 else 1.055 * max(x, 0) ** (1 / 2.4) - .055 for x in lin)


def lch(L, C, h):
    """OKLCH (h in degrees) -> rgb, chroma lowered until the colour exists"""
    r = math.radians(h)
    for _ in range(24):
        v = _lab_rgb(L, C * math.cos(r), C * math.sin(r))
        if all(-.002 <= x <= 1.002 for x in v):
            break
        C *= .93
    return tuple(int(round(255 * min(1, max(0, x)))) for x in v)


def to_lch(c):
    L, a, b = rgb_to_oklab(rgb(c))
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def mix(a, b, t):
    p, q = rgb_to_oklab(rgb(a)), rgb_to_oklab(rgb(b))
    return tuple(int(round(255 * min(1, max(0, x)))) for x in _lab_rgb(*(x + (y - x) * t for x, y in zip(p, q))))


def _turn(h, goal, amount):
    d = (goal - h + 180) % 360 - 180
    return h + max(-amount, min(amount, d))


LINE, DEEP, SHADE, HALF, BASE, LIGHT, PALE = range(7)


def ramp(color, shift=1.):
    """Seven tones, dark to light, for a sunny day (after James Gurney, "Color and Light"):
      - the sun is warm, so every light tone moves toward yellow and keeps its colour instead of fading to white
      - shadows are lit by the blue sky: they move toward violet, the short way round, and never get near black
      - colour is strongest where light turns into shadow, not in the light and not in the dark
    High key: even the deepest tone keeps about half of the lightness of the colour."""
    L, C, h = to_lch(color)
    warm = h < 115 or h > 300                     # yellow goes through orange and red, green through teal and blue
    goal = -35 if warm else 285
    hh = h - 360 if h > 300 else h
    pale = C < .055                               # white and cream: their shadows show the sky most clearly
    out = []
    for dl, dc, turn in ((.50, .98, 44), (.66, 1.14, 36), (.835, 1.20, 23), (.905, 1.14, 12)):
        if pale:
            out.append(lch(L * (dl * .8 + .2), .075 * (1.25 - dl) + .02, _turn(60, -75, 150 * (1 - dl) ** .55 * shift)))
        else:
            out.append(lch(L * dl, max(C * dc, .03), _turn(hh, goal, turn * shift)))
    out.append(rgb(color))
    for up, dc, turn in ((.42, .92, 14), (.80, .56, 24)):
        out.append(lch(L + (.99 - L) * up, C * dc, _turn(hh, 98, turn * shift)))
    return out


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.
    return tuple(x / n for x in v)


# ---- shapes ----------------------------------------------------------------
class Shape:
    """A set of dots, each with the direction its surface faces (x right, y down, z to the viewer)."""

    def __init__(self, px=None, val=None, dv=None):
        self.px = px or {}
        self.val = val or {}          # brightness 0..1 set by hand for a dot (instead of the light)
        self.dv = dv or {}            # brightness added to a dot: folds

    def _with(self, px):
        return Shape(px, self.val, self.dv)

    def __or__(self, o):
        return Shape({**self.px, **o.px}, {**self.val, **o.val}, {**self.dv, **o.dv})

    def __and__(self, o):
        return self._with({p: n for p, n in self.px.items() if p in o.px})

    def __sub__(self, o):
        return self._with({p: n for p, n in self.px.items() if p not in o.px})

    def __contains__(self, p):
        return p in self.px

    def where(self, fn):
        return self._with({p: n for p, n in self.px.items() if fn(p[0] + .5, p[1] + .5)})

    def fold(self, pts, depth=.30, width=2.6):
        """A crease along a smooth line: darker on its right and lower side, a little lighter on the other."""
        line = curve(pts, closed=False)
        dv = dict(self.dv)
        n = len(line) - 1
        for x, y in self.px:
            best = None
            for i, ((ax, ay), (bx, by)) in enumerate(zip(line, line[1:])):
                dx, dy = bx - ax, by - ay
                t = min(1., max(0., ((x + .5 - ax) * dx + (y + .5 - ay) * dy) / ((dx * dx + dy * dy) or 1.)))
                ex, ey = x + .5 - ax - dx * t, y + .5 - ay - dy * t
                q = math.hypot(ex, ey)
                if best is None or q < best[0]:
                    best = (q, ex + .5 * ey, (i + t) / n)
            q, side, t = best
            if q < width:
                k = depth * (1 - q / width) * min(1., 2.2 * math.sin(math.pi * min(.97, max(.03, .15 + .7 * t))))
                dv[x, y] = dv.get((x, y), 0) + (-k if side >= 0 else .45 * k)
        return Shape(self.px, self.val, dv)

    def lift(self, d):
        return Shape(self.px, self.val, {p: self.dv.get(p, 0) + d for p in self.px})

    def bend(self, fn):
        """fn(x, y) -> (dx, dy) added to the facing: folds, dents, ridges"""
        out = {}
        for (x, y), n in self.px.items():
            d = fn(x + .5, y + .5)
            out[x, y] = unit((n[0] + d[0], n[1] + d[1], n[2]))
        return self._with(out)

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
        return self._with(out)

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
        return self._with(out)

    def puff(self, edge=None):
        """rises from the outline like a cushion; edge = width of the rounded rim in dots"""
        d = _distance(self.px)
        R = edge or max(d.values(), default=1)
        h = {p: math.sqrt(max(0., 1 - (1 - min(v / R, 1)) ** 2)) * R for p, v in d.items()}
        for _ in range(2):
            h = {(x, y): (h[x, y] + h.get((x + 1, y), 0) + h.get((x - 1, y), 0)
                          + h.get((x, y + 1), 0) + h.get((x, y - 1), 0)) / 5 for x, y in h}
        return self._with({(x, y): unit(((h.get((x - 1, y), 0) - h.get((x + 1, y), 0)) / 2,
                                    (h.get((x, y - 1), 0) - h.get((x, y + 1), 0)) / 2, .9)) for x, y in h})

    def flat(self, nx=0., ny=0.):
        n = unit((nx, ny, math.sqrt(max(.05, 1 - nx * nx - ny * ny))))
        return self._with({p: n for p in self.px})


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


# ---- materials -------------------------------------------------------------
class Mat:
    """A colour, painted in cel shading: one light tone, one shade tone, one outline tone.
    gloss > 0 adds a small highlight tone (hair, metal, polished leather); leave it at 0 for skin and cloth.
    contrast: how easily the form turns into shade. shift: how far the hue moves in the shade.
    tones: seven own colours, dark to light, if the ramp does not suit."""

    def __init__(self, color, contrast=1., gloss=0., shift=1., tones=None):
        self.tones = [rgb(t) for t in tones] if tones else ramp(color, shift)
        self.tones[LINE] = mix(self.tones[LINE], self.tones[DEEP], .35)
        self.contrast, self.gloss = contrast, gloss

    def pick(self, v):
        if v < .47:
            return SHADE
        return LIGHT if self.gloss and v > .95 - .12 * self.gloss else BASE


def Skin(color='#ffe6d3'):
    """light goes through skin: where it turns into shadow it glows coral, and never turns grey"""
    L, C, h = to_lch(color)
    tones = [lch(L * l, c, a) for l, c, a in ((.52, .125, 18), (.62, .130, 22), (.855, .098, 34), (.915, .078, 44))]
    return Mat(color, contrast=.62, tones=tones + ramp(color)[BASE:])


def Metal(color):
    return Mat(color, contrast=1.7, gloss=1.)


class Glow(Mat):
    """free colours picked by fn(x, y, normal) -> 0..1: jelly, liquid, flame, gems, sky. line: outline colour"""

    def __init__(self, colors, fn, line=None):
        self.colors, self.fn = [rgb(c) for c in colors], fn
        self.tones = [rgb(line) if line else ramp(colors[0])[LINE], ramp(colors[0])[DEEP]] + [self.colors[0]] * 5


# ---- canvas ----------------------------------------------------------------
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))


class Canvas:
    def __init__(self, w, h, bg=None, light=(-.30, -.46, .84), outline=True, share=.045):
        self.w, self.h, self.bg = w, h, bg      # bg: None (transparent) | '#hex' | fn(x, y) -> '#hex' or None
        self.light, self.outline, self.share = unit(light), outline, share
        self.layers, self.marks, self.meant = [], {}, set()      # meant: dots() on purpose, not linted

    def add(self, shape, mat, group=None, cast=3, light=0., line=True, part=None):
        """Later shapes are in front. Shapes of one group are one part: no line and no shadow between them.
        cast: length in dots of its shadow on what is behind. light: brighten or darken (-.3 .. .3).
        line=False: no outline of its own (glints, patterns, trims); in the group of an outlined part it shares that outline.
        part: groups of one part (strands of one head of hair) get no outline between them; their planes of light and
        shade tell them apart, and a softer line only where shade meets shade."""
        self.layers.append({'s': shape, 'm': mat, 'g': group if group is not None else len(self.layers),
                            'cast': cast, 'light': light, 'line': line, 'part': part})
        return shape

    def dots(self, x, y, rows, legend, flip=False):
        """place dots by hand, on top of everything: eyes, mouths, buttons. '.' and space are empty."""
        for j, r in enumerate(rows):
            r = r[::-1] if flip else r
            for i, ch in enumerate(r):
                if ch not in '. ':
                    p = (int(round(x)) + i, int(round(y)) + j)
                    self.marks[p] = rgb(legend[ch])
                    self.meant.add(p)

    def runs(self, text, legend):
        """Place a whole picture by hand, one line per row: 'y x run run ...'. A run is a colour letter of the legend and
        how many dots of it follow ('B4'; 'K' is one dot); '.' leaves dots empty. Later calls draw over earlier ones."""
        for line in text.split('\n'):
            t = line.split()
            if not t:
                continue
            y, x = int(t[0]), int(t[1])
            for r in t[2:]:
                n = int(r[1:] or 1)
                if r[0] != '.':
                    for i in range(n):
                        self.marks[x + i, y] = rgb(legend[r[0]])
                x += n

    def _render(self):
        W, H, L, layers = self.w, self.h, self.light, self.layers
        top = {}
        for i, l in enumerate(layers):
            for p in l['s'].px:
                if 0 <= p[0] < W and 0 <= p[1] < H:
                    top[p] = i
        d2 = math.hypot(L[0], L[1]) or 1.
        ux, uy = L[0] / d2, L[1] / d2
        far = max((l['cast'] for l in layers), default=0)
        reach = [(int(round(ux * k)), int(round(uy * k)), k) for k in range(1, far + 1)]
        idx, out = {}, {}
        for (x, y), i in top.items():
            l = layers[i]
            s, m, n = l['s'], l['m'], l['s'].px[x, y]
            shade = 0.
            for a, b, k in reach:
                j = top.get((x + a, y + b), -1)
                if j > i and layers[j]['g'] != l['g'] and layers[j]['cast'] >= k:
                    shade = .38 if k <= 2 else .26
                    if l['part'] is not None and layers[j]['part'] == l['part']:
                        shade *= .5
                    break
            if isinstance(m, Glow):
                q = min(len(m.colors) - 1, max(0, int((m.fn(x + .5, y + .5, n) + s.dv.get((x, y), 0) - shade * .6)
                                                      * len(m.colors))))
                idx[x, y] = 100 + q
                continue
            v = s.val.get((x, y))
            if v is None:
                v = .66 + (sum(a * b for a, b in zip(n, L)) - .84) * 1.12 * m.contrast
            idx[x, y] = m.pick(v + s.dv.get((x, y), 0) + l['light'] - shade)
        self._settle(top, idx)
        for p, i in top.items():
            m = layers[i]['m']
            out[p] = m.colors[idx[p] - 100] if idx[p] >= 100 else m.tones[idx[p]]
        line = {}
        if self.outline:
            soft, lined = {}, {l['g'] for l in layers if l['line']}
            for (x, y) in {(px + a, py + b) for px, py in top for a, b in N4} | set(top):
                i = top.get((x, y), -1)
                best = None
                for a, b in N4:
                    j = top.get((x + a, y + b), -1)
                    if j > i and layers[j]['g'] in lined and (i < 0 or layers[j]['g'] != layers[i]['g']):
                        if best is None or j > best[0]:
                            best = (j, a, b)
                if best and 0 <= x < W and 0 <= y < H:
                    j, a, b = best
                    t = layers[j]['m'].tones
                    if i >= 0 and layers[j]['part'] is not None and layers[j]['part'] == layers[i]['part']:
                        if idx[x + a, y + b] == SHADE and idx[x, y] == SHADE:
                            soft[x, y] = t[DEEP]
                        continue
                    line[x, y] = t[LINE]
            for x, y in {(px + a, py + b) for px, py in line for a, b in N4}:      # one-dot holes between parts
                if (x, y) not in top and (x, y) not in line and all((x + a, y + b) in top or (x + a, y + b) in line for a, b in N4):
                    line[x, y] = next(line[x + a, y + b] for a, b in N4 if (x + a, y + b) in line)
            out.update(soft)
            out.update(line)
        self._lone(out, line)
        out.update({p: c for p, c in self.marks.items() if 0 <= p[0] < W and 0 <= p[1] < H})
        return self._share(out)

    def _share(self, out):
        """fewer colours: of tones that look nearly the same, the material added first keeps its own. The choice does not
        depend on how many dots show, so every pose and frame of a character has the same colours."""
        order = {}
        for l in self.layers:
            m = l['m']
            for c in ([m.tones[LINE]] + m.colors if isinstance(m, Glow) else [m.tones[k] for k in (BASE, SHADE, LINE, LIGHT, DEEP)]):
                order.setdefault(c, len(order))
        for c in self.marks.values():
            order.setdefault(c, len(order))
        kept, to = [], {}
        for c in sorted(set(out.values()), key=lambda c: (order.get(c, len(order)), c)):
            lab = rgb_to_oklab(c)
            near = min(kept, key=lambda k: math.dist(lab, k[0]), default=None)
            if near and math.dist(lab, near[0]) < self.share:
                to[c] = near[1]
            else:
                kept.append((lab, c))
                to[c] = c
        return {p: to[c] for p, c in out.items()}

    def _lone(self, out, line=()):
        """no single dots: one that matches none of its neighbours takes the colour most of them have"""
        lab = {}
        def L(c):
            if c not in lab:
                lab[c] = rgb_to_oklab(c)
            return lab[c]
        for _ in range(5):
            change = {}
            for (x, y), c in out.items():
                if (x, y) in self.marks:
                    continue
                # an outline dot may only become another outline colour, unless it touches no other outline dot
                own = (x, y) in line and any((x + a, y + b) in line for a, b in N8)
                near = [out[x + a, y + b] for a, b in N8 if (x + a, y + b) in out and (x + a, y + b) not in self.marks
                        and (not own or (x + a, y + b) in line)]
                if near and all(math.dist(L(c), L(q)) > .08 for q in near):
                    change[x, y] = max(near, key=lambda q: (near.count(q), -math.dist(L(c), L(q))))
            if not change:
                break
            out.update(change)

    @staticmethod
    def _settle(top, idx, least=6):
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
        seen = set()
        for start in sorted(top):
            if start in seen:
                continue
            i, k, part, stack, around = top[start], idx[start], [], [start], []
            seen.add(start)
            while stack:
                x, y = stack.pop()
                part.append((x, y))
                for a, b in N4:
                    q = (x + a, y + b)
                    if top.get(q) != i:
                        continue
                    if idx[q] != k:
                        around.append(idx[q])
                    elif q not in seen:
                        seen.add(q)
                        stack.append(q)
            if len(part) < least and around:
                best = max(sorted(set(around)), key=around.count)
                for q in part:
                    idx[q] = best

    def pixels(self):
        px = self._render()
        out = []
        for y in range(self.h):
            for x in range(self.w):
                c = px.get((x, y))
                if c is None:
                    b = self.bg(x + .5, y + .5) if callable(self.bg) else self.bg
                    out.append((*rgb(b), 255) if b else (0, 0, 0, 0))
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
                if not c[3] or (x, y) in self.meant:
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
