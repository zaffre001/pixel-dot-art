"""Lit pixel art -- a picture is a stack of surfaces, and each surface is laid in the five tones of its material.

The first rule is the colouring guide (references/coloring.md). What it leaves open follows Pixelcore (github.com/xikhar/pixelcore, MIT):
planes from far to near, one light that throws the shadows, texture that follows the structure of a thing, calm areas and few details.

  1. A surface is three separate choices: a SHAPE (which dots), a FORM (which way each dot faces and how near it is) and a MATERIAL
     (one middle colour, and how its bands are ordered).
  2. The shade is placed first, as one connected shape: what turns from the light, and what lies in a cast shadow. Light fills what is left.
  3. Each dot gets a TONE, not a colour: DEEP SHADE BASE LIGHT BRIGHT. On cloth, skin and wood neighbours differ by one tone at most;
     metal goes light, middle, dark and light again; the front locks of hair are lighter than those behind.
  4. A small surface shows all five tones in like amounts; on a wide one two tones lead and the brightest stays under a tenth.
  5. Pieces of one figure are told apart by shade on the lower piece, not by lines. Things far away lose their light tones.
  6. The outline of a figure is made of the two dark tones of what it runs along. One darkest colour (INK) fills the gaps between materials.
  7. The tones become colours by the ramp of the material (ramps.py). Another hour keeps every tone and swaps the ramps.
"""
import math

from . import ramps
from .color import rgb_to_oklab

INK, DEEP, SHADE, BASE, LIGHT, BRIGHT = range(6)       # INK: the one darkest colour of a picture, for eyes and for the gaps between materials
LOW = .5                                                # darker than any face, for outlines only (cel.py)
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (-1, 1), (1, -1), (-1, -1))


# ---- colour ----------------------------------------------------------------
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)


class Mat:
    """color: the middle tone, as it is seen on the picture; the other four tones follow from it (ramps.py).
    kind: the order of the bands. 'cloth' (also wood, stone, leaves): one step at a time.   'metal': dark, then light again.
          'skin': as cloth; skin and hair keep more of their own colour when another hour swaps the ramps.
          'hair' (also fur, feathers): what lies in front is lighter.
    flat=True: one colour and no tones (sky, water, fire, a glint)."""

    def __init__(self, color, kind='cloth', flat=False):
        if kind not in ('cloth', 'skin', 'metal', 'hair'):
            raise ValueError(f"kind is 'cloth', 'skin', 'metal' or 'hair', not {kind!r}")
        self.color, self.kind, self.flat = rgb(color), kind, flat


class Day:
    """One light for the whole picture.
    key: direction TO the light (x right, y down, z to the viewer); it throws the shadows.   ink: the darkest colour.
    path: None = every material keeps its own hue; a ramps.Path leads all of them along one way of hues.
    lamps: the paths for what a lamp lights, (weak light, full light); None = by day, a lamp lifts its surroundings by one tone.
    swap: {colour of a material: the colour it has under this light}, for a change of colours that leaves the materials themselves alone."""

    def __init__(self, key, ink='#1b1524', path=None, lamps=None, swap=None):
        self.swap = {rgb(a): rgb(b) for a, b in (swap or {}).items()}
        self.key, self.ink, self.path, self.lamps = unit(key), self.swap.get(rgb(ink), rgb(ink)), path, lamps
        self.form = unit((self.key[0] * .72, self.key[1] * .76, self.key[2] * 1.62))        # round things are seen in a light from farther in front, so that both of their edges turn dark
        self.seen = {}

    def front(self, side, path=None, swap=None):
        """The same hour with the light in front of a figure that looks to the right (side=1) or to the left (-1): face and chest are lit, the back is in shade.
        path: another way of hues for the materials, such as ramps.RED.   swap: other colours for some of them."""
        return Day((.42 * side, -.60, .68), self.ink, path or self.path, self.lamps, swap or self.swap)

    def tone(self, m, step, level=0):
        """The colour of a tone. level: 0..4, how strongly a lamp lights this dot."""
        color = self.swap.get(m.color, m.color)
        if m.flat:
            return color
        path = self.path
        if level and self.lamps:
            path = self.lamps[level > 2]
        elif level > 2 and step in (SHADE, BASE):
            step += 1
        if step <= INK:
            return self.ink
        own = m.kind in ('skin', 'hair')
        k = (color, own, id(path))
        if step < DEEP:
            k = (*k, step)
            if k not in self.seen:
                self.seen[k] = ramps.outline(color, path, .4 if own else 1.)
            return self.seen[k]
        if k not in self.seen:
            self.seen[k] = ramps.colors(color, path, .4 if own else 1.)
        return self.seen[k][step - DEEP]


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.
    return tuple(x / n for x in v)


