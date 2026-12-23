"""Lit pixel art -- a picture is a stack of surfaces, and the light on them is computed.

Method distilled from Pixelcore (github.com/xikhar/pixelcore, MIT), written new for the Python standard library:
  1. A picture is planes: sky, far, mid, play, near. The farther, the fewer tones, the paler, the smaller the detail.
  2. A surface is three separate choices: a SHAPE (which dots), a FORM (which way each dot faces and how near it is)
     and a MATERIAL (one local colour, and a pattern that moves a dot by whole steps of tone).
  3. Light is computed from the form, never painted. One key light; what turns away from it or lies behind something
     nearer is in shade. Cast shadows tie things to the ground and the wall, and carry the diagonals of the picture.
  4. Things are told apart by value and depth, not by lines. Only actors keep a line, on the side away from the light.
  5. An actor is a body doing something, readable as a silhouette; big shapes and light first, details last.
  6. Marks are clusters of two dots or more. About 70 % of a picture is calm; detail gathers where the eye should go.
  7. Texture follows structure: every patch of tone is a run of the thing's own blocks, boards or tiles, never a round stain.
     It moves the local colour, not the light. A lamp's rings of light break on the same blocks.

Colour is computed too (James Gurney, "Color and Light", and Pixelcore agree on this):
  - a material has ONE local colour, a mid-tone as it looks without light. Nobody picks a colour for its light or shade
  - sunlit = local colour x (sun + sky); shade = local colour x sky, bluer on faces that look up, warmer on faces that
    look down at a sunlit floor. So every light shares the sun's hue and every shade the sky's, and the picture holds together
  - light goes through skin, leaves and thin cloth: their shade keeps more colour
  - air: the farther a plane, the more it takes the colour of the haze and the less contrast it keeps
  - a gamut mask: all colours stay inside one shape on the colour wheel; one accent may reach to its edge
  - tones move in whole steps (cel shading), and the picture is snapped to the 24-96 colours that the light really makes
Change the Day and the same picture is drawn at another hour.
"""
import math

from .color import rgb_to_oklab

INK, DEEP, SHADE, BASE, LIGHT, COOL, WARM = range(7)       # COOL, WARM: shade that sees the sky, shade that sees a sunlit floor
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


def _lin(c):
    return tuple(x / 3294.6 if x <= 10 else ((x / 255 + .055) / 1.055) ** 2.4 for x in rgb(c))


def _enc(v):
    return tuple(int(round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055))) for x in (min(1., max(0., x)) for x in v))


class Mat:
    """color: the local colour, a mid-tone without light.   through: how much light passes (thin cloth and leaves .2-.4).
    flesh=True: skin, whose shade glows red.   air: 0..1, the share of haze in front of it.   flat=True: the colour as it is
    (sky, water: they show other light, not their own surface)."""

    def __init__(self, color, through=0., flesh=False, air=0., flat=False):
        self.color, self.through, self.flesh, self.air, self.flat = rgb(color), through, flesh, air, flat

    def at(self, air):
        """the same material farther away"""
        return Mat(self.color, self.through, self.flesh, air, self.flat)


class Day:
    """One light for the whole picture.
    key: direction TO the sun (x right, y down, z to the viewer).   sun, sky, bounce, haze: colours of the light, linear rgb.
    gamut: corners of the mask, (hue in degrees, chroma) in OKLCH going round the wheel; None = no mask."""

    def __init__(self, key, sun, sky, bounce, haze, gamut=None, expose=1.):
        self.key, self.sun, self.sky, self.bounce, self.haze, self.expose = unit(key), sun, sky, bounce, haze, expose
        self.gamut = gamut and [(c * math.cos(math.radians(h)), c * math.sin(math.radians(h))) for h, c in gamut]
        self.seen = {}

    def tone(self, m, step, wear=0, lamp=None):
        """The colour of a material in this light, one of seven steps.
        wear: steps of the local colour itself (texture).   lamp: extra light that arrives, linear rgb."""
        k = (m.color, m.through, m.flesh, m.air, m.flat, step, wear, lamp)
        if k not in self.seen:
            self.seen[k] = self._tone(m, step, wear, lamp or (0., 0., 0.))
        return self.seen[k]

    def _tone(self, m, step, wear, lamp):
        if m.flat:
            return m.color
        local = [c * .66 ** -wear for c in _lin(m.color)]
        direct = {BASE: .72, LIGHT: 1.}.get(step, 0.)
        fill = {INK: .17, DEEP: .56}.get(step, 1.)
        out = []
        for i, c in enumerate(local):
            sky = self.sky[i] * {COOL: 1.12, WARM: .62}.get(step, .92)
            floor = self.bounce[i] * {COOL: .1, WARM: 1.}.get(step, .35)
            v = c * (self.sun[i] * direct + (sky + floor) * fill)
            glow = c * lamp[i] * {INK: .12, DEEP: .6}.get(step, 1.)
            if not direct and step != INK:
                v += m.through * c ** 1.35 * self.sun[i] * fill               # light that comes through
                if m.flesh:
                    v *= (1.72, 1.06, .80)[i]
            v = (v + glow) * self.expose
            v = v if v < .72 else .72 + .28 * (1 - math.exp(-(v - .72) / .28))   # bright tones bend, they do not clip
            out.append(v + (self.haze[i] - v) * m.air)
        return self.mask(_enc(out))

    def mask(self, c):
        """Gamut mask: a colour outside the shape is drawn toward the middle of the shape until it lies on its edge."""
        if not self.gamut:
            return c
        L, a, b = rgb_to_oklab(c)
        g = self.gamut
        ca, cb = sum(p[0] for p in g) / len(g), sum(p[1] for p in g) / len(g)

        def inside(t):
            x, y = ca + (a - ca) * t, cb + (b - cb) * t
            side = [(q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0]) for p, q in zip(g, g[1:] + g[:1])]
            return all(k >= 0 for k in side) or all(k <= 0 for k in side)
        t = 1.
        while t > 0 and not inside(t):
            t -= .04
        return tuple(int(round(255 * min(1, max(0, x)))) for x in _lab_rgb(L, ca + (a - ca) * t, cb + (b - cb) * t)) if t < 1 else c


