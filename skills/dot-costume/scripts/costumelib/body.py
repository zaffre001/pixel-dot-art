"""The body a costume is drawn on: its dots, its joints, and which dot belongs
to which limb.

A skeleton (bodies/<name>.json) holds joints read from a body and is part of the
skill. The picture of a game's body is not: `extract` recovers it from an entry
sheet of the contest, where the same body stands in every part panel, by taking
the color most panels agree on."""
import json
import math
import os
import re
from collections import Counter, deque

from . import SKILL
from dotlib import imageio as IO
from dotlib.color import rgb_to_oklab

SKELETONS = os.path.join(SKILL, 'bodies')
HOME_BODIES = os.path.join(os.path.expanduser('~'), '.dot-costume', 'bodies')
PANEL_W, PANEL_H, SHEET = 118, 187, (1280, 975)
PARTS = ('cap', 'face', 'hair', 'neck', 'coat', 'belt', 'pants', 'shoes')
SIDES = ('l', 'r')          # left and right on the screen

# region: (joints along its axis, half thickness of a body of bulk 1)
CHAINS = {'arm': ('shoulder', 'elbow', 'wrist'), 'leg': ('hip', 'knee', 'ankle'),
          'hand': ('wrist', 'hand'), 'foot': ('ankle', 'toe')}
THICK = {'arm': 3.8, 'leg': 5.4, 'hand': 3.6, 'foot': 3.6}


def seg_dist(p, a, b):
    vx, vy = b[0] - a[0], b[1] - a[1]
    L2 = vx * vx + vy * vy
    u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / L2))
    return math.hypot(p[0] - a[0] - u * vx, p[1] - a[1] - u * vy)


def along(p, path):
    """Place of p along a path, 0-1, with every joint at an even step."""
    best = None
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        d = seg_dist(p, a, b)
        if best is None or d < best[0]:
            vx, vy = b[0] - a[0], b[1] - a[1]
            u = ((p[0] - a[0]) * vx + (p[1] - a[1]) * vy) / ((vx * vx + vy * vy) or 1.0)
            best = d, (i + (u if i == 0 or u > 0 else 0.0)) / (len(path) - 1)
    return best[1]


