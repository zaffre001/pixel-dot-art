"""Four coloring rules that light alone does not give (references/coloring.md, rules 3-5).

  "surface": "metal"   the order of the bands makes the material: light, middle,
                       dark, and then light again
  "folds": 3           cloth: valleys and ridges that start as a point where the
                       cloth hangs and widen towards the hem
  "piece": true        pieces of one group are told apart by shade on the lower
                       piece, a wedge that is thick at its root and gone at its tip
  "far": true          the same ramp without its light tones

All of them work on tone levels (-2 ... +2), so they need no new color and survive
recoloring. A scene that uses none of them renders exactly as before.
"""
import math

SURFACES = ('cloth', 'metal')
# metal: tone by the distance from the highlight (0) to the rim turned away from
# the light (1). The darkest band stays inside; the rim gets light again.
METAL = ((0.17, 2), (0.29, 1), (0.50, 0), (0.60, -1), (0.84, -2), (9.0, 1))
# from 5 to 8 dots across the thin -1 band would be lost: go straight to the dark
METAL_NARROW = ((0.17, 2), (0.25, 1), (0.45, 0), (0.80, -2), (9.0, 1))
HIGHLIGHT = 0.4          # how far the highlight sits from the middle towards the light
NARROW = 9
FAR_MAX = 3
WEDGE = 0.32             # depth of the shade under a piece, as a share of its thickness
SMALL_PIECE = 14         # thinner pieces are rounded across their length only
VALLEY, RIDGE = 0.21, 0.18   # half the width of a valley / ridge at the hem, as a share of its fold
THIN = 0.8               # half the width where a fold starts: thinner lines break up into dots
RIDGE_LATER = 0.18       # a ridge starts a little below its valley
FOLD_WIDTH, WIDE_FOLD = 13, 25     # "folds": true -- dots of hem per fold for the first three, and for the others
COVERED = 0.3           # a small piece covered less than this takes the direction of its group


def surface_of(shape, palette):
    """'metal' or 'cloth': the shape's own word first, then that of its material."""
    s = shape.spec.get('surface')
    if s is None:
        s = getattr(palette, 'surfaces', {}).get(str(shape.spec.get('material', '')).lower(), 'cloth')
    if s not in SURFACES:
        raise ValueError(f"shape #{shape.index}: unknown surface {s!r} (use {', '.join(SURFACES)})")
    return s


def across(shape):
    """How many dots the shape measures across its bands."""
    if shape.type == 'capsule':
        return 2 * shape.hw
    x0, y0, x1, y1 = shape.bbox()
    if shape.form == 'cylinder':
        return y1 - y0 if shape.spec.get('axis', 'v') == 'h' else x1 - x0
    return min(x1 - x0, y1 - y0)


def is_metal(shape, palette):
    """Bands need a round form and 5 dots; anything flatter or thinner is lit as usual."""
    return surface_of(shape, palette) == 'metal' and shape.form not in ('flat', 'gradient') and across(shape) >= 5


def far_steps(shape):
    """0 near, 1 one layer behind, 2 (= true) the far side of a body, 3 the lining behind it."""
    v = shape.spec.get('far', 0)
    n = 2 if v is True else 0 if v in (False, None) else v
    if n not in range(FAR_MAX + 1):
        raise ValueError(f"shape #{shape.index}: 'far' is true or 0-{FAR_MAX}, not {v!r}")
    return n


def far_level(level, steps):
    """The lightest tone drops one step per layer; from the second layer on the
    other tones drop one step too, so the near side's base is the far side's light."""
    if not steps:
        return level
    return max(-2, min(level - (1 if steps > 1 else 0), 2 - steps))


def metal_level(shape, normal, light, turned=False):
    """turned: the normal already runs from the shaded to the lit side (Pieces.normal)"""
    d = math.hypot(light[0], light[1]) or 1.0
    lx, ly = light[0] / d, light[1] / d
    nx, ny = normal[0], normal[1]
    if shape.form == 'cylinder' and not turned:
        # bands run along the axis: only the side of the tube counts, not how
        # squarely that side faces the light
        ax, ay, _ = shape.axis_vec()
        side = 1 if lx * -ay + ly * ax >= 0 else -1
        f = abs((nx * -ay + ny * ax) * side - HIGHLIGHT)
    else:
        f = math.hypot(nx - lx * HIGHLIGHT, ny - ly * HIGHLIGHT)
    f /= 1 + HIGHLIGHT
    return next(t for limit, t in (METAL_NARROW if across(shape) < NARROW else METAL) if f < limit)