def unit(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.
    return tuple(x / n for x in v)


UP = unit((0, -.78, .62))                       # a floor seen from standing height

DAYS = {
    # afternoon: a warm sun against a blue sky; shade is lit by the sky alone, so it turns cool
    'day': Day(key=(-.58, -.66, .48), sun=(1.50, 1.30, .96), sky=(.32, .43, .80), bounce=(.24, .17, .10), haze=(.56, .70, .82),
               gamut=((25, .19), (60, .17), (95, .16), (135, .13), (245, .14), (290, .11), (350, .15))),
    # a clear night: weak moonlight, everything else is up to the lamps
    'night': Day(key=(-.58, -.66, .48), sun=(.13, .23, .56), sky=(.050, .068, .25), bounce=(.03, .02, .06), haze=(.06, .10, .28)),
    # the hour before sunset: a low orange sun, violet shade, dusty rose air
    'golden': Day(key=(-.72, -.58, .46), sun=(1.72, 1.04, .50), sky=(.27, .25, .54), bounce=(.24, .12, .07), haze=(.82, .55, .44),
                  gamut=((20, .19), (55, .17), (90, .15), (130, .08), (265, .10), (305, .11))),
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
    """A light inside the picture. x, y, near: where the flame is.   color: linear rgb.   reach: dots until it is gone.
    halo: radius of the glow in the air around the flame.   Dots within `free` of the flame never block it (its own glass and frame).
    hood: a shade over the flame, as the slope at which its light leaves (0 = nothing above the flame, .5 = a cone); None = bare."""

    def __init__(self, x, y, near, color=(1.5, .80, .28), reach=60, halo=9, free=6, hood=None):
        self.x, self.y, self.near, self.color, self.reach, self.halo, self.free = x, y, near, color, reach, halo, free
        self.hood = hood

    def add(self, level, light=(0., 0., 0.)):
        """the light on a surface after this lamp has added one of its four steps"""
        return tuple(round(g + c * (0., .14, .32, .62, 1.)[level], 3) for g, c in zip(light, self.color))

    def tones(self, day, mat, step=BASE):
        """the colours of a material in this lamp's light: accents to keep in the palette, such as skin"""
        return [day.tone(mat, step, 0, self.add(k)) for k in (1, 2, 3, 4)]


class Frame:
    """The dots of a picture, each with its material, facing, nearness and part. Put surfaces from the farthest to the nearest."""

    def __init__(self, w, h, day):
        self.w, self.h, self.day = w, h, day
        n = w * h
        self.mat, self.part, self.fix = [None] * n, [None] * n, [None] * n
        self.near, self.thick, self.off, self.face = [-1e6] * n, [0] * n, [0] * n, [(0, 0, 1)] * n
        self.actors, self.unshaded, self.meant, self.least, self.count = set(), set(), set(), {}, 0
        self.wear, self.cell = [0] * n, [None] * n
        self.overhead, self.floors = [], set()          # overhead: shapes outside the picture whose shade falls on the floors
        self.lamps = []

    def put(self, shape, mat, near=0., thick=8., face=None, off=0, part=None, bulge=0., fix=None, actor=False, shaded=True, least=4,
            texture=None, tone=None):
        """shape: a Shape or a dict / set of dots.   mat: a Mat, or fn(x, y) -> Mat or None (a hole).
        near: how close to the viewer, in dots; number or fn(x, y). bulge: how much a round form comes forward.
        thick: how deep the thing is for its cast shadow (thin things throw short shadows, 0 none).
        face: which way it faces; vector, fn(x, y), or None for the shape's own form.
        off: the pattern, in whole steps of tone; number or fn(x, y).
        fix: one step whatever the light (sky, far things, deep openings); number or fn(x, y).
        part: dots of one part cast no shadow on each other. actor=True keeps a line on the side away from the light.
        shaded=False: nothing throws a shadow on it.   least: a patch of light or shade under so many dots is dropped.
        tone: fn(x, y) -> the step itself, for folds, bands and edges that you lay yourself; lines one dot wide and the outline stay.
        texture: what it is built of (courses, boards, tiles, streaks, flecks, or your own fn(x, y) -> (steps of the local colour, cell))."""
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
            self.wear[i], self.cell[i] = texture(x, y) if texture else (0, None)
            self.meant.discard((x, y))                       # a dot laid by hand that is now covered
        if actor:
            self.actors.add(part)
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
                    self.mat[k], self.fix[k], self.off[k], self.wear[k] = (*legend[ch], 0, 0)
                    self.meant.add(p)

    def light(self, reach=90):
        """-> {(x, y): step}. In light a dot is BASE, or LIGHT where it faces the sun; out of light SHADE (COOL if it
        faces the sky, WARM if it faces a sunlit floor); DEEP in corners."""
        W, H, near = self.w, self.h, self.near
        lx, ly, lz = self.day.key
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
                k = max(DEEP, min(LIGHT, k + self.off[i]))
                step[x, y] = k if k != SHADE or not dark else COOL if n[1] < -.4 else WARM if n[1] > .35 else SHADE
        return step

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
                    laid[x, y] = max(-1, min(1, self.fix[i] - BASE if (x, y) in self.meant else self.off[i]))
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
                        if self.part[j] != self.part[i]:
                            h = near[i] + dz * q
                            if near[j] > h + 1.2 and near[j] - self.thick[j] <= h:
                                break
                    else:
                        level[x, y] = 4 if k > .68 else 3 if k > .42 else 2 if k > .21 else 1
            every = {(x, y): (self.part[y * W + x], self.cell[y * W + x] and 1, laid[x, y]) for x, y in level}
            size = {}
            for key in every.values():
                size[key] = size.get(key, 0) + 1
            settle(every, level, lambda key: max(10, min(140, size[key] * .012)))      # no slits of light on a wide floor
            out.append(level)
        return out

    def render(self, palette=None):
        """-> {(x, y): colour}. palette: snap every colour to the nearest of these."""
        W, H = self.w, self.h
        step = self.light()
        # the light's steps are cleaned into clusters; a pattern stays as it was laid
        same = {(x, y): (self.part[y * W + x], self.off[y * W + x], id(self.mat[y * W + x]))
                for x, y in step if (x, y) not in self.meant}
        settle(same, step, lambda key: self.least.get(key[0], 4))
        lit = self.lamplight()
        if lit:                                       # where the edge of a lamp's light runs along the edge of a shadow no sliver is left
            n = len(lit)
            both = {q: sum(level.get(q, 0) * 8 ** (n - j) for j, level in enumerate(lit)) + k for q, k in step.items()}
            settle(same, both, lambda key: 7)
            step = {q: v % 8 for q, v in both.items()}
            lit = [{q: v // 8 ** (n - j) % 8 for q, v in both.items()} for j in range(n)]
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
                    k = DEEP if (fx * self.day.key[0] + fy * self.day.key[1]) / math.hypot(fx, fy) > .3 else INK
            glow = None
            for lamp, level in zip(self.lamps, lit):
                if level.get((x, y)):
                    glow = lamp.add(level[x, y], glow or (0., 0., 0.))
            out[x, y] = self.day.tone(self.mat[i], k, self.wear[i], glow)
        for lamp in self.lamps:                       # the glow in the air: two flat rings, deeper in hue than the flame, on what is darker
            R, top = lamp.halo, max(lamp.color)
            air = [(c / top) ** 1.5 for c in lamp.color]
            for y in range(int(lamp.y - R), int(lamp.y + R) + 1):
                for x in range(int(lamp.x - R), int(lamp.x + R) + 1):
                    d = math.hypot(x + .5 - lamp.x, y + .5 - lamp.y) / (R or 1)
                    if d < 1 and (x, y) in out and self.near[y * W + x] <= lamp.near + 1.5 and (x, y) not in self.meant:
                        v = _lin(out[x, y])
                        if v[1] < air[1]:
                            out[x, y] = _enc([a + (b - a) * (.6 if d < .55 else .22) for a, b in zip(v, air)])
        return tidy(snap(out, palette) if palette else out, self.meant)


def _hue(c):
    """OKLab with hue counted double: when colours are few, a brown may turn a little darker but not green"""
    L, a, b = rgb_to_oklab(rgb(c))
    return L, 2 * a, 2 * b


def snap(pic, palette):
    lab = [(_hue(c), rgb(c)) for c in palette]
    to = {c: min(lab, key=lambda k: math.dist(_hue(c), k[0]))[1] for c in set(pic.values())}
    return {p: to[c] for p, c in pic.items()}


def palette_of(pics, near=.075, keep=()):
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