UP = unit((0, -.78, .62))                       # a floor seen from standing height

DAYS = {
    'day': Day(key=(-.58, -.66, .48)),                                                                 # every material in its own hue
    'golden': Day(key=(-.72, -.58, .46), ink='#2a172e', path=ramps.Path(ramps.DUSK)),                   # before sunset: from violet to yellow
    'night': Day(key=(-.58, -.66, .48), ink='#120e1e', path=ramps.Path(ramps.MOON, (.7, .78, .86), (.07, .58)),   # from violet to pale blue
                 lamps=(ramps.Path(ramps.DUSK, (.45, .7, .85), (.06, .74)), ramps.Path(ramps.DUSK, (.35, .6, .85)))),
}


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


# ---- texture ---------------------------------------------------------------
def noise(x, y=0, seed=0):
    """a fixed number 0..1 for a cell"""
    return (math.sin(x * 12.9898 + y * 78.233 + seed * 37.719) * 43758.5453) % 1


def drift(x, y, seed=0):
    """slow noise 0..1 between whole numbers"""
    a, b = math.floor(x), math.floor(y)
    u, v = x - a, y - b
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return ((noise(a, b, seed) * (1 - u) + noise(a + 1, b, seed) * u) * (1 - v)
            + (noise(a, b + 1, seed) * (1 - u) + noise(a + 1, b + 1, seed) * u) * v)


def courses(w, h, worn=.3, joints=.4, seed=0):
    """Texture of blocks in rows: masonry, or plaster over masonry (few joints). worn: share of the wall whose blocks are darker;
    joints: share of the wall where the gaps between blocks show. A texture is fn(x, y) -> (steps of the local colour, cell)."""
    def at(x, y):
        j = math.floor(y / h)
        u = (x + noise(j, 1, seed) * w * .6 + (j % 2) * w * .5) / w
        i = math.floor(u)
        cut = .16 * (noise(i, j, seed + 2) - .5)                         # no two blocks of one length
        if u - i < .16 + cut and i % 3 == 0:
            i -= 1
        cx, cy = (i + .5) * w, (j + .5) * h
        old = drift(cx / (w * 2.1), cy / (h * 1.9), seed + 5) * .68 + noise(i, j, seed + 7) * .32
        open_ = drift(cx / (w * 2.6), cy / (h * 3.4), seed + 9)
        gap = y - j * h < 1 or (u - i) * w < 1
        step = -1 if old < .22 + worn * .5 else 1 if old > .86 else 0
        if gap and open_ < .15 + joints * .62:
            step -= 1
        return step, (i, j)
    return at


def boards(w, length=40, along='x', worn=.3, seed=0):
    """Texture of boards that run along x or y: each its own tone, thin streaks of grain, dark gaps, butt ends."""
    def at(x, y):
        a, b = (x, y) if along == 'x' else (y, x)
        j = math.floor(b / w)
        u = a / length + noise(j, 3, seed)
        i = math.floor(u)
        if b - j * w < 1 or (u - i) * length < 1:
            return -2, (i, j)
        tone = noise(i, j, seed)
        streak = drift(a / 7, math.floor(b) * 1.9, seed + 4)
        return (-1 if tone < worn else 0) + (-1 if streak < .2 else 1 if streak > .87 else 0), (i, j)
    return at