class Body:
    def __init__(self, name, dots, skeleton, heads=None):
        """heads: {degrees the head turns: {dot: color}}, drawings that take the place of the standing head."""
        self.name, self.dots = name, dots       # {(x, y): (r, g, b)}
        self.title = skeleton.get('title', name)
        self.joints = {k: tuple(v) for k, v in skeleton['joints'].items()}
        self.front, self.behind = set(skeleton.get('front', [])), set(skeleton.get('behind', []))
        self.groin = [tuple(p) for p in skeleton.get('groin', [])]
        self.far = self.groin and ('r' if self.groin[0][0] > self.groin[1][0] else 'l')         # the thigh behind the other
        self.inner = {k: [tuple(p) for p in v] for k, v in skeleton.get('inner', {}).items()}
        ys = [y for _, y in dots]
        self.bulk = len(dots) / ((max(ys) - min(ys) + 1) * 22.0)
        self.light = {c: rgb_to_oklab(c)[0] for c in set(dots.values())}
        self.region = {p: self._region(p) for p in dots}
        self.region.update({tuple(p): r for r, ps in skeleton.get('also', {}).items() for p in ps if tuple(p) in dots})     # dots that only look nearer to another limb
        self.darker = self._shadows()
        self.heads = {0: {p: c for p, c in dots.items() if self.region[p] in ('head', 'neck')}, **(heads or {})}
        odd = sorted({c for h in self.heads.values() for c in h.values()} - set(self.light))
        if odd:
            raise ValueError(f"a turned head of '{name}' has colors the body does not have: {odd[:4]}")

    def _shadows(self):
        """{color: the body's own color one tone darker}: near in hue, and one the drawing really uses. By lightness alone
        the white of an eye or the grey of an iron arm would end up as the shadow of skin."""
        lab, n, out = {c: rgb_to_oklab(c) for c in self.light}, Counter(self.dots.values()), {}
        used = [c for c in n if n[c] >= max(5, len(self.dots) * 0.004)]
        head = Counter(c for p, c in self.dots.items() if self.region[p] in ('head', 'neck'))
        face = [c for c in head if head[c] >= 5]            # a face takes its shadows from the face, not from a grey suit
        for c, (l, a, b) in lab.items():
            far = {d: l - lab[d][0] + 2 * math.hypot(a - lab[d][1], b - lab[d][2]) for d in (face if c in face else used) if l - lab[d][0] >= 0.03}
            out[c] = min(far, key=far.get) if far else c
        return out

    def face_at(self, turn=0):
        """(degrees, {dot: color}) of the drawing of the head nearest to a turn in degrees, + away from the viewer."""
        a = min(self.heads, key=lambda a: (abs(a - turn), a))
        return a, self.heads[a]

    # ------------------------------------------------------------ regions
    def path(self, region):
        """Joints along a region, from the trunk outwards."""
        J = self.joints
        if region == 'torso':
            return [J['neck'], J['waist'], J['crotch']]
        if region == 'head':
            top = min(y for (x, y) in self.dots if abs(x - J['head'][0]) < 6)
            return [(J['head'][0], top), (J['chin'][0], J['chin'][1] + 1)]
        if region == 'neck':
            return [J['chin'], J['neck']]
        kind, _, side = region.partition('_')
        if kind not in CHAINS or side not in SIDES:
            raise ValueError(f"unknown body region '{region}': use head, neck, torso, "
                             + ', '.join(f'{k}_l, {k}_r' for k in CHAINS))
        return [J[f'{j}_{side}'] for j in CHAINS[kind]]

    def edge(self, arm, y):
        """Column of the innermost dot of an arm in a row, None where nothing is noted. Off the picture where the trunk hides the
        whole arm. inner: {arm: [[column, from this row on], ..., [0, first row without a rule]]}."""
        steps = self.inner.get(arm, [])
        for (x, a), (_, end) in zip(steps, steps[1:]):
            if a <= y < end:
                return x
        return None

    def _region(self, p):
        J, q = self.joints, (p[0] + 0.5, p[1] + 0.5)
        near = {}
        near['head'] = math.hypot(q[0] - J['head'][0], (q[1] - J['head'][1]) * 0.85) / 7.0
        near['neck'] = seg_dist(q, J['chin'], J['neck']) / (4.0 * self.bulk)
        wide = abs(J['shoulder_r'][0] - J['shoulder_l'][0]) / 2.0 - 2.0 * self.bulk
        path = self.path('torso')
        near['torso'] = min(seg_dist(q, a, b) for a, b in zip(path, path[1:])) / max(4.0, wide)
        for kind, thick in THICK.items():
            for side in SIDES:
                r = f'{kind}_{side}'
                path = self.path(r)
                near[r] = min(seg_dist(q, a, b) for a, b in zip(path, path[1:])) / (thick * self.bulk)
        for side in SIDES:                      # an arm ends at its inner line, however near the bone runs
            line = self.edge('arm_' + side, p[1])
            if line is None:
                continue
            if (p[0] - line) * (1 if side == 'r' else -1) >= 0:
                near = {r: near[r] for r in ('arm_' + side, 'hand_' + side)}
                break
            near['arm_' + side] = near['hand_' + side] = 99.0
        best = min(near, key=near.get)
        if self.groin and best in ('torso', 'leg_l', 'leg_r'):
            best = self._below(p, near)
        if best[:3] == 'leg' and along(q, self.path(best)) > 1.02:     # the heel
            best = 'foot' + best[3:]
        return best

    def _below(self, p, near):
        """Trunk or which thigh. A body turned half away hides part of one thigh behind the other, so daylight between the
        legs begins well below the crotch. groin: [top of the crease of the thigh behind, crotch, where daylight begins],
        read along the inner line of the thigh in front. The thigh in front keeps every dot up to that line."""
        (x, y), (top, fork, day) = p, self.groin
        far = self.far
        front, side = ('l', 1) if far == 'r' else ('r', -1)
        if y >= day[1]:
            return min(('leg_l', 'leg_r'), key=near.get)
        if y >= fork[1]:                        # both thighs, one over the other
            line = fork[0] + (day[0] - fork[0]) * (y - fork[1]) / (day[1] - fork[1])
            return 'leg_' + (far if (x - line) * side > 0.5 else front)
        if y < top[1] - 3:                      # the crease ends near the hip bone
            return 'torso'
        if (x - fork[0]) * side > 0:            # over the crotch: the crease of the thigh behind, and on the other side that of the thigh in front
            return 'leg_' + far if (fork[1] - y) * (top[0] - fork[0]) * side < (fork[1] - top[1]) * (x - fork[0]) * side else 'torso'
        hip = self.joints['hip_' + front]
        out, up = abs(hip[0] - fork[0]) + 5.4 * self.bulk, fork[1] - hip[1]
        return 'leg_' + front if (fork[1] - y) * out < up * abs(x - fork[0]) else 'torso'

    def of(self, region, start=None, end=None):
        """Dots of a region, or of the stretch of it between two places (0-1)."""
        path = self.path(region)
        out = {p for p, r in self.region.items() if r == region}
        if start is None and end is None:
            return out
        lo, hi = -9.0 if not start else start, 9.0 if end is None or end >= 1 else end
        return {p for p in out if lo <= along((p[0] + 0.5, p[1] + 0.5), path) <= hi}

    def tone_levels(self):
        """{body color: tone -2..+2}, for cloth so tight that the body's own light shows."""
        colors = sorted(self.light, key=self.light.get)
        n = Counter(self.dots.values())
        total, seen, out = sum(n.values()), 0, {}
        for c in colors:
            seen += n[c]
            share = (seen - n[c] / 2) / total
            out[c] = -2 if share < 0.17 else -1 if share < 0.36 else 0 if share < 0.72 else 1 if share < 0.95 else 2
        return out


