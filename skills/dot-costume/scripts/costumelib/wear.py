"""Clothes that follow the body: {"wear": "arm_l", "from": 0, "to": 1, "loose": [1, 3]}
becomes a polygon along the limb, as wide as the limb plus the slack."""
import math

ENDS = ('arm', 'leg')       # limbs that start with a round cap at the joint


def lerp_list(v, t):
    """Slack at place t (0-1) of a number or of a list spread evenly along the limb."""
    if not isinstance(v, (list, tuple)):
        return float(v)
    if len(v) == 1:
        return float(v[0])
    u = max(0.0, min(1.0, t)) * (len(v) - 1)
    i = min(int(u), len(v) - 2)
    return v[i] + (v[i + 1] - v[i]) * (u - i)


def _samples(path, lo, hi):
    """[(x, y, place)] every half dot from place lo to place hi of a path."""
    n, out = len(path) - 1, []
    for i in range(n):
        (ax, ay), (bx, by) = path[i], path[i + 1]
        steps = max(2, int(math.hypot(bx - ax, by - ay) * 2))
        for k in range(steps + (i == n - 1)):
            u = k / steps
            t = (i + u) / n
            if lo - 1e-9 <= t <= hi + 1e-9:
                out.append((ax + (bx - ax) * u, ay + (by - ay) * u, t))
    return out


def _smooth(v, r):
    return [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]


def tube(body, region, lo, hi, loose):
    """Polygon around a limb or the trunk between two places."""
    dots = body.of(region)
    pts = _samples(body.path(region), lo, hi)
    if len(pts) < 3:
        raise ValueError(f"'{region}' from {lo} to {hi} is too short to dress")
    r = 7                   # a bent limb turns over a few dots, not in one
    tx = _smooth([pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0] for i in range(len(pts))], r)
    ty = _smooth([pts[min(i + 1, len(pts) - 1)][1] - pts[max(i - 1, 0)][1] for i in range(len(pts))], r)
    wide = {1: [], -1: []}
    for (x, y, _), a, b in zip(pts, tx, ty):
        d = math.hypot(a, b) or 1.0
        for side in (1, -1):
            nx, ny = -b / d * side, a / d * side
            w, k = 1.0, 0.5
            while k < 30:   # the last dot of the limb on this side; small gaps do not end it
                if (int(math.floor(x + nx * k)), int(math.floor(y + ny * k))) in dots:
                    w = k
                elif k - w > 2:
                    break
                k += 0.5
            wide[side].append(w)
    left, right = [], []
    for side, out in ((1, left), (-1, right)):
        ws = _smooth(wide[side], 5)
        for (x, y, t), a, b, w in zip(pts, tx, ty, ws):
            d = math.hypot(a, b) or 1.0
            # the outline is drawn outside the cloth: tight cloth (0) puts it on the body's own outline
            w = max(1.0, w - 0.5 + lerp_list(loose, (t - lo) / max(1e-9, hi - lo)))
            out.append((x - b / d * side * w, y + a / d * side * w))
    cap = []
    if lo <= 0 and region.split('_')[0] in ENDS:
        (x, y, _), a, b = pts[0], tx[0], ty[0]
        d = math.hypot(a, b) or 1.0
        w = (math.hypot(left[0][0] - right[0][0], left[0][1] - right[0][1])) / 2
        mx, my = (left[0][0] + right[0][0]) / 2, (left[0][1] + right[0][1]) / 2
        base = math.atan2(right[0][1] - my, right[0][0] - mx)
        turn = 1 if math.cos(base + math.pi / 2) * -a + math.sin(base + math.pi / 2) * -b > 0 else -1
        cap = [(mx + w * math.cos(base + turn * math.pi * k / 8), my + w * math.sin(base + turn * math.pi * k / 8)) for k in range(1, 8)]
    pts = left[::3] + [left[-1], right[-1]] + right[::-3] + cap
    return [[round(x, 2), round(y, 2)] for x, y in pts]


def grown(dots, n):
    """A set of dots made n dots bigger (or smaller) with rounded corners."""
    out = set(dots)
    for i in range(abs(int(n))):
        near = ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (-1, 1), (1, -1), (-1, -1)) if i % 2 else ())
        if n > 0:
            out |= {(x + a, y + b) for x, y in out for a, b in near}
        else:
            out = {(x, y) for x, y in out if all((x + a, y + b) in out for a, b in near)}
    return out


def outline_of(dots):
    """Corner points of the biggest closed edge around a set of dots: a polygon that covers exactly them."""
    edges = {}
    for x, y in dots:
        for dx, dy, a, b in ((0, -1, (x, y), (x + 1, y)), (1, 0, (x + 1, y), (x + 1, y + 1)),
                             (0, 1, (x + 1, y + 1), (x, y + 1)), (-1, 0, (x, y + 1), (x, y))):
            if (x + dx, y + dy) not in dots:
                edges.setdefault(a, []).append(b)
    best = []
    while edges:
        start = next(iter(edges))
        loop, p, came = [start], start, None
        while True:
            nxt = edges[p]
            q = nxt[0]
            if len(nxt) > 1 and came:       # two dots touch at a corner: stay on the same one
                q = max(nxt, key=lambda n: came[0] * (n[1] - p[1]) - came[1] * (n[0] - p[0]))
            nxt.remove(q)
            if not nxt:
                del edges[p]
            came, p = (q[0] - p[0], q[1] - p[1]), q
            if p == start:
                break
            loop.append(p)
        if len(loop) > len(best):
            best = loop
    n = len(best)
    return [list(p) for i, p in enumerate(best)
            if (best[i - 1][0] - p[0]) * (best[(i + 1) % n][1] - p[1]) != (best[i - 1][1] - p[1]) * (best[(i + 1) % n][0] - p[0])]


def shapes_of(spec, body):
    """([polygon shapes], dots of the body that lie under them) for a 'wear' shape."""
    regions = spec['wear'] if isinstance(spec['wear'], list) else [spec['wear']]
    lo, hi = float(spec.get('from', 0)), float(spec.get('to', 1))
    if not 0 <= lo < hi <= 1:
        raise ValueError(f"'wear': 'from' and 'to' are places along the {regions[0]} from 0 (at the trunk) to 1, not {lo} and {hi}")
    loose = spec.get('loose', 0)
    out, hidden = [], set()
    for region in regions:
        kind = region.split('_')[0]
        s = {k: v for k, v in spec.items() if k not in ('wear', 'from', 'to', 'loose')}
        s['type'], s['group'] = 'polygon', spec.get('group', region)
        under = body.of(region, lo, hi)
        if kind in ('arm', 'leg', 'torso'):
            s['points'] = tube(body, region, lo, hi, loose)
        else:
            if not under:
                raise ValueError(f"this body shows no {region}")
            s['points'] = outline_of(grown(under, int(round(lerp_list(loose, 0.5))) - 1))
        if s.get('folds') and 'hang' not in s and kind in ('arm', 'leg'):
            s['hang'] = list(body.path(region)[0])
        out.append((region, s))
        hidden |= under
    return out, hidden
