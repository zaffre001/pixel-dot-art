"""Lit pixel art -- a picture is a stack of surfaces, and the light on them is computed.

Method distilled from Pixelcore (github.com/xikhar/pixelcore, MIT), written new for the Python standard library:
  1. A picture is planes: sky, far, mid, play, near. The farther, the fewer tones, the paler, the smaller the detail.
  2. A surface is three separate choices: a SHAPE (which dots), a FORM (which way each dot faces and how near it is)
     and a MATERIAL (a ramp of whole steps, and a pattern that moves a dot by whole steps).
  3. Light is computed from the form, never painted. One key light; what turns away from it or lies behind something
     nearer is in shade. Cast shadows tie things to the ground and the wall, and carry the diagonals of the picture.
  4. Things are told apart by value and depth, not by lines. Only actors keep a line, on the side away from the light.
  5. An actor is a body doing something, readable as a silhouette; big shapes and light first, details last.
  6. Marks are clusters of two dots or more. About 70 % of a picture is calm; detail gathers where the eye should go.

Colour: any #hex, few of them, high in lightness and saturation, laid as cel shading. Lights turn toward yellow and shades
toward violet (James Gurney, "Color and Light"). Near-identical tones are merged at the end.
"""
import json
import math
import os

from . import imageio as IO
from .color import rgb_to_oklab

INK, DEEP, SHADE, BASE, LIGHT = range(5)
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))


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


def ramp(color, light=None):
    """Five whole steps, dark to light, for a sunny day (after "Color and Light"). High key: the darkest step keeps half of the
    lightness of the colour. light: an own colour for the lightest step."""
    L, C, h = to_lch(color)
    goal = -35 if h < 115 or h > 300 else 285          # yellow goes through orange and red, green through teal and blue
    hh = h - 360 if h > 300 else h
    out = [lch(L * dl, max(C * dc, .03), _turn(hh, goal, turn)) for dl, dc, turn in ((.50, .98, 44), (.66, 1.14, 36), (.835, 1.20, 23))]
    return out + [rgb(color), rgb(light) if light else lch(L + (.99 - L) * .42, C * .92, _turn(hh, 98, 14))]


def tones(*colors):
    """five steps chosen by hand, dark to light"""
    return [rgb(c) for c in colors]


def hazed(r, haze, k):
    """a ramp seen through k (0..1) of air"""
    return [mix(c, haze, k) for c in r]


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
        return Shape(out)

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