# ---------------------------------------------------------------- files
def skeleton(name):
    p = next((q for q in (os.path.join(d, f'{name}.json') for d in (SKELETONS, HOME_BODIES)) if os.path.exists(q)), None)
    if not p:
        raise ValueError(f"no skeleton '{name}'; there are: {', '.join(names())}")
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def names():
    return sorted({f[:-5] for d in (SKELETONS, HOME_BODIES) if os.path.isdir(d) for f in os.listdir(d) if f.endswith('.json')})


def picture_of(name, folder=None):
    """Path of a body's picture: the given folder, the skill's own bodies, then the user's."""
    for d in [folder, SKELETONS, os.environ.get('DOT_COSTUME_BODIES'), HOME_BODIES]:
        p = os.path.join(d, f'{name}.png') if d else None
        if p and os.path.exists(p):
            return p
    return None


def load(name, folder=None):
    sk = skeleton(name)
    p = picture_of(name, folder)
    if p is None:
        raise ValueError(f"the picture of the body '{name}' is not here. Make it from an entry sheet of the contest "
                         f"({sk.get('sheet_post', 'see references/bodies.md')}): costume.py body {name} --from sheet.png")
    return Body(name, read_picture(p), sk, {a: read_picture(q) for a, q in heads_of(p).items()})


def read_picture(path):
    W, H, px = IO.read_image(path)
    return {(i % W, i // W): tuple(c[:3]) for i, c in enumerate(px) if c[3] >= 128}


def heads_of(picture):
    """{degrees: file} of the turned heads beside a body's picture: NAME_look33.png is the head turned 33 degrees."""
    folder, name = os.path.split(picture[:-4])
    found = ((re.fullmatch(re.escape(name) + r'_look(-?\d+)\.png', f), f) for f in sorted(os.listdir(folder or '.')))
    return {int(m[1]): os.path.join(folder, f) for m, f in found if m}


# ---------------------------------------------------------------- entry sheet -> body
def extract(W, H, px):
    """({dot: color}, share of panels that agree) from a 1280x975 entry sheet."""
    if (W, H) != SHEET:
        raise ValueError(f"an entry sheet is {SHEET[0]}x{SHEET[1]} pixels, not {W}x{H}; use the original file, not a screenshot")
    at = lambda x, y: px[y * W + x][:3]
    probe = [(x, y) for y in range(24, 170, 3) for x in range(12, 106, 3)]

    def panels(x0):
        return [[x0 + 125 * (k % 4), 119 if k < 4 else 346] for k in range(8)]

    def agreement(P):
        return sum(Counter(at(a + x, b + y) for a, b in P).most_common(1)[0][1] for x, y in probe)

    P = max((panels(x0) for x0 in (618, 543)), key=agreement)
    for _ in range(2):          # some entries have panels one or two dots off
        for k in range(8):
            rest = [q for i, q in enumerate(P) if i != k]
            vote = {}
            for x, y in probe:
                vote[x, y] = Counter(at(a + x, b + y) for a, b in rest).most_common(1)[0][0]
            a, b = P[k]
            P[k] = max(([a + dx, b + dy] for dx in (0, -1, 1, -2, 2) for dy in (0, -1, 1, -2, 2)),
                       key=lambda q: sum(at(q[0] + x, q[1] + y) == c for (x, y), c in vote.items()))
    ground = Counter(at(a + x, b + y) for a, b in P for x in range(5, 113, 6) for y in (4, 6, 180, 182)).most_common(1)[0][0]
    dots, sure = {}, 0
    for y in range(3, PANEL_H - 3):
        for x in range(3, PANEL_W - 3):
            c, n = Counter(at(a + x, b + y) for a, b in P).most_common(1)[0]
            if c != ground:
                dots[x, y] = c
                sure += n >= 5
    dots = _biggest(dots)
    return dots, sure / max(1, len(dots))


def _biggest(dots):
    left, best = set(dots), []
    while left:
        s = left.pop()
        q, comp = deque([s]), [s]
        while q:
            x, y = q.popleft()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    n = (x + dx, y + dy)
                    if n in left:
                        left.remove(n)
                        q.append(n)
                        comp.append(n)
        if len(comp) > len(best):
            best = comp
    return {p: dots[p] for p in best}


def save_picture(dots, path):
    W, H = PANEL_W, PANEL_H
    rgba = [(0, 0, 0, 0)] * (W * H)
    for (x, y), c in dots.items():
        rgba[y * W + x] = tuple(c) + (255,)
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    IO.write_png(path, W, H, rgba)
