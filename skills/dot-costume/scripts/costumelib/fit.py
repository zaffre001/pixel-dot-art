"""A first 3D figure for a drawn body: the drawing says how thick every part is, the angles say how deep it stands."""
import math

from . import body as B

NAMES = (('sh', 'shoulder'), ('el', 'elbow'), ('wr', 'wrist'), ('ha', 'hand'), ('hi', 'hip'), ('kn', 'knee'), ('an', 'ankle'))
LIMBS = {'arm': ('shoulder', 'elbow', 'wrist'), 'leg': ('hip', 'knee', 'ankle')}


def across(dots, p, u):
    """(middle, half width) of the run of dots across a bone at p, u: the direction of the bone; None where the limb is hidden."""
    n = (-u[1], u[0])
    on = lambda k: (math.floor(p[0] + n[0] * k), math.floor(p[1] + n[1] * k)) in dots
    start = next((k for k in (0, 1, -1, 2, -2, 3, -3) if on(k)), None)
    if start is None:
        return None
    lo = hi = start
    while on(lo - 0.25):
        lo -= 0.25
    while on(hi + 0.25):
        hi += 0.25
    return (lo + hi) / 2, (hi - lo) / 2


def limb(b, kind, s):
    """[[place 0-1, radius], ...] of a drawn limb."""
    P = [tuple(v + 0.5 for v in b.joints[f'{j}_{s}']) for j in LIMBS[kind]]
    dots, out = b.of(f'{kind}_{s}'), {}
    if kind == 'arm':                       # the ends run on into the hand and the foot
        dots = dots | b.of('hand_' + s)
    for i in (0, 1):
        a, c = P[i], P[i + 1]
        L = math.dist(a, c) or 1
        u = ((c[0] - a[0]) / L, (c[1] - a[1]) / L)
        for t in ((0.35, 0.6, 0.85) if i == 0 else (0.15, 0.4, 0.65, 0.9)):
            q = across(dots, (a[0] + u[0] * L * t, a[1] + u[1] * L * t), u)
            if q:
                out[(i + t) / 2] = q[1]
    return out


def centred(b, kind, s):
    """Joints of a limb moved into the middle of the drawing: {joint: (x, y)}."""
    P = [tuple(v + 0.5 for v in b.joints[f'{j}_{s}']) for j in LIMBS[kind]]
    dots, out = b.of(f'{kind}_{s}'), {}
    for i, j in enumerate(LIMBS[kind]):
        a, c = P[max(0, i - 1)], P[min(2, i + 1)]
        L = math.dist(a, c) or 1
        u = ((c[0] - a[0]) / L, (c[1] - a[1]) / L)
        k = 0.18 if i == 0 else 0 if i == 1 else -0.12       # not at the very end, where trunk and foot begin
        q = across(dots, (P[i][0] + u[0] * L * k, P[i][1] + u[1] * L * k), u)
        m = max(-2.5, min(2.5, q[0])) if q and i and not (kind == 'arm' and cut(b, s, b.joints[f'{j}_{s}'][1])) else 0
        out[j] = (P[i][0] - u[1] * m, P[i][1] + u[0] * m)
    return out


def cut(b, s, y):
    """Does the trunk hide a part of this arm in a row? Then only its outer edge is true."""
    side, other = (1, 'l') if s == 'r' else (-1, 'r')
    line, wide = b.edge('arm_' + s, y), lambda q: len({x for x, w in b.of('arm_' + q) if w == y})
    return line is not None and (abs(line) > 90 or ((line - side, y) in b.dots and (line, y) in b.dots and wide(s) < wide(other)))


def thighs(b):
    """{side: (x of the hip joint, radius of the thigh at its top)}. The thigh in front shows its whole width. The one behind
    does so only from the row where daylight begins; above it only its outer edge is true, and it is as thick as the other."""
    if not b.groin:
        return {}
    (_, fork, day), out = b.groin, {}
    far, (front, side) = b.far, ('l', 1) if b.far == 'r' else ('r', -1)
    for s in (front, far):
        hip, knee = b.joints['hip_' + s], b.joints['knee_' + s]
        run = [(y, [x for x, q in b.of('leg_' + s) if q == y]) for y in range(round(fork[1]) + 1, round(fork[1]) + 6)]
        run = [(y, min(xs), max(xs) + 1) for y, xs in run if xs]
        true = [(c - a) / 2 for y, a, c in run if s == front or y >= day[1]]
        half = sum(true) / len(true) if true else out[front][1]
        mid = sum((a + c) / 2 if s == front or y >= day[1] else c - half if side > 0 else a + half for y, a, c in run) / len(run)
        row = sum(y + 0.5 for y, _, _ in run) / len(run)
        slope = (knee[0] + 0.5 - mid) / (knee[1] + 0.5 - row)       # columns a row, down the bone
        out[s] = mid + slope * (hip[1] + 0.5 - row), half * math.cos(math.atan(slope))
    return out


