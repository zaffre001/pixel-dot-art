"""Puts the clothes of the 3D model on the game's own body.

Face, ears, hands, legs and feet stay the dots the game drew. Tights and shoes only change their color, and a pose
only moves them: hands and head by whole dots, a leg row by row, a tilted foot column by column."""
import math
from collections import Counter

from . import body as B
from .scene import rgb


def _shift(marks, j):
    a, b = marks['joints'][j], marks['rest'][j]
    return round(a[0] - b[0]), round(a[1] - b[1])


class Dresser:
    def __init__(self, body, costume, looks):
        self.b, self.costume, self.looks, self.level = body, costume, looks, body.tone_levels()
        self.lines = {rgb(r[0]) for R in looks.values() for r in R.values()}     # outline colors: a line may run diagonally

    # ------------------------------------------------------------ legs
    def dyed(self, look):
        """Tights and shoes painted on the drawn legs and feet: {side: ({dot: color} leg, {dot: color} foot)}."""
        b, R, LV, dye = self.b, self.looks[look], self.level, self.costume.get('dye') or {}
        tone = lambda m, l: rgb(R[m][max(0, min(4, 2 + l))])
        out = {}
        for s in 'lr':
            leg, foot, d, f = {}, {}, dye.get('leg'), dye.get('foot')
            path = b.path('leg_' + s)
            length = sum(math.dist(a, c) for a, c in zip(path, path[1:]))
            for p in b.of('leg_' + s):
                c, t = b.dots[p], B.along(p, path)       # from: 0.8 dyes only the last fifth, a sock
                m = d and t >= d.get('from', t) and (d['stripe'] if d.get('stripe') and int(t * length / d['every']) % 2 else d['main'])
                leg[p] = tone(m, LV[c]) if m else tuple(c[:3])
            dots, (ax, ay), low, tall = b.of('foot_' + s), b.joints['ankle_' + s], {}, Counter(x for x, _ in b.of('foot_' + s))
            for x, y in dots:
                low[x] = max(low.get(x, 0), y)
            for p in dots:
                (x, y), l = p, LV[b.dots[p]]
                if not f:
                    foot[p] = tuple(b.dots[p][:3])
                    continue
                ox, oy, r = f.get('opening', (0, 0, 0))
                bare = math.dist(p, (ax + ox, ay + oy)) < r and low[x] - y >= 2
                foot[p] = tone(f['open'], l) if bare else tone(f['main'], min(1, l))
                if bare and x == ax + f.get('strap', 99):
                    foot[p] = tone(f['main'], 0)
                if y == low[x] and f.get('sole') and tall[x] > 2:       # not on the tip of a rounded toe
                    foot[p] = tone(f['sole'], -1 if l < 0 else 0)
            out[s] = leg, foot
        return out

    def rise(self, side, tilt, x=None):
        """Rows that column x of a tilted foot (its ankle when left out) stands above the end that stays on the floor."""
        xs = [q for q, _ in self.b.of('foot_' + side)]
        x = self.b.joints['ankle_' + side][0] if x is None else x
        return round(tilt * (max(xs) - x)) if tilt > 0 else round(-tilt * (x - min(xs)))

    def step(self, side, leg, foot, marks, tilt=0.0):
        """The drawn leg taken to the pose. tilt: rows a column of the foot rises per dot away from the
        toe (heel up, > 0) or away from the heel (toes up, < 0)."""
        out = {self.sole(side, p, marks, tilt): c for p, c in foot.items()}
        return {**self.rows(leg, marks, side, ('hip', 'knee', 'ankle'), ('hi', 'kn', 'an')), **out}

    def sole(self, side, p, marks, tilt):
        """Place of a dot of the foot in the pose, which places the ankle; the toe (or the heel) stays on the floor."""
        dx, dy = _shift(marks, 'an' + side.upper())
        return p[0] + dx, p[1] + dy + self.rise(side, tilt) - self.rise(side, tilt, p[0])

    def rows(self, dots, marks, side, names, keys):
        """A limb between three joints: each target row shows one drawn row, moved sideways as a whole. A limb that is
        stretched out sideways goes column by column instead."""
        src = [self.b.joints[f'{n}_{side}'] for n in names]
        move = [_shift(marks, k + side.upper()) for k in keys]
        if len(set(move)) == 1:                 # it only moves: every dot stays
            return {(x + move[0][0], y + move[0][1]): c for (x, y), c in dots.items()}
        wide = src[2][0] - src[0][0]
        if abs(wide) > abs(src[2][1] - src[0][1]):
            s = 1 if wide > 0 else -1           # laid on its side, so that it runs downwards from the trunk
            lay = lambda p: (p[1], p[0] * s)
            made = self._rows({lay(p): c for p, c in dots.items()}, [lay(p) for p in src], [lay(p) for p in move])
            return {(y * s, x): c for (x, y), c in made.items()}
        return self._rows(dots, src, move)

    @staticmethod
    def _rows(dots, src, move):
        dst = [(p[0] + m[0], p[1] + m[1]) for p, m in zip(src, move)]
        rows = {}
        for (x, y), c in dots.items():
            rows.setdefault(y, []).append((x, c))
        top, end, made = min(rows), max(rows), {}
        for y in range(top + move[0][1], dst[2][1] + (end - src[2][1]) + 1):
            i = 0 if y < dst[1][1] else 1
            span = (dst[i + 1][1] - dst[i][1]) or 1
            t = (y - dst[i][1]) / span
            sy = round(src[i][1] + t * (src[i + 1][1] - src[i][1]))
            sx = round(move[i][0] + t * (move[i + 1][0] - move[i][0]))
            for x, c in rows.get(max(top, min(end, sy)), ()):
                made[x + sx, y] = c
        return made

    # ------------------------------------------------------------ the body's outline comes first
    def posed(self, region, marks=None, tilt=(0.0, 0.0)):
        """{place in the picture: dot of the body} of a region in a pose."""
        own = {p: p for p in self.b.of(region)}
        if marks is None:
            return own
        kind, _, s = region.partition('_')
        if kind == 'arm':
            return self.rows(own, marks, s, ('shoulder', 'elbow', 'wrist'), ('sh', 'el', 'wr'))
        if kind == 'leg':
            return self.rows(own, marks, s, ('hip', 'knee', 'ankle'), ('hi', 'kn', 'an'))
        if kind == 'foot':
            return {self.sole(s, p, marks, tilt['lr'.index(s)]): p for p in own}
        if kind in ('hand', 'head', 'neck'):    # these keep their drawing and move as one piece
            dx, dy = _shift(marks, 'ha' + s.upper() if kind == 'hand' else 'head')
            return {(x + dx, y + dy): (x, y) for x, y in own}
        a, c = _shift(marks, 'neck'), _shift(marks, 'pelvis')
        J, out = self.b.joints, {}
        top, end = J['neck'][1], (J['hip_l'][1] + J['hip_r'][1]) / 2
        for x, y in own:                        # the trunk leans row by row
            t = max(0.0, min(1.0, (end - y) / (0.8 * (end - top))))
            t = 1 - t * t * (3 - 2 * t)         # like the trunk of the figure (rig.js)
            out[x + round(a[0] + (c[0] - a[0]) * t), y + round(a[1] + (c[1] - a[1]) * t)] = (x, y)
        return out

    def silhouette(self, marks=None, tilt=(0.0, 0.0)):
        """(dots of the whole drawn body in a pose, the holes in it: the daylight between an arm and the waist, also
        where a gap of one or two dots, say between fist and hip, leads out of it)."""
        body = {p for r in set(self.b.region.values()) for p in self.posed(r, marks, tilt)}
        xs, ys = [x for x, _ in body], [y for _, y in body]
        x0, x1, y0, y1 = min(xs) - 3, max(xs) + 3, min(ys) - 3, max(ys) + 3
        beside = lambda p: ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1))
        air, holes = {(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)} - body, set()
        for shut in (set(), {q for p in body for q in beside(p)} - body):       # as drawn, then with narrow gaps closed
            left = air - shut
            while left:
                part, todo = set(), [left.pop()]
                while todo:
                    p = todo.pop()
                    part.add(p)
                    for q in beside(p):
                        if q in left:
                            left.discard(q)
                            todo.append(q)
                if (x0, y0) in part or len(part) < 4:           # less is a crack between moved rows
                    continue
                holes |= part | ({q for p in part for q in beside(p)} & air)
        return body, holes

    def hug(self, look, cloth, snug, loose, marks=None, tilt=(0.0, 0.0), ease=None):
        """Snug clothes follow the outline of the drawn body, not that of the 3D figure: what stands out further than
        `ease` dots goes, and body dots that the cloth misses beside it are covered. costume.json names the parts and the
        regions they cover: "snug": {"coat": ["torso", "arm_l", "arm_r"]}. cloth: all worn parts, snug: these parts
        alone, loose: the rest alone; all three over the figure."""
        want = self.costume.get('snug') or {}
        ease = self.costume.get('ease', 1) if ease is None else ease
        ramp = {rgb(c): (m, i) for m, r in self.looks[look].items() for i, c in enumerate(r)}
        beside = lambda p: ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1))
        worn = {p for p, c in snug.items() if c != 'doll' and cloth.get(p) == c and loose.get(p) != c}      # snug cloth that is in front
        body, holes = self.silhouette(marks, tilt)
        near, ring = set(body), body
        for _ in range(ease):
            ring = {q for p in ring for q in beside(p)} - near
            near |= ring
        near -= holes                           # snug cloth never closes the daylight between arm and waist
        bare = {p for r in self.costume.get('show', ()) if r[:3] == 'arm' and not any(r in v for v in want.values()) for p in self.posed(r, marks, tilt)}
        near -= bare                            # and a bare arm behind the trunk stays in sight beside the shirt
        near -= {p for p in worn & near - body if sum(q in body or q in worn and q in near for q in beside(p)) < 2}      # nor does one dot stick out
        old_edge = {p for p in worn if any(q not in cloth for q in beside(p))}
        out = dict(cloth)
        for p in worn - near:                   # stands out too far: show what is behind it
            if loose.get(p, 'doll') != 'doll':
                out[p] = loose[p]
            else:
                del out[p]
        left = {p for p in worn if p in near}
        inner = lambda p: [q for q in beside(p) if q in left and q not in old_edge]
        for p in old_edge & left:               # an outline that is no longer at the edge
            if all(q in out or q in body for q in beside(p)) and inner(p):
                out[p] = cloth[inner(p)[0]]
        for parts in want.values():             # body dots the cloth misses, from the cloth outwards
            for r in parts:
                src = self.posed(r, marks, tilt)
                have = {p for p in src if p in left}
                if not have:
                    continue
                path = [(x + 0.5, y + 0.5) for x, y in self.b.path(r)]
                at = lambda p: B.along((src[p][0] + 0.5, src[p][1] + 0.5), path)
                lo, hi = min(map(at, have)), max(map(at, have))
                miss = {p for p in src if p not in out and lo - 0.02 <= at(p) <= hi + 0.02}
                for _ in range(4):
                    grow = {}
                    for p in miss:
                        n = [q for q in beside(p) if q in left]
                        if n:
                            grow[p] = out[n[0]]
                    if not grow:
                        break
                    out.update(grow)
                    left |= set(grow)
                    miss -= set(grow)
        for p in left:                          # one outline, at the new edge
            if out.get(p) in ramp and any(q not in out and (q not in body or q in bare) for q in beside(p)):
                m, i = ramp[out[p]]
                out[p] = rgb(self.looks[look][m][0])
        return out

    def outside(self, pic, marks=None):
        """Share of the picture that leaves the outline of the body, and dots of the body that the picture lost."""
        body, _ = self.silhouette(marks)
        return {'share': round(sum(p not in body for p in pic) / (len(pic) or 1), 2), 'body_lost': sum(p not in pic for p in body)}

    # ------------------------------------------------------------ the whole picture
    def wear(self, look, cloth, inner, held, marks=None, tilt=(0.0, 0.0), order='rl', behind=(), turn=0):
        """cloth: the layer of worn parts, inner: its dots that show the inside, held: the layer of the thing in the hand,
        behind: sides whose hand passes behind the clothes instead of in front of them, turn: degrees the head looks away."""
        b, R, pic, skin = self.b, self.looks[look], {}, set()
        down = {rgb(r[i]): rgb(r[max(0, i - 1)]) for r in R.values() for i in range(5)}
        dyed, L = self.dyed(look), {}
        for s in order:                         # the far leg first
            leg, foot = dyed[s]
            part = {**leg, **foot} if marks is None else self.step(s, leg, foot, marks, tilt['lr'.index(s)])
            for x, y in part:                   # where the legs cross, a dark line parts the far one from the near one
                for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if q in L and q not in part:
                        L[q] = down.get(down.get(L[q], L[q]), L[q])
            L.update(part)
        head = (0, 0) if marks is None else _shift(marks, 'head')
        face = {(x + head[0], y + head[1]): c for (x, y), c in b.face_at(turn)[1].items()}
        for r in self.costume.get('show', ()):  # bare arms: the drawn ones, wherever no cloth lies over them
            if r == 'collar':               # the base of the neck, above an open collar
                neck = b.joints['neck'][1]
                face.update({q: tuple(b.dots[p][:3]) for q, p in self.posed('torso', marks).items() if p[1] <= neck + 6})
                continue
            arm = {p: tuple(b.dots[p][:3]) for p in b.of(r)}
            face.update(arm if marks is None else self.rows(arm, marks, r[-1], ('shoulder', 'elbow', 'wrist'), ('sh', 'el', 'wr')))
        for p, c in cloth.items():
            if c != 'doll' and p in inner:
                pic[p] = c
        pic.update(L)
        for p, c in cloth.items():
            if c == 'doll':
                if p in face:
                    pic[p] = tuple(face[p][:3])
                    skin.add(p)
            elif p not in inner:
                pic[p] = c
        for p, c in face.items():               # a head dot that the doll misses and no cloth covers
            if p not in pic:
                pic[p] = tuple(c[:3])
                skin.add(p)
        for p, c in held.items():
            if c != 'doll':
                pic[p] = c
        for s in 'lr':
            hx, hy = (0, 0) if marks is None else _shift(marks, 'ha' + s.upper())
            under = self.grip(s)
            for x, y in b.of('hand_' + s):
                p = x + hx, y + hy
                if (x, y) in under and held.get(p, 'doll') != 'doll':       # the shaft runs over the palm, the fingers over the shaft
                    continue
                if s in behind and (p in L or p in held or cloth.get(p, 'doll') != 'doll'):
                    continue
                pic[p] = tuple(b.dots[x, y][:3])
                skin.add(p)
        holes = self.silhouette(marks, tilt)[1]     # the body's own holes stay open unless cloth lies there
        self.fill(pic, skin, {p for p, c in cloth.items() if c == 'doll' and p not in pic}, self.under(marks, turn), holes)
        # the hem shades the first two dots of leg below it
        hem = {}
        for (x, y), c in L.items():
            if pic.get((x, y)) == c and (x, y - 1) in pic and pic[x, y - 1] != L.get((x, y - 1)):
                hem[x] = max(y, hem.get(x, 0)) if marks is None else min(y, hem.get(x, 999))
        for x, y in hem.items():
            for q in ((x, y), (x, y + 1)):
                if q in L and pic.get(q) == L[q]:
                    pic[q] = down.get(L[q], L[q])
        self.tidied = self.clean(pic, skin)
        for x, y in skin:                       # hair and collar drop one tone of shadow on the skin right below them
            if (x, y) in face and (x, y - 1) in pic and (x, y - 1) not in skin and self.level[face[x, y]] >= 1:
                pic[x, y] = tuple(b.darker[face[x, y]][:3])
        return pic, skin

    def grip(self, s):
        """Dots of a hand that the held thing covers: the hollow of the fist. costume.json: "grip": {"l": [[47, 97], ...]}."""
        own = self.b.of('hand_' + s)
        dots = {tuple(p) for p in (self.costume.get('grip') or {}).get(s, ())}
        if dots - own:
            raise ValueError(f"'grip' names dots that are not in hand_{s}: {sorted(dots - own)}; its dots are {sorted(own)}")
        return dots

    def under(self, marks, turn):
        """The body's own dots right under the chin and at the wrists, {place in the picture: color}: they show only in gaps."""
        b, J, out = self.b, self.b.joints, {}
        turned = b.face_at(turn)[0] != 0        # a turned head brings its own chin
        for (x, y), r in b.region.items():
            s = r[-1]
            if r == 'torso' and J['chin'][1] * turned < y <= J['neck'][1]:
                j = 'head'
            elif r[:3] == 'arm' and abs(y - J['wrist_' + s][1]) <= 3:
                j = 'ha' + s.upper()
            else:
                continue
            dx, dy = (0, 0) if marks is None else _shift(marks, j)
            out[x + dx, y + dy] = tuple(b.dots[x, y][:3])
        return out

    def fill(self, pic, skin, gaps, own, holes=()):
        """Dots where the modelled figure shows but the drawn one is smaller. Shut in on all sides they would let the
        background shine through, so they take the body's own dot, or the darkest cloth beside them: hair in shadow."""
        beside = lambda p: ((p[0] + 1, p[1]), (p[0] - 1, p[1]), (p[0], p[1] + 1), (p[0], p[1] - 1))
        open_ = [p for p in gaps if p in holes or any(q not in pic and q not in gaps for q in beside(p))]
        shut = set(gaps) - set(open_)
        while open_:                            # a gap that reaches the outside is just the outline
            for q in beside(open_.pop()):
                if q in shut:
                    shut.discard(q)
                    open_.append(q)
        for p in shut & set(own):
            pic[p] = own[p]
            skin.add(p)
        shut -= set(own)
        while shut:
            ring = {p: [pic[q] for q in beside(p) if q in pic and q not in skin] or [pic[q] for q in beside(p) if q in pic] for p in shut}
            done = {p: min(n, key=lambda c: sum(c)) for p, n in ring.items() if n}
            pic.update(done)
            shut -= set(done)

    def lone(self, pic, p):
        x, y = p
        c = pic[p]
        if any(pic.get((x + i, y + j)) == c for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            return False
        return not (c in self.lines and any(pic.get((x + i, y + j)) == c for i in (-1, 1) for j in (-1, 1)))

    def clean(self, pic, skin):
        """Cloth dots that touch their own color only by a corner, or not at all, take the color beside them."""
        n = 0
        for _ in range(3):
            todo = {}
            for (x, y), c in pic.items():
                if (x, y) in skin:
                    continue
                near = [pic[q] for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in pic and q not in skin]
                if self.lone(pic, (x, y)):
                    k = Counter(near)           # with no cloth beside it, it is a crumb and goes
                    todo[x, y] = max(k, key=lambda v: (k[v], -math.dist(v, c))) if k else None
            for p, c in todo.items():
                if self.lone(pic, p):
                    n += 1
                    if c:
                        pic[p] = c
                    else:
                        del pic[p]
            if not todo:
                break
        return n