class Pieces:
    """Shading of the shapes marked "piece": .shade is {dot: darkest tone it may
    keep}, .normal(shape, x, y) the rounded side of a small piece."""

    def __init__(self, owner, shapes, W, H, light):
        self.shade, self.axis = {}, {}
        groups = {}
        for p, o in enumerate(owner):
            if o is not None and shapes[o].spec.get('piece'):
                groups.setdefault(shapes[o].group, {}).setdefault(o, []).append((p % W, p // W))
        d = math.hypot(light[0], light[1]) or 1.0
        self.light = light = light[0] / d, light[1] / d
        for pieces in groups.values():
            attached = {o: self._root(shapes[o], seen, pieces) for o, seen in pieces.items()}
            axes = {o: self._towards(seen, attached[o][0]) for o, seen in pieces.items() if attached[o]}
            # the way the group hangs, from the pieces that are properly covered
            mx, my = (sum(a[i] * attached[o][1] for o, a in axes.items()) for i in (0, 1))
            k = math.hypot(mx, my)
            for o, seen in pieces.items():
                sh, root, axis = shapes[o], attached[o] and attached[o][0], axes.get(o)
                n = len(sh.mask)
                cx, cy = sum(x for x, _ in sh.mask) / n, sum(y for _, y in sh.mask) / n
                size = 2 * max(sh.edge_distance(x + 0.5, y + 0.5) for x, y in sh.mask)
                if size < SMALL_PIECE:
                    if (root is None or attached[o][1] < COVERED * n) and k > 1e-6:
                        # only brushed by a neighbour, or on top of all: lean like the others
                        axis = mx / k, my / k
                        back = min((x - cx) * axis[0] + (y - cy) * axis[1] for x, y in sh.mask)
                        root = cx + axis[0] * back, cy + axis[1] * back
                    if axis:
                        self.axis[o] = axis + (size / 2, cx, cy)
                above = [q for b, dots in pieces.items() if b > o for q in dots]
                if above and root:
                    self._wedge(seen, above, root, max(1.5, min(6.0, WEDGE * size)), light, W)

    @staticmethod
    def _root(sh, seen, pieces):
        """(point, weight) where the piece is attached: given, or the middle of
        what others cover. None when nothing lies on it."""
        if 'root' in sh.spec:
            r = sh.spec['root']
            if not isinstance(r, (list, tuple)) or len(r) != 2:
                raise ValueError(f"shape #{sh.index}: 'root' is the point [x, y] where the piece is attached")
            return (float(r[0]) - 0.5, float(r[1]) - 0.5), len(sh.mask)
        s = set(seen)
        covered = [q for q in sh.mask if q not in s]
        if not covered or max(pieces) == sh.index:
            return None
        n = len(covered)
        return (sum(x for x, _ in covered) / n, sum(y for _, y in covered) / n), n

    @staticmethod
    def _towards(seen, root):
        n = len(seen)
        ax, ay = sum(x for x, _ in seen) / n - root[0], sum(y for _, y in seen) / n - root[1]
        k = math.hypot(ax, ay)
        return (ax / k, ay / k) if k > 0.5 else (0.0, 1.0)

    def _wedge(self, seen, above, root, depth, light, W):
        length = max(math.hypot(x - root[0], y - root[1]) for x, y in seen) or 1.0
        for x, y in seen:
            dist, ax, ay = min((math.hypot(x - a, y - b), a, b) for a, b in above)
            reach = depth * (1 - math.hypot(x - root[0], y - root[1]) / (0.85 * length))
            if (ax - x) * light[0] + (ay - y) * light[1] < 0:   # the upper piece lies away from the light
                reach *= 0.4
            if dist <= reach:
                self.shade[y * W + x] = -2 if dist <= reach - depth / 2 else -1

    def normal(self, sh, x, y):
        """A small piece shows little more than the end that hangs out, and that
        end alone would be all shadow. So it is rounded across its length: one
        side light, the other in shade. None: use the shape's own form."""
        if sh.index not in self.axis:
            return None
        ax, ay, half, cx, cy = self.axis[sh.index]
        s = max(-0.95, min(0.95, ((x - cx) * -ay + (y - cy) * ax) / half))
        if self.light[0] * -ay + self.light[1] * ax < 0:
            s = -s
        # +s is the light side whichever way the piece points; a feather that
        # points at the light would otherwise come out flat
        return self.light[0] * s, self.light[1] * s, math.sqrt(1 - s * s)


class Folds:
    """Folds of one hanging cloth shape: .change(x, y) is how many tones a dot
    moves. A valley starts as a point somewhere below the hanging edge and widens
    towards the hem; its lit bank is a ridge with the lightest tone inside."""

    def __init__(self, sh, light):
        folds = sh.spec['folds']
        ax, ay = self._direction(sh)
        self.a, self.b = (ax, ay), (ay, -ax)
        rows = {}
        for x, y in sh.mask:
            k = int(round(x * ax + y * ay))
            w = x * ay - y * ax
            lo, hi = rows.get(k, (w, w))
            rows[k] = min(lo, w), max(hi, w)
        ks = sorted(rows)
        self.top, self.hem = (ks[0], ks[-1]) if ks else (0, 0)
        # the folds follow the sides of the cloth, but not the curve of its hem
        widest = max(ks, key=lambda k: rows[k][1] - rows[k][0]) if ks else 0
        for k in ks:
            if k > widest and k > self.top + 0.6 * (self.hem - self.top):
                rows[k] = rows[widest]
        r = max(2, (self.hem - self.top) // 14)
        near = {k: [rows[j] for j in range(k - r, k + r + 1) if j in rows] for k in ks}
        self.rows = {k: tuple(sum(q[i] for q in v) / len(v) for i in (0, 1)) for k, v in near.items()}
        width = rows[widest][1] - rows[widest][0] + 1 if ks else 0
        self.valleys = self._valleys(sh, folds, width)
        self.lit = 1 if light[0] * self.b[0] + light[1] * self.b[1] <= 0 else -1    # the bank that faces the light

    @staticmethod
    def _direction(sh):
        """Unit vector from where the cloth hangs to its hem; straight down unless 'hang' is given."""
        h = sh.spec.get('hang')
        if h is None or not sh.mask:
            return 0.0, 1.0
        if not isinstance(h, (list, tuple)) or len(h) != 2:
            raise ValueError(f"shape #{sh.index}: 'hang' is the point [x, y] the cloth hangs from")
        n = len(sh.mask)
        dx, dy = sum(x for x, _ in sh.mask) / n + 0.5 - h[0], sum(y for _, y in sh.mask) / n + 0.5 - h[1]
        d = math.hypot(dx, dy)
        return (dx / d, dy / d) if d > 0.5 else (0.0, 1.0)

    @staticmethod
    def _valleys(sh, folds, width):
        """[(place across 0-1, start along 0-1, share of the hem)]"""
        if isinstance(folds, (list, tuple)):
            pairs = [f if isinstance(f, (list, tuple)) else (f, None) for f in folds]
            ok = pairs and all(len(p) == 2 and 0 <= p[0] <= 1 and (p[1] is None or 0 <= p[1] < 1) for p in pairs)
            if not ok:
                raise ValueError(f"shape #{sh.index}: 'folds' as a list holds places across the cloth (0-1), "
                                 "or [place, start] with the start along it (0-1)")
            n = len(pairs)
            return [(p, _start(i) if s is None else s, 1.0 / n) for i, (p, s) in enumerate(pairs)]
        if folds is True:
            n = max(1, int(min(width / FOLD_WIDTH, 3 + max(0, width - 3 * FOLD_WIDTH) / WIDE_FOLD) + 0.5))
        elif isinstance(folds, int) and 1 <= folds <= 40:
            n = folds
        else:
            raise ValueError(f"shape #{sh.index}: 'folds' is true, a number from 1, or a list of places, not {folds!r}")
        # no two folds alike: fixed shifts, more of them where there are many folds
        wild = 1 if n < 4 else 1.7
        return [((i + 0.5 + 0.18 * wild * math.sin(2.4 * i + 0.8)) / n, _start(i),
                 (1 + 0.2 * wild * math.sin(4.1 * i + 2)) / n) for i in range(n)]

    def change(self, x, y):
        u, w = x * self.a[0] + y * self.a[1], x * self.b[0] + y * self.b[1]
        k = int(round(u))
        if k not in self.rows:      # a dot added when the outline was rounded
            k = min(self.rows, key=lambda j: abs(j - k))
        lo, hi = self.rows[k]
        v = (u - self.top) / max(1.0, self.hem - self.top)
        width = hi - lo + 1
        out = 0.0
        for place, start, share in self.valleys:
            t = (v - start) / (1 - start)
            if t <= 0:
                continue
            d = (w - lo + 0.5 - place * width) * self.lit       # > 0: the bank that faces the light
            half = max(THIN, VALLEY * share * width * t ** 0.85)
            if abs(d) <= half:
                return -1.0 - min(1.0, (half - abs(d)) / 1.4)
            t = (t - RIDGE_LATER) / (1 - RIDGE_LATER)
            if t <= 0:
                continue
            ridge = max(THIN, RIDGE * share * width * t)
            r = d - half - 1 - ridge
            if abs(r) <= ridge:
                # the lightest part leans to the valley it rises from, and stops before the hem
                core = (ridge - abs(r + 0.25 * ridge)) / 1.4
                out = max(out, 1.0 + (min(1.0, max(0.0, core)) if self.hem - u > 2 else 0.0))
        return out


def _start(i):
    """Folds start at different heights: 0.06 - 0.48 of the way down."""
    return 0.06 + 0.42 * ((0.15 + 0.618 * i) % 1.0)


def tone_place(value, limits):
    """The tone as a number between the steps: light + folds can then be added up."""
    marks = [(t, k - 1.5) for k, t in enumerate(limits)]
    if value <= marks[0][0]:
        return max(-2.0, marks[0][1] - (marks[0][0] - value) / 0.2)
    for (a, i), (b, j) in zip(marks, marks[1:]):
        if value < b:
            return i + (value - a) / (b - a) * (j - i)
    return min(2.0, marks[-1][1] + (value - marks[-1][0]) / 0.2)


def step_by_step(level, dots, W):
    """Inside one cloth no dot is more than one tone above its neighbour: the
    light side gives way, so a valley always gets its dark banks."""
    todo = sorted((p for p in dots if level[p] is not None), key=lambda p: level[p])
    for want in range(-2, 2):
        for p in [q for q in todo if level[q] == want]:
            for q in (p - W, p + W) + ((p - 1,) if p % W else ()) + ((p + 1,) if p % W < W - 1 else ()):
                if q in dots and level[q] is not None and level[q] > want + 1:
                    level[q] = want + 1