def hips(b, trunk, origin, ground=0, pitch=18):
    """The trunk with its low end where the drawing has it: as wide as the hips down to the hip joints, then round to the
    crotch. Below it there are only thighs."""
    if not b.groin:
        return trunk
    cp, sp, r1 = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)), lambda v: round(v, 1)
    (_, top), (_, fork), _ = b.groin

    def at(y):
        lo = max((r for r in trunk if r[0] <= y), key=lambda r: r[0], default=trunk[0])
        hi = min((r for r in trunk if r[0] >= y), key=lambda r: r[0], default=trunk[-1])
        t = (y - lo[0]) / (hi[0] - lo[0]) if hi[0] > lo[0] else 0
        return [p + (q - p) * t for p, q in zip(lo, hi)]

    level = lambda row, front: (origin[1] - row - 0.5 + front * sp) / cp - ground        # the front of the trunk hangs lower on the screen
    wide = max((r for r in trunk if r[0] <= level(top, trunk[2][2])), key=lambda r: r[1], default=trunk[1])       # the hips
    joint = (origin[1] - (b.joints['hip_l'][1] + b.joints['hip_r'][1]) / 2 - 0.5) / cp - ground
    low = level(fork, wide[2] * 0.4)
    joint = max(joint, low + 2)
    out = [[r1(low)] + [r1(v * 0.4) for v in wide[1:4]], [r1((low + joint) / 2)] + [r1(v * 0.85) for v in wide[1:4]], [r1(joint)] + [r1(v) for v in wide[1:4]]]
    return [r + [r1(v) for v in wide[4:]] for r in out] + [r for r in trunk if r[0] > joint + 1.5]


