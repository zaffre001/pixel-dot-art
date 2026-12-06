"""Scene primitives rasterised onto the fixed pixel grid.

Coordinates are in *dots* (logical pixels). Pixel (x, y) covers the square
[x, x+1) x [y, y+1); its centre is (x+0.5, y+0.5). A shape owns a pixel when
at least half of the pixel's 4x4 sub-samples fall inside it, so every edge is
snapped to whole dots -- there is never a half-dot or a mixed-size dot.

Each shape also yields a surface normal per pixel (its "form"), which is what
the renderer lights to pick shadow / base / light tones.
"""
import math

SS = 4  # sub-samples per axis for coverage

DEFAULT_FORM = {
    'circle': 'sphere', 'ellipse': 'sphere', 'capsule': 'cylinder',
    'rect': 'flat', 'polygon': 'dome', 'line': 'flat', 'pixels': 'flat',
}


def _norm(x, y, z):
    d = math.sqrt(x * x + y * y + z * z) or 1.0
    return (x / d, y / d, z / d)


def _in_poly(pts, x, y):
    inside = False
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def bresenham(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


class Shape:
    def __init__(self, spec, index):
        self.spec = spec
        self.index = index
        self.type = spec.get('type', 'ellipse')
        if self.type not in DEFAULT_FORM:
            raise ValueError(f"shape #{index}: unknown type {self.type!r} (use {', '.join(DEFAULT_FORM)})")
        self.role = spec.get('role', 'sprite')          # sprite | background | shadow
        self.form = spec.get('form', DEFAULT_FORM[self.type])
        self.group = str(spec.get('group', f'#{index}'))
        self.mask = set()
        self._dome = None
        g = spec
        t = self.type
        if t == 'circle':
            self.cx, self.cy = float(g['cx']), float(g['cy'])
            self.rx = self.ry = float(g['r'])
            self.rot = 0.0
        elif t == 'ellipse':
            self.cx, self.cy = float(g['cx']), float(g['cy'])
            self.rx, self.ry = float(g['rx']), float(g['ry'])
            self.rot = math.radians(float(g.get('rot', 0)))
        elif t == 'rect':
            self.x0, self.y0 = float(g['x']), float(g['y'])
            self.x1, self.y1 = self.x0 + float(g['w']), self.y0 + float(g['h'])
            self.r = float(g.get('r', 0))
        elif t == 'polygon':
            self.pts = [(float(p[0]), float(p[1])) for p in g['points']]
            if len(self.pts) < 3:
                raise ValueError(f'shape #{index}: polygon needs >= 3 points')
            self.holes = [[(float(p[0]), float(p[1])) for p in h] for h in g.get('holes', [])]
        elif t == 'capsule':
            self.ax, self.ay = float(g['x1']), float(g['y1'])
            self.bx, self.by = float(g['x2']), float(g['y2'])
            self.hw = float(g.get('w', 2)) / 2.0
        elif t == 'line':
            pts = g.get('points') or [[g['x1'], g['y1']], [g['x2'], g['y2']]]
            self.pts = [(int(math.floor(p[0])), int(math.floor(p[1]))) for p in pts]
        elif t == 'pixels':
            self.px, self.py = int(g['x']), int(g['y'])
            self.rows = g['rows']
            self.legend = g.get('legend', {})

    # ------------------------------------------------------------ geometry
    @property
    def thin(self):
        """1-dot-wide shapes are drawn as lines: they keep diagonal steps."""
        return self.type in ('line', 'pixels')

    def bbox(self):
        t = self.type
        if t in ('circle', 'ellipse'):
            r = max(self.rx, self.ry)
            return self.cx - r, self.cy - r, self.cx + r, self.cy + r
        if t == 'rect':
            return self.x0, self.y0, self.x1, self.y1
        if t == 'polygon':
            xs, ys = [p[0] for p in self.pts], [p[1] for p in self.pts]
            return min(xs), min(ys), max(xs), max(ys)
        if t == 'capsule':
            return (min(self.ax, self.bx) - self.hw, min(self.ay, self.by) - self.hw,
                    max(self.ax, self.bx) + self.hw, max(self.ay, self.by) + self.hw)
        if t == 'line':
            xs, ys = [p[0] for p in self.pts], [p[1] for p in self.pts]
            return min(xs), min(ys), max(xs) + 1, max(ys) + 1
        if t == 'pixels':
            return self.px, self.py, self.px + max(len(r) for r in self.rows), self.py + len(self.rows)

    def inside(self, x, y):
        t = self.type
        if t in ('circle', 'ellipse'):
            dx, dy = x - self.cx, y - self.cy
            if self.rot:
                c, s = math.cos(-self.rot), math.sin(-self.rot)
                dx, dy = dx * c - dy * s, dx * s + dy * c
            return (dx / self.rx) ** 2 + (dy / self.ry) ** 2 <= 1.0
        if t == 'rect':
            if not (self.x0 <= x <= self.x1 and self.y0 <= y <= self.y1):
                return False
            r = self.r
            if r <= 0:
                return True
            qx = max(self.x0 + r - x, 0, x - (self.x1 - r))
            qy = max(self.y0 + r - y, 0, y - (self.y1 - r))
            return qx * qx + qy * qy <= r * r
        if t == 'polygon':
            if not _in_poly(self.pts, x, y):
                return False
            return not any(_in_poly(h, x, y) for h in self.holes)
        if t == 'capsule':
            vx, vy = self.bx - self.ax, self.by - self.ay
            wx, wy = x - self.ax, y - self.ay
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, (wx * vx + wy * vy) / L2))
            dx, dy = wx - u * vx, wy - u * vy
            return dx * dx + dy * dy <= self.hw * self.hw
        return False

    def rasterize(self, W, H):
        """Set of (x, y) dots this shape covers (>= 50% coverage)."""
        out = set()
        t = self.type
        if t == 'line':
            for (x0, y0), (x1, y1) in zip(self.pts, self.pts[1:]):
                for p in bresenham(x0, y0, x1, y1):
                    out.add(p)
        elif t == 'pixels':
            for j, row in enumerate(self.rows):
                for i, ch in enumerate(row):
                    if ch not in '. ':
                        out.add((self.px + i, self.py + j))
        else:
            x0, y0, x1, y1 = self.bbox()
            need = (SS * SS) / 2.0
            for y in range(max(0, int(math.floor(y0)) - 1), min(H, int(math.ceil(y1)) + 1)):
                for x in range(max(0, int(math.floor(x0)) - 1), min(W, int(math.ceil(x1)) + 1)):
                    hit = 0
                    for j in range(SS):
                        sy = y + (j + 0.5) / SS
                        for i in range(SS):
                            if self.inside(x + (i + 0.5) / SS, sy):
                                hit += 1
                    if hit >= need:
                        out.add((x, y))
        self.mask = {p for p in out if 0 <= p[0] < W and 0 <= p[1] < H}
        return self.mask

    def detail_color(self, x, y):
        """For 'pixels' shapes: legend key at (x, y)."""
        ch = self.rows[y - self.py][x - self.px]
        return self.legend.get(ch, ch)

    # ------------------------------------------------------------ normals
    def normal(self, x, y):
        """Unit surface normal at dot (x, y). +z faces the viewer, +y is down."""
        f = self.form
        px, py = x + 0.5, y + 0.5
        if f == 'flat':
            tx, ty = self.spec.get('tilt', [0, 0])
            return _norm(float(tx), float(ty), 1.0)
        if f == 'sphere':
            if self.type in ('circle', 'ellipse'):
                cx, cy, rx, ry, rot = self.cx, self.cy, self.rx, self.ry, self.rot
            else:
                x0, y0, x1, y1 = self.bbox()
                cx, cy, rx, ry, rot = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0.0
            dx, dy = px - cx, py - cy
            if rot:
                c, s = math.cos(-rot), math.sin(-rot)
                dx, dy = dx * c - dy * s, dx * s + dy * c
            nx, ny = dx / max(rx, 0.5), dy / max(ry, 0.5)
            r2 = nx * nx + ny * ny
            if r2 > 0.995:
                k = math.sqrt(0.995 / r2)
                nx, ny, r2 = nx * k, ny * k, 0.995
            nz = math.sqrt(1 - r2)
            if rot:
                c, s = math.cos(rot), math.sin(rot)
                nx, ny = nx * c - ny * s, nx * s + ny * c
            return _norm(nx, ny, nz)
        if f == 'cylinder':
            if self.type == 'capsule':
                vx, vy = self.bx - self.ax, self.by - self.ay
                L = math.hypot(vx, vy) or 1.0
                pxn, pyn = -vy / L, vx / L
                s = ((px - self.ax) * pxn + (py - self.ay) * pyn) / max(self.hw, 0.5)
                s = max(-0.995, min(0.995, s))
                return _norm(pxn * s, pyn * s, math.sqrt(1 - s * s))
            x0, y0, x1, y1 = self.bbox()
            if self.spec.get('axis', 'v') == 'h':
                s = (py - (y0 + y1) / 2) / max((y1 - y0) / 2, 0.5)
                s = max(-0.995, min(0.995, s))
                return _norm(0.0, s, math.sqrt(1 - s * s))
            s = (px - (x0 + x1) / 2) / max((x1 - x0) / 2, 0.5)
            s = max(-0.995, min(0.995, s))
            return _norm(s, 0.0, math.sqrt(1 - s * s))
        if f == 'dome':
            if self._dome is None:
                self._compute_dome()
            return self._dome.get((x, y), (0.0, 0.0, 1.0))
        return (0.0, 0.0, 1.0)

    def _compute_dome(self):
        """Rounded 'pillow-free' volume: height from distance-to-edge, lit directionally."""
        mask = self.mask
        self._dome = {}
        if not mask:
            return
        dist = {}
        exact = self.type in ('polygon', 'rect', 'capsule', 'circle', 'ellipse')
        if exact:
            for p in mask:
                dist[p] = max(0.25, self.edge_distance(p[0] + 0.5, p[1] + 0.5))
        else:
            edge = [p for p in mask if any((p[0] + dx, p[1] + dy) not in mask
                                           for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            for p in mask:
                best = min((p[0] - e[0]) ** 2 + (p[1] - e[1]) ** 2 for e in edge)
                dist[p] = math.sqrt(best) + 0.5
        R = float(self.spec.get('bevel', 0)) or max(1.5, max(dist.values()) * 0.9)
        h = {p: R * math.sqrt(max(0.0, 1 - (1 - min(d, R) / R) ** 2)) for p, d in dist.items()}
        # one light box blur removes the stair-step banding of a dot-sized height field
        hb = {}
        for (x, y) in mask:
            acc = n = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    acc += h.get((x + dx, y + dy), 0.0)
                    n += 1
            hb[(x, y)] = acc / n
        h = hb
        for (x, y) in mask:
            hx = (h.get((x + 1, y), 0.0) - h.get((x - 1, y), 0.0)) / 2.0
            hy = (h.get((x, y + 1), 0.0) - h.get((x, y - 1), 0.0)) / 2.0
            self._dome[(x, y)] = _norm(-hx, -hy, 1.0)

    def edge_distance(self, x, y):
        """Distance from an inside point to the shape's outline (dots)."""
        def seg(px, py, ax, ay, bx, by):
            vx, vy = bx - ax, by - ay
            L2 = vx * vx + vy * vy
            u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / L2))
            return math.hypot(px - ax - u * vx, py - ay - u * vy)
        t = self.type
        if t == 'polygon':
            return min(seg(x, y, *r[i - 1], *r[i]) for r in [self.pts] + self.holes for i in range(len(r)))
        if t == 'rect':
            return min(x - self.x0, self.x1 - x, y - self.y0, self.y1 - y)
        if t == 'capsule':
            return self.hw - seg(x, y, self.ax, self.ay, self.bx, self.by)
        if t in ('circle', 'ellipse'):
            dx, dy = x - self.cx, y - self.cy
            if self.rot:
                c, s = math.cos(-self.rot), math.sin(-self.rot)
                dx, dy = dx * c - dy * s, dx * s + dy * c
            k = math.sqrt((dx / self.rx) ** 2 + (dy / self.ry) ** 2)
            return (1 - k) * min(self.rx, self.ry)
        return 1.0

    def axis_vec(self):
        """Unit axis of a cylinder form (3D, z = 0)."""
        if self.type == 'capsule':
            vx, vy = self.bx - self.ax, self.by - self.ay
            L = math.hypot(vx, vy) or 1.0
            return (vx / L, vy / L, 0.0)
        return (1.0, 0.0, 0.0) if self.spec.get('axis', 'v') == 'h' else (0.0, 1.0, 0.0)

    def gradient_value(self, x, y):
        """form 'gradient': value runs linearly across the shape's bbox."""
        g = self.spec.get('gradient', {})
        a, b = float(g.get('from', 0.9)), float(g.get('to', 0.3))
        x0, y0, x1, y1 = self.bbox()
        if g.get('axis', 'y') == 'x':
            t = (x + 0.5 - x0) / max(x1 - x0, 1)
        else:
            t = (y + 0.5 - y0) / max(y1 - y0, 1)
        t = max(0.0, min(1.0, t))
        return a + (b - a) * t