# ---- picture ---------------------------------------------------------------
class Frame:
    """The dots of a picture, each with its material, facing, nearness and part. Put surfaces from the farthest to the nearest."""

    def __init__(self, w, h, key=(-.58, -.66, .48)):
        self.w, self.h, self.key = w, h, unit(key)      # key: the direction TO the light (x right, y down, z to the viewer)
        n = w * h
        self.mat, self.part, self.fix = [None] * n, [None] * n, [None] * n
        self.near, self.thick, self.off, self.face = [-1e6] * n, [0] * n, [0] * n, [(0, 0, 1)] * n
        self.actors, self.unshaded, self.meant, self.least, self.count = set(), set(), set(), {}, 0
        self.overhead, self.floors = [], set()          # overhead: shapes outside the picture whose shade falls on the floors

    def put(self, shape, mat, near=0., thick=8., face=None, off=0, part=None, bulge=0., fix=None, actor=False, shaded=True, least=4):
        """shape: a Shape or a dict / set of dots.   mat: a ramp, or fn(x, y) -> ramp or None (a hole).
        near: how close to the viewer, in dots; number or fn(x, y). bulge: how much a round form comes forward.
        thick: how deep the thing is for its cast shadow (thin things throw short shadows, 0 none).
        face: which way it faces; vector, fn(x, y), or None for the shape's own form.
        off: the pattern, in whole steps of the ramp; number or fn(x, y).
        fix: one step whatever the light (sky, far things, deep openings); number or fn(x, y).
        part: dots of one part cast no shadow on each other. actor=True keeps a line on the side away from the light.
        shaded=False: nothing throws a shadow on it.   least: a patch of light or shade under so many dots is dropped."""
        if part is None:
            self.count += 1
            part = self.count
        px = shape.px if isinstance(shape, Shape) else shape
        for x, y in px:
            if not (0 <= x < self.w and 0 <= y < self.h):
                continue
            m = mat(x, y) if callable(mat) else mat
            if m is None:
                continue
            i = y * self.w + x
            n = face(x, y) if callable(face) else face or (px[x, y] if isinstance(px, dict) else (0, 0, 1))
            self.mat[i], self.part[i], self.thick[i], self.face[i] = m, part, thick, n
            self.near[i] = (near(x, y) if callable(near) else near) + bulge * n[2]
            self.off[i] = off(x, y) if callable(off) else off
            self.fix[i] = fix(x, y) if callable(fix) else fix
        if actor:
            self.actors.add(part)
        if not shaded:
            self.unshaded.add(part)
        if least != 4:
            self.least[part] = least
        return shape

    def dots(self, x, y, rows, legend):
        """dots laid by hand over what is there (eyes, a mouth, a glint); '.' and space are empty"""
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                p = (int(x) + i, int(y) + j)
                if ch not in '. ' and 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                    k = p[1] * self.w + p[0]
                    self.mat[k], self.fix[k], self.off[k] = [rgb(legend[ch])] * 5, BASE, 0
                    self.meant.add(p)

    def light(self, reach=90):
        """-> {(x, y): step}. In light a dot is BASE, or LIGHT where it faces the key; out of light SHADE; DEEP in corners."""
        W, H, near = self.w, self.h, self.near
        lx, ly, lz = self.key
        d = math.hypot(lx, ly)
        ray = [(math.floor(lx / d * k + .5), math.floor(ly / d * k + .5), lz / d * k) for k in range(2, reach)]
        ring = ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1))
        overhead = set()
        for s in self.overhead:
            overhead |= set(s.px)
        step = {}
        for y in range(H):
            for x in range(W):
                i = y * W + x
                if self.mat[i] is None:
                    continue
                if self.fix[i] is not None:
                    step[x, y] = self.fix[i]
                    continue
                n, h, part = self.face[i], near[i], self.part[i]
                facing = n[0] * lx + n[1] * ly + n[2] * lz
                dark = facing < .14 or (part in self.floors and (x, y) in overhead)
                if not dark and part not in self.unshaded:
                    for a, b, c in ray:                         # walk toward the light: is something in the way?
                        X, Y = x + a, y + b
                        if X < 0 or Y < 0 or X >= W:
                            break
                        j = Y * W + X
                        if self.part[j] != part and near[j] > h + 1.2 and near[j] - self.thick[j] <= h + c <= near[j]:
                            dark = True
                            break
                closed = sum(0 <= x + a < W and 0 <= y + b < H and near[(y + b) * W + x + a] > h + 2.5 for a, b in ring)
                if dark:
                    k = DEEP if closed >= 3 or facing < -.45 else SHADE
                else:
                    k = SHADE if closed >= 5 else LIGHT if facing >= .70 else BASE
                step[x, y] = max(DEEP, min(LIGHT, k + self.off[i]))
        return step

    def render(self, palette=None):
        """-> {(x, y): colour}. palette: snap every colour to the nearest of these."""
        W, H = self.w, self.h
        step = self.light()
        # the light's steps are cleaned into clusters; a pattern stays as it was laid
        same = {(x, y): (self.part[y * W + x], self.off[y * W + x], id(self.mat[y * W + x])) for x, y in step}
        settle(same, step, lambda key: self.least.get(key[0], 4))
        out = {}
        for (x, y), k in step.items():
            i = y * W + x
            if self.part[i] in self.actors and self.fix[i] is None:
                fx = fy = 0
                edge = False
                for a, b in N8:
                    if 0 <= x + a < W and 0 <= y + b < H:
                        j = (y + b) * W + x + a
                        if self.part[j] != self.part[i] and self.near[j] < self.near[i] - 1.5:
                            fx, fy, edge = fx + a, fy + b, edge or not (a and b)
                if edge and (fx or fy):
                    k = DEEP if (fx * self.key[0] + fy * self.key[1]) / math.hypot(fx, fy) > .3 else INK
            out[x, y] = self.mat[i][k]
        return tidy(snap(out, palette) if palette else out, self.meant)

    def save(self, name, out='out', palette=None, bg=None, base=1280):
        """writes <name>.png at 1 dot = 1 pixel, an enlarged copy and a small report"""
        os.makedirs(out, exist_ok=True)
        pic = self.render(palette)
        px = [(*pic[x, y], 255) if (x, y) in pic else (*rgb(bg), 255) if bg else (0, 0, 0, 0)
              for y in range(self.h) for x in range(self.w)]
        k = max(1, base // self.w)
        IO.write_png(os.path.join(out, f'{name}.png'), self.w, self.h, px)
        IO.write_png(os.path.join(out, f'{name}@{k}x.png'), *IO.upscale(self.w, self.h, px, k))
        lone = [p for p in lone_dots(pic) if p not in self.meant]
        rep = {'name': name, 'grid': [self.w, self.h], 'colors': len(set(pic.values())), 'orphan_dots': len(lone),
               'orphans_at': lone[:20], 'unit': k}
        with open(os.path.join(out, f'{name}_report.json'), 'w', encoding='utf-8') as f:
            json.dump(rep, f, indent=1, ensure_ascii=False)
        return rep


def snap(pic, palette):
    lab = [(rgb_to_oklab(rgb(c)), rgb(c)) for c in palette]
    to = {c: min(lab, key=lambda k: math.dist(rgb_to_oklab(c), k[0]))[1] for c in set(pic.values())}
    return {p: to[c] for p, c in pic.items()}


def palette_of(pic, near=.062, keep=()):
    """Few colours: of tones that look alike the one that covers more stays, and rare tones give way sooner.
    keep: accents that stay however small they are. Write the result into the picture's own file and snap to it, so that
    every sprite and frame made with it has the same colours."""
    keep, cnt = {rgb(c) for c in keep}, {}
    for c in pic.values():
        cnt[c] = cnt.get(c, 0) + 1
    kept = []
    for c in sorted(cnt, key=lambda c: (-cnt[c], c)):
        lab = rgb_to_oklab(c)
        wide = near * (1 if cnt[c] > 160 else 1.7 if cnt[c] > 40 else 3.2)
        if c in keep or all(math.dist(lab, k[0]) >= wide for k in kept):
            kept.append((lab, c))
    return ['#%02x%02x%02x' % c for _, c in kept]


def lone_dots(pic):
    """dots that match none of their eight neighbours"""
    lab = {c: rgb_to_oklab(c) for c in set(pic.values())}
    out = []
    for (x, y), c in pic.items():
        near = [pic[x + a, y + b] for a, b in N8 if (x + a, y + b) in pic]
        if near and all(math.dist(lab[c], lab[q]) > .08 for q in near):
            out.append((x, y))
    return sorted(out)


def tidy(pic, meant=()):
    """a dot that matches none of its neighbours takes the colour most of them have; dots laid by hand stay"""
    for _ in range(4):
        lone = [p for p in lone_dots(pic) if p not in meant]
        if not lone:
            break
        change = {}
        for x, y in lone:
            near = [pic[x + a, y + b] for a, b in N8 if (x + a, y + b) in pic and (x + a, y + b) not in meant]
            if near:
                change[x, y] = max(sorted(set(near)), key=near.count)
        pic.update(change)
    return pic


def settle(top, idx, least):
    """steps become clean clusters: no lone dots, no one-dot notches, no patch smaller than least(part)"""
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
        if len(part) < least(i) and around:
            best = max(sorted(set(around)), key=around.count)
            for q in part:
                idx[q] = best