def figure(b, yaw=40, pitch=18, flat=0.72):
    """The numbers of a figure. flat: how deep the trunk is for its width."""
    J = {k: (v[0] + 0.5, v[1] + 0.5) for k, v in b.joints.items()}
    ca, sa, cp, sp = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    for kind in LIMBS:
        for s in 'lr':
            if f'{kind}_{s}' not in b.behind:
                J.update({f'{j}_{s}': p for j, p in centred(b, kind, s).items()})
    thigh = thighs(b)
    for s, (x, _) in thigh.items():
        J['hip_' + s] = x, J['hip_' + s][1]
    sole, out = {}, {}
    size = max(max(x for x, _ in b.of('foot_' + s)) - min(x for x, _ in b.of('foot_' + s)) + 1 for s in 'lr') / 13
    for s in 'lr':                          # the sole under the ankle tells how near the foot stands
        ys = [y for x, y in b.of('foot_' + s) if abs(x + 0.5 - J['ankle_' + s][0]) <= 2.5]
        sole[s] = max(ys) + 1
    ox, oy = (J['hip_l'][0] + J['hip_r'][0]) / 2, (sole['l'] + sole['r']) / 2
    near = {}
    for s in 'lr':
        a = b.joints['toe_' + s][0] + 0.5 - J['ankle_' + s][0]          # what the foot does not show sideways, it points at the viewer
        a = max(-8 * size, min(8 * size, a))
        z = math.sqrt((8 * size) ** 2 - a * a)
        out[s] = a / (8 * size), z / (8 * size)
        near['an' + s] = (sole[s] - 1 - z * sp * 0.8 - oy) / (cp * sp)
        axis = {'shoulder': J['neck'][0] * 0.35 + (J['shoulder_l'][0] + J['shoulder_r'][0]) / 2 * 0.65, 'hip': ox}
        for k, j in (('sh', 'shoulder'), ('hi', 'hip')):
            near[k + s] = (axis[j] - J[f'{j}_{s}'][0]) * math.tan(math.radians(yaw))
        if any(cut(b, s, y) for y in range(b.joints['shoulder_' + s][1], b.joints['wrist_' + s][1])):     # an arm the trunk hides stands behind it
            near['sh' + s] = min(near['sh' + s], -5.0 * b.bulk)
        near['kn' + s] = near['hi' + s] * 0.55 + near['an' + s] * 0.45 + 1.5
        near['el' + s], near['wr' + s] = near['sh' + s] * 1.1, near['sh' + s] * 1.1 + 2
        near['ha' + s] = near['wr' + s] + 0.5
    r1 = lambda v: round(v, 1)
    joints = {'head': [r1(J['head'][0]), r1(J['head'][1]), 0], 'neck': [r1(J['neck'][0]), r1(J['neck'][1]), 0]}
    for s in 'lr':
        for k, j in NAMES:
            joints[k + s.upper()] = [r1(v) for v in J[f'{j}_{s}']] + [r1(near[k + s])]
    # ---- the trunk: one ellipse a row, as wide as the drawing under the turned view
    flatten, rows = math.sqrt(ca * ca + flat * flat * sa * sa), {}
    for x, y in b.dots:
        if b.region[x, y] in ('torso', 'neck') or b.region[x, y][:3] == 'leg' and y < J['crotch'][1]:
            rows.setdefault(y, []).append(x)
    top, end, trunk = J['neck'][1], J['crotch'][1], []
    for i in range(9):
        y = end + 2 + (top - end - 2) * i / 8
        xs = [x for q in rows if abs(q + 0.5 - y) <= 1 for x in (min(rows[q]), max(rows[q]) + 1)]
        if not xs:
            continue
        near_rows = [(min(rows[q]), max(rows[q]) + 1) for q in rows if abs(q + 0.5 - y) <= 1]
        lo, hi = sum(a for a, _ in near_rows) / len(near_rows), sum(c for _, c in near_rows) / len(near_rows)
        w, a = (hi - lo) / 2 / flatten, (lo + hi) / 2 - ox
        trunk.append([r1((oy - y) / cp), r1(w), r1(w * flat), r1(w * flat), 0, r1(a * ca), r1(a * sa)])
    trunk = hips(b, trunk, (ox, oy), 0, pitch)
    build = {}
    for kind in LIMBS:                      # a limb behind the trunk shows less than it has: take the wider of the two
        l, r = limb(b, kind, 'l'), limb(b, kind, 'r')
        if kind == 'arm':                   # across a bent elbow the drawing shows two bones at once: no part of an arm is that thick
            sure = sorted([*l.values(), *r.values()])
            l, r = ({t: min(v, 1.4 * sure[len(sure) // 2]) for t, v in q.items()} for q in (l, r))
        both = sorted(set(l) | set(r))
        for s, own, other in (('L', l, r), ('R', r, l)):
            keys = [[round(t, 3), r1(max(own.get(t, 0), other.get(t, 0) * 0.9))] for t in both]
            top = keys[0][1]
            if kind == 'leg' and thigh:     # a thigh shows its thickness where it is in front or beside daylight, else the other tells it
                hip, knee = b.joints['hip_' + s.lower()][1], b.joints['knee_' + s.lower()][1]
                shown = lambda t: s.lower() != b.far or hip + (knee - hip) * 2 * t >= b.groin[2][1]
                keys = [[k, r1((own if shown(k) else other).get(q, v)) if k < 0.5 else v] for q, (k, v) in zip(both, keys)]
                top = r1(thigh[s.lower()][1])
            build[kind + s] = [[0, top]] + keys + [[1, keys[-1][1]]]
    head = [p for p, r in b.region.items() if r == 'head']
    hw, hh = max(x for x, _ in head) - min(x for x, _ in head) + 1, b.joints['chin'][1] - min(y for _, y in head) + 1
    build['head'] = [r1(min(1.1, hw / 13)), r1(min(1.1, hh / 15)), r1(min(1.1, hw / 13))]
    build['hand'] = r1(math.sqrt(max(len(b.of('hand_' + s)) for s in 'lr')) / 5.7)
    build['foot'] = r1(size)
    build['neck'] = r1(max(2, build['armL'][2][1] * 0.8))
    toe = {}
    for s in 'lr':
        a, z = out[s]
        toe[s.upper()] = [round(a * ca - z * sa, 2), 0, round(a * sa + z * ca, 2)]
    waist = (oy - (J['hip_l'][1] + J['hip_r'][1]) / 2) / cp
    return {'yaw': yaw, 'pitch': pitch, 'origin': [round(ox), round(oy)], 'ground': 0, 'head': {'turn': 0}, 'toe': toe, 'fist': 'LR',
            'skirt': [round(waist + 10), round(waist - 18)], 'build': build, 'joints': joints, 'trunk': trunk}
