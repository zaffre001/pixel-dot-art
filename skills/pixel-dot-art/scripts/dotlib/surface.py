"""Three coloring rules that light alone does not give (references/coloring.md, rules 3-5).

  "surface": "metal"   the order of the bands makes the material: light, middle,
                       dark, and then light again
  "piece": true        pieces of one group are told apart by shade on the lower
                       piece, a wedge that is thick at its root and gone at its tip
  "far": true          the same ramp without its light tones

All three work on tone levels (-2 ... +2), so they need no new color and survive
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