def tiles(w, h, worn=.3, seed=0):
    """Texture of overlapping rounded lobes, each shading the row under it: roof tiles, scales."""
    def at(x, y):
        j = math.floor(y / h)
        v = y / h - j
        up = (x + .5) / w + (j - 1) % 2 * .5                               # the lobe of the row above hangs into this one
        hang = .5 * math.sqrt(max(0., 1 - (2 * (up % 1) - 1) ** 2))
        if v < hang:
            i, j, shade = math.floor(up), j - 1, 0
        else:
            i, shade = math.floor((x + .5) / w + j % 2 * .5), v < hang + 1.2 / h
        return (-1 if noise(i, j, seed) < worn else 0) - shade, (i, j)
    return at


def streaks(length=9, amount=.25, along='x', seed=0):
    """Texture of long thin lenses of another tone: weathered plaster, bark, brushed metal, water."""
    def at(x, y):
        a, b = (x, y) if along == 'x' else (y, x)
        k = drift(a / length, math.floor(b / 2) * 1.7, seed)
        return -1 if k < amount * .8 else 1 if k > 1 - amount * .35 else 0, (math.floor(a / length), math.floor(b / 2))
    return at


def flecks(amount=.05, seed=0):
    """Texture of sparse marks two dots wide: stone, sand, paving."""
    def at(x, y):
        here = amount * (.3 + 1.4 * drift(x / 23, y / 11, seed + 1))
        return -1 if noise(math.floor(x / 2), y, seed) < here else 0, (math.floor(x / 9), math.floor(y / 5))
    return at


# ---- picture ---------------------------------------------------------------
class Lamp:
    """A light inside the picture. x, y, near: where the flame is.   reach: dots until it is gone.   halo: radius of the glow in the air.
    Dots within `free` of the flame never block it (its own glass and frame).
    hood: a shade over the flame, as the slope at which its light leaves (0 = nothing above the flame, .5 = a cone); None = bare."""

    def __init__(self, x, y, near, reach=60, halo=9, free=6, hood=None):
        self.x, self.y, self.near, self.reach, self.halo, self.free, self.hood = x, y, near, reach, halo, free, hood


class Frame:
    """The dots of a picture, each with its material, facing, nearness and part. Put surfaces from the farthest to the nearest."""
    simple = False                                      # cel.py has a Frame that shades in the simple way

    def __init__(self, w, h, day):
        self.w, self.h, self.day = w, h, day
        n = w * h
        self.mat, self.part, self.fix = [None] * n, [None] * n, [None] * n
        self.near, self.thick, self.off, self.face = [-1e6] * n, [0] * n, [0] * n, [(0, 0, 1)] * n
        self.actors, self.unshaded, self.meant, self.least, self.count = set(), set(), set(), {}, 0
        self.cell, self.back = [None] * n, [0] * n
        self.figure, self.set, self.shut = {}, {}, {}   # figure: part -> the figure it belongs to
        self.overhead, self.floors = [], set()          # overhead: shapes outside the picture whose shade falls on the floors
        self.lamps = []

    def put(self, shape, mat, near=0., thick=8., face=None, off=0, part=None, bulge=0., fix=None, actor=False, shaded=True, least=4,
            texture=None, tone=None, far=0, top=BRIGHT, wide=None, flat=None, figure=None):
        """shape: a Shape or a dict / set of dots.   mat: a Mat, or fn(x, y) -> Mat or None (a hole).
        near: how close to the viewer, in dots; number or fn(x, y). bulge: how much a round form comes forward.
        thick: how deep the thing is for its cast shadow (thin things throw short shadows, 0 none).
        face: which way it faces; vector, fn(x, y), or None for the shape's own form.
        off: the pattern, in whole steps of tone; number or fn(x, y).
        fix: one step whatever the light (sky, far things, deep openings); number or fn(x, y).
        part: dots of one part cast no shadow on each other. actor=True: a figure, which has an outline and shows more tones.
        figure: name of the figure when it is made of several parts ('smith/arm' belongs to 'smith' by itself): inside it no lines are drawn,
        the piece in front throws a shade on the one behind.
        far: 1 = one layer behind (without the brightest tone), 2 = the far arm, leg or wing (only the three dark tones), 3 = the lining behind
        them; number or fn(x, y).   top: the lightest tone allowed, such as BASE for a wall behind the figures.
        wide=True / False: spread the tones as on a wide or on a small surface; None decides by its size.
        flat=True: made of flat faces, one tone for each (a box); None looks at the form.
        shaded=False: nothing throws a shadow on it.   least: a patch of light or shade under so many dots is dropped.
        tone: fn(x, y) -> the step itself, for folds, bands and edges that you lay yourself; lines one dot wide and the outline stay.
        texture: what it is built of (courses, boards, tiles, streaks, flecks, or your own fn(x, y) -> (steps of tone, cell))."""
        if part is None:
            self.count += 1
            part = self.count
        px = shape.px if isinstance(shape, Shape) else shape
        if tone:
            face, shaded = (0, -.1, .99), False
            off = lambda x, y: tone(x, y) - BASE                                              # noqa: E731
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
            wear, self.cell[i] = texture(x, y) if texture else (0, None)
            self.off[i] += wear
            self.back[i] = far(x, y) if callable(far) else far
            self.meant.discard((x, y))                       # a dot laid by hand that is now covered
        if actor or figure:
            self.figure[part] = figure or (part.split('/')[0] if isinstance(part, str) and '/' in part else 'actor')
        if actor:
            self.actors.add(part)
        self.set[part] = {'top': top, 'laid': bool(tone), 'flat': flat, **({} if wide is None else {'wide': wide})}
        if not shaded:
            self.unshaded.add(part)
        if least != 4:
            self.least[part] = least
        return shape

    def dots(self, x, y, rows, legend, near=None, thick=8., part=None):
        """Dots laid by hand over what is there (eyes, a mouth, a glint); '.' and space are empty. legend: letter -> (Mat, step).
        With near they are a thing of their own that stands in the picture, such as a head: it throws a shadow and takes lamplight."""
        if near is not None:
            cells = {(int(x) + i, int(y) + j): legend[ch][0] for j, r in enumerate(rows) for i, ch in enumerate(r) if ch not in '. '}
            self.put(Shape(cells).puff(6), lambda a, b: cells[a, b], near=near, thick=thick, part=part, bulge=2, fix=BASE)
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                p = (int(x) + i, int(y) + j)
                if ch not in '. ' and 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                    k = p[1] * self.w + p[0]
                    self.mat[k], self.fix[k], self.off[k] = (*legend[ch], 0)
                    self.meant.add(p)

    def light(self, reach=90):
        """-> {(x, y): tone}: the shade first, then the light in what is left."""
        W, H, near, part, face = self.w, self.h, self.near, self.part, self.face
        lx, ly, lz = self.day.key
        gx, gy, gz = self.day.form
        d = math.hypot(lx, ly)
        ray = [(math.floor(lx / d * k + .5), math.floor(ly / d * k + .5), lz / d * k) for k in range(2, reach)]
        # shade under a piece that lies on another: strongest on the side of the light, gone after four dots
        rim = [(math.floor(math.cos(t) * r + .5), math.floor(math.sin(t) * r + .5), (1.25 - r * .25) * (.62 + .38 * (math.cos(t) * lx + math.sin(t) * ly) / d))
               for r in (1, 2, 3, 4) for t in (k * math.pi / 4 for k in range(8))]
        full = sum(q[2] for q in rim)
        overhead = set()
        for s in self.overhead:
            overhead |= set(s.px)
        step, cast, groups = {}, set(), {}
        self.shut = {}                                                       # how far a dot is covered by what lies in front of it, 0..1
        for y in range(H):
            for x in range(W):
                i = y * W + x
                if self.mat[i] is None:
                    continue
                if self.fix[i] is not None:
                    step[x, y] = self.fix[i]
                    continue
                n, h, p, who = face[i], near[i], part[i], self.figure.get(part[i])
                covered = 0.
                for a, b, k in rim:
                    X, Y = x + a, y + b
                    if 0 <= X < W and 0 <= Y < H and near[Y * W + X] > h + 1.2 and part[Y * W + X] != p:
                        covered += k
                self.shut[x, y] = covered = covered / full
                if p in self.floors and (x, y) in overhead:
                    cast.add((x, y))
                elif p not in self.unshaded:
                    for a, b, c in ray:                                      # walk toward the light: is something in the way?
                        X, Y = x + a, y + b
                        if X < 0 or Y < 0 or X >= W:
                            break
                        j = Y * W + X
                        if part[j] != p and near[j] > h + 1.2 and near[j] - self.thick[j] <= h + c <= near[j] \
                                and (who is None or self.figure.get(part[j]) != who):      # a figure shades itself only where its pieces touch
                            cast.add((x, y))
                            break
                groups.setdefault((p, id(self.mat[i])), []).append((x, y))
        for (p, _), dots in groups.items():
            self._tones(p, dots, step, cast, (gx, gy, gz), (lx, ly, lz))
        return step

    def _flat(self, p, dots):
        """is it made of flat faces, or round?"""
        W, set_, inside, bends = self.w, self.set.get(p, {}), set(dots), []
        if set_.get('flat') is not None:
            return set_['flat']
        for x, y in dots:
            n = self.face[y * W + x]
            for q in ((x + 3, y), (x, y + 3)):
                if q in inside:
                    m = self.face[q[1] * W + q[0]]
                    bends.append(1 - n[0] * m[0] - n[1] * m[1] - n[2] * m[2])
        return not bends or sorted(bends)[len(bends) // 2] < .0015

    def _tones(self, p, dots, step, cast, form, key):
        """The tones of one part."""
        W, set_ = self.w, self.set.get(p, {})
        kind, figure, off = self.mat[dots[0][1] * W + dots[0][0]].kind, p in self.figure, self.off
        f = {}
        for x, y in dots:
            n = self.face[y * W + x]
            f[x, y] = (n[0] * form[0] + n[1] * form[1] + n[2] * form[2], n[0] * key[0] + n[1] * key[1] + n[2] * key[2])
        flat = self._flat(p, dots)
        if kind == 'hair':
            ns = sorted(self.near[y * W + x] for x, y in dots)
            lo, hi = ns[len(ns) // 20], ns[-1 - len(ns) // 20]
        value, glint = {}, unit([a + b for a, b in zip(form, key)])
        for (x, y), (a, b) in f.items():
            v = a
            if kind == 'hair':
                v = .55 * a + .55 * max(0., min(1., (self.near[y * W + x] - lo) / ((hi - lo) or 1.)))
            value[x, y] = v - (.95 if figure else .55) * self.shut[x, y]
        # where one tone gives way to the next: by the angle to the light, drawn toward the shares that a surface of this size should have
        width = 2 * max(_distance(set(dots)).values())
        few = set_.get('wide', not figure or width > 26)
        share = (.10, .31, .66, .92) if few else (.17, .39, .64, .84)        # from dark to light, added up
        ranks = sorted(value[q] for q in dots if q not in cast) or [0.]
        fixed, pull = (-.14, .30, .68, .92), .3 if few else .72
        cuts = [a + (ranks[min(len(ranks) - 1, int(len(ranks) * s))] - a) * pull for a, s in zip(fixed, share)]
        for x, y in dots:
            i, (a, b), v = y * W + x, f[x, y], value[x, y]
            over = self.part[i - W] if y else p
            if set_.get('laid'):
                k = BASE
            elif kind == 'metal' and over != p and self.figure.get(over, 0) == self.figure.get(p) and self.near[i - W] > self.near[i]:
                k = DEEP                                                     # a seam: a dark line, and right under it a bright one
            elif kind == 'metal' and y > 1 and (x, y - 1) in f and self.part[i - 2 * W] not in (p, None) and figure and a > .45 \
                    and self.figure.get(self.part[i - 2 * W]) == self.figure.get(p) and self.near[i - 2 * W] > self.near[i]:
                k = BRIGHT
            elif flat:                                                       # one tone for the whole face
                k = LIGHT if b > .70 else BASE if b > .16 else SHADE if b > -.35 else DEEP
                if kind == 'metal':
                    k = BRIGHT if b > .86 else LIGHT if b > .58 else BASE if b > .30 else SHADE if b > .05 else DEEP
                if self.shut[x, y] > .5:
                    k -= 1
            elif kind == 'metal':
                n = self.face[i]
                q = n[0] * glint[0] + n[1] * glint[1] + n[2] * glint[2]      # how squarely it throws the light back to us
                if width < 10:                                               # no room for the narrow band: straight on to the dark
                    k = BRIGHT if q > .85 else LIGHT if q > .68 else BASE if q > .47 else DEEP if q > -.03 else LIGHT
                else:
                    k = BRIGHT if q > .88 else LIGHT if q > .71 else BASE if q > .45 else SHADE if q > .30 else DEEP if q > -.12 else LIGHT
                if self.shut[x, y] > .4:
                    k = min(k, SHADE if self.shut[x, y] < .6 else DEEP)
            else:
                k = DEEP + sum(v >= c for c in cuts)
            if (x, y) in cast:
                k = SHADE if k >= BASE and self.shut[x, y] < .5 else DEEP
            far = self.back[i]
            step[x, y] = max(DEEP, min(set_.get('top', BRIGHT), BRIGHT - far, max(DEEP, k - (far > 1)) + off[i]))

    def _even(self, step):
        """On cloth, skin and wood a tone touches only the next one: a brighter dot gives way until it does, so a crease gets soft sides.
        Metal has its hard bands, hair its strands, and tones that the script laid itself stay as they are."""
        W = self.w
        soft = {(x, y) for x, y in step if self.fix[y * W + x] is None and self.mat[y * W + x].kind in ('cloth', 'skin') and self.cell[y * W + x] is None
                and self.part[y * W + x] in self.figure and not self.set[self.part[y * W + x]]['laid'] and (x, y) not in self.meant}
        todo = list(soft)
        while todo:
            x, y = todo.pop()
            i, k = y * W + x, step[x, y]
            for a, b in N4:
                q = (x + a, y + b)
                if q in soft and step[q] > k + 1 and self.part[(y + b) * W + x + a] == self.part[i]:
                    step[q] = k + 1
                    todo.append(q)

    def _outline(self, step):
        """-> {dot on the outline of a figure: the tones beside it}, {dots in the gaps where its materials meet}"""
        W, H, edges, gaps = self.w, self.h, {}, set()
        for x, y in step:
            i = y * W + x
            p = self.part[i]
            if p not in self.actors or self.fix[i] is not None or (x, y) in self.meant:
                continue
            who, edge, inner = self.figure[p], False, []
            for a, b in N8:
                X, Y = x + a, y + b
                if not (0 <= X < W and 0 <= Y < H):
                    continue
                j = Y * W + X
                if self.figure.get(self.part[j]) != who:
                    edge = edge or not (a and b) and self.near[j] < self.near[i] - 1.5
                elif self.part[j] == p and (X, Y) in step:
                    inner.append(step[X, Y])
            if edge:
                edges[x, y] = inner
            elif self.shut.get((x, y), 0) > .74:
                gaps.add((x, y))
        return edges, gaps

    def _edges(self, step):
        """The outline of a figure in the dark tones of what it runs along, and INK in the gaps where its materials meet."""
        edges, gaps = self._outline(step)
        step.update({q: SHADE if inner and max(inner) >= LIGHT else DEEP for q, inner in edges.items()})
        step.update(dict.fromkeys(gaps, INK))

    def lamplight(self):
        """-> [{(x, y): level 0..4} for each lamp]. A dot is lit by how near the lamp is, how the surface faces it, and whether
        something stands between. The rings are whole steps; each block of a texture takes them a little earlier or later."""
        W, H, near, out = self.w, self.h, self.near, []
        for lamp in self.lamps:
            level, laid, R = {}, {}, lamp.reach
            for y in range(max(0, int(lamp.y - R)), min(H, int(lamp.y + R) + 1)):
                for x in range(max(0, int(lamp.x - R)), min(W, int(lamp.x + R) + 1)):
                    i = y * W + x
                    if self.mat[i] is None or self.mat[i].flat:
                        continue
                    level[x, y] = 0
                    who = self.figure.get(self.part[i])
                    laid[x, y] = 0 if who else max(-1, min(1, self.fix[i] - BASE if (x, y) in self.meant else self.off[i]))
                    dx, dy, dz = lamp.x - x - .5, lamp.y - y - .5, lamp.near - near[i]
                    D = math.sqrt(dx * dx + dy * dy + dz * dz)
                    if D >= R or lamp.hood is not None and -dy < lamp.hood * math.hypot(dx, dz):
                        continue
                    n = self.face[i]
                    facing = (n[0] * dx + n[1] * dy + n[2] * dz) / (D or 1)
                    k = (1 - (D / R) ** 2) ** 1.6 * max(0., .28 + .72 * facing)
                    c = self.cell[i]
                    k *= 1 + (.24 * (noise(c[0], c[1], 11) - .5) if c else .08 * math.sin(x * .31 + y * .23))
                    k *= 1 + .3 * laid[x, y]                                   # folds, bands and faces keep their tones in lamplight
                    if k < .08:
                        continue
                    flat = math.hypot(dx, dy)
                    for t in range(2, int(flat - lamp.free)):
                        q = t / flat
                        j = math.floor(y + .5 + dy * q) * W + math.floor(x + .5 + dx * q)
                        if self.part[j] != self.part[i] and (who is None or self.figure.get(self.part[j]) != who):
                            h = near[i] + dz * q
                            if near[j] > h + 1.2 and near[j] - self.thick[j] <= h:
                                break
                    else:
                        level[x, y] = 4 if k > .68 else 3 if k > .42 else 2 if k > .21 else 1
            # on a figure the light of a lamp is one connected shape over all of its pieces
            every = {(x, y): (self.figure.get(self.part[y * W + x], self.part[y * W + x]), self.cell[y * W + x] and 1, laid[x, y]) for x, y in level}
            size, people = {}, set(self.figure.values())
            for key in every.values():
                size[key] = size.get(key, 0) + 1
            settle(every, level, lambda key: size[key] * .06 if isinstance(key[0], str) and key[0] in people else max(10, min(140, size[key] * .012)))      # no slits of light on a wide floor
            out.append(level)
        return out

    def render(self, palette=None):
        """-> {(x, y): colour}. palette: snap every colour to the nearest of these."""
        W, H = self.w, self.h
        step = self.light()
        # the light's steps are cleaned into clusters; a pattern stays as it was laid
        same = {(x, y): (self.part[y * W + x], self.off[y * W + x], id(self.mat[y * W + x]))
                for x, y in step if (x, y) not in self.meant}
        metal = {q for q in same if self.mat[q[1] * W + q[0]].kind == 'metal' and self.part[q[1] * W + q[0]] in self.figure}
        bands = {q: step[q] for q in metal}
        settle(same, step, lambda key: self.least.get(key[0], 4))
        for q in metal:                                                     # the thin bands of metal stay, only its lone dots go
            if any(bands.get((q[0] + a, q[1] + b)) == bands[q] and same.get((q[0] + a, q[1] + b)) == same[q] for a, b in N8):
                step[q] = bands[q]
        lit = self.lamplight()
        if lit:                                       # where the edge of a lamp's light runs along the edge of a shadow no sliver is left
            n = len(lit)
            both = {q: sum(level.get(q, 0) * 8 ** (n - j) for j, level in enumerate(lit)) + k for q, k in step.items()}
            settle(same, both, lambda key: 7)
            step = {q: v % 8 for q, v in both.items()}
            lit = [{q: v // 8 ** (n - j) % 8 for q, v in both.items()} for j in range(n)]
        self._even(step)
        self._edges(step)
        self.tones = step
        level = {}
        for lamp, lv in zip(self.lamps, lit):
            for q, k in lv.items():
                level[q] = max(level.get(q, 0), k)
            for y in range(int(lamp.y - lamp.halo), int(lamp.y + lamp.halo) + 1):        # the glow in the air: two rings that lift what is behind them
                for x in range(int(lamp.x - lamp.halo), int(lamp.x + lamp.halo) + 1):
                    d = math.hypot(x + .5 - lamp.x, y + .5 - lamp.y) / (lamp.halo or 1)
                    if d < 1 and (x, y) in step and self.near[y * W + x] <= lamp.near + 1.5:
                        level[x, y] = max(level.get((x, y), 0), 4 if d < .6 else 2)
        out = {(x, y): self.day.tone(self.mat[y * W + x], k, level.get((x, y), 0)) for (x, y), k in step.items()}
        return tidy(snap(out, palette) if palette else out, self.meant)


def _hue(c):
    """OKLab with hue counted double: when colours are few, a brown may turn a little darker but not green"""
    L, a, b = rgb_to_oklab(rgb(c))
    return L, 2 * a, 2 * b


def snap(pic, palette):
    lab = [(_hue(c), rgb(c)) for c in palette]
    to = {c: min(lab, key=lambda k: math.dist(_hue(c), k[0]))[1] for c in set(pic.values())}
    return {p: to[c] for p, c in pic.items()}


def palette_of(pics, near=.05, keep=()):
    """Few colours: of tones that look alike the one that covers more stays, and rare tones give way sooner.
    pics: every picture that shall share the colours.   keep: accents that stay however small they are."""
    keep, cnt = {rgb(c) for c in keep}, {}
    for pic in pics:
        for c in pic.values():
            cnt[c] = cnt.get(c, 0) + 1
    all_dots, kept = sum(cnt.values()), []
    for c in sorted(cnt, key=lambda c: (-cnt[c], c)):
        lab = _hue(c)
        wide = near * (1 if cnt[c] > all_dots * .0028 else 1.7 if cnt[c] > all_dots * .0007 else 3.2)
        if c in keep or all(math.dist(lab, k[0]) >= wide for k in kept):
            kept.append((lab, c))
    return ['#%02x%02x%02x' % c for _, c in kept]


def lone_dots(pic, like=.08):
    """Dots that match none of their eight neighbours.   like: how far apart (OKLab) two colours still count as alike;
    0 = only the very same colour matches, the strict count that tells how much fine detail a picture has."""
    lab = {c: rgb_to_oklab(c) for c in set(pic.values())}
    out = []
    for (x, y), c in pic.items():
        near = [pic[x + a, y + b] for a, b in N8 if (x + a, y + b) in pic]
        if near and all(math.dist(lab[c], lab[q]) > like for q in near):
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
    look, get = top, top.get
    for _ in range(3):
        change = {}
        for x, y in look:
            i, k, same4 = top[x, y], idx[x, y], 0
            for q in ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)):
                if get(q) == i and idx[q] == k:
                    same4 += 1
            if same4 > 2:                               # well inside its cluster
                continue
            near = [idx[x + a, y + b] for a, b in N8 if get((x + a, y + b)) == i]
            if len(near) < 3:
                continue
            best = max(set(near), key=lambda v: (near.count(v), -v))
            if best != k and (same4 == 0 or near.count(best) >= 6 or (same4 == 1 and near.count(k) <= 2)):
                change[x, y] = best
        if not change:
            break
        idx.update(change)
        look = {q for x, y in change for q in [(x, y)] + [(x + a, y + b) for a, b in N8] if q in top}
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
