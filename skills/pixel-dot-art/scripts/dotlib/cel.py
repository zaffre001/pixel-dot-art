"""The simple way to shade: a piece shows its own colour, one shade with one clean edge, and one light part. Nothing finer.

Cel is a Frame (lit.py) that lays its tones like this; everything else (shapes, materials, hours, lamps) stays the same.
The way of thinking comes from a cel shader that the maintainer gave as an example; the code is written new, for dots:

  1. The lit part is the middle colour of the material (BASE), the shade is the tone below it (SHADE). A wide piece has one light part (LIGHT) where it faces the light.
  2. The edges between them follow the large form: small bumps bend them, they never make a patch of their own.
  3. Shade starts at the rim of a piece or under something that covers it. An island of shade in the middle of a lit face goes.
  4. A face stays open: shade only where it turns away at its outline, and under hair and hat.
  5. What tells the build of a thing stays as a line one tone darker: the partings between large locks of hair, the seam where one plate lies on another.
     The hair of a head has one band of light round it, made of strokes of unequal length; metal has a small hard glint.
     The outline of a figure is a line of its own in the two dark tones of what it runs along (coloring.md, rule 7), darker than any face: one tone lighter
     where it faces the light, darkest where it turns away or runs along shade; where it looks straight into the light it may fade to the shade of the face.
     So a small object has two colours in its outline and a larger one three. Inside, only the gaps between materials get the one darkest colour.
  6. The light comes from the side the figure looks to (Day.front), so that face and chest are not in their own shade.
  7. The colours are those of references/coloring.md; ramps.RED can turn all of them together: Cel(w, h, DAY.front(1, ramps.RED)).
  8. Few colours for each object (what one figure wears of one material, or one thing of the place), its outline not counted: two for skin, its own colour and a shade;
     three for what covers more dots than the skin of the figure (light, middle, shade); two more for what covers fewer (the darkest and the brightest tone).
  9. With f.planes = depth.split(f) what is far and what is near keep to fewer tones than the middle, where the subject acts (depth.py).
"""
from .depth import FAR, NEAR
from .lit import BASE, BRIGHT, DEEP, INK, LIGHT, LOW, N4, N8, SHADE, Frame, _distance, math, noise, settle, unit

LINE = (.75, -.1)                                      # cosine between the way the outline faces and the light: where the line takes its next darker tone
TURN, SHINE, COVER = .28, .76, .45                     # cosine of the angle where shade begins, where light begins; how far covered a dot is when it lies in shade
SKIN = 330                                             # dots of skin that a figure of 80 dots shows: the measure where a picture has no person
LOOSE = 1.5                                            # a patch of shade with less rim than this (times the root of its size) hangs loose in a lit face


class Cel(Frame):
    simple = True
    planes = None                                      # depth.split(f)

    def put(self, shape, mat, *args, calm=False, sheen=False, **settings):
        """as Frame.put.   calm=True: a face (4).   sheen=True: the hair of a head (5)."""
        out = super().put(shape, mat, *args, **settings)
        part = settings.get('part') or self.count
        self.set[part].update(calm=calm, sheen=sheen)
        return out

    def light(self, reach=90):
        size = {}
        for p in self.part:
            size[p] = size.get(p, 0) + 1
        for p, n in size.items():                                             # no crumbs of shade on walls and floors either
            self.least[p] = max(self.least.get(p, 4), 6 if p in self.figure else min(30, n * .02))
        self.limits()
        return {(x, y): self.fit(y * self.w + x, k) for (x, y), k in super().light(reach).items()}

    def thing(self, i):
        """the object that a dot belongs to: (figure or part of the place, colour of its material)"""
        return self.figure.get(self.part[i], self.part[i]), self.mat[i].color

    def limits(self):
        """-> {object: (darkest, lightest tone it may use)}   (8)"""
        size, skin = {}, {}
        for i, m in enumerate(self.mat):
            if m and not m.flat and (i % self.w, i // self.w) not in self.meant:
                k = self.thing(i)
                size[k] = size.get(k, 0) + 1
                if m.kind == 'skin':
                    skin[k[0]] = skin.get(k[0], 0) + 1
        usual, flesh = max(skin.values(), default=SKIN), {m.color for m in self.mat if m and m.kind == 'skin'}
        self.span = {k: (SHADE, BASE) if k[1] in flesh else (SHADE, LIGHT) if n >= skin.get(k[0], usual) else (DEEP, BRIGHT) for k, n in size.items()}
        return self.span

    def fit(self, i, k):
        """the tone that dot number i shows for the tone k: within the limits of its object, then in the tones of its plane"""
        if k <= INK or self.mat[i].flat:
            return k
        low, high = self.span.get(self.thing(i), (DEEP, BRIGHT))
        k = max(low, min(high, k))
        return self.planes.tone(self.plane(i), k) if self.planes else k

    def plane(self, i):
        """FAR, MID or NEAR; None on a ground that runs through all of them"""
        return self.planes.of.get(self.figure.get(self.part[i], self.part[i])) if self.planes else None

    def objects(self):
        """after render(): {object: (how many colours its faces show, how many they may, how many its outline shows)}; at night they are counted by their tones"""
        used, line = {}, {}
        for (x, y), k in self.tones.items():
            i = y * self.w + x
            if k > INK and not self.mat[i].flat:
                (line if (x, y) in self.line else used).setdefault(self.thing(i), set()).add(k)
        return {n: (len(used.get(n, ())), self.span[n][1] - self.span[n][0] + 1 if n in self.span else 5, len(line.get(n, ()))) for n in {**used, **line}}

    def _tones(self, p, dots, step, cast, form, key):
        W, look, all_ = self.w, self.set.get(p, {}), set(dots)
        kind = self.mat[dots[0][1] * W + dots[0][0]].kind
        if look.get('laid') or self._flat(p, dots):
            return super()._tones(p, dots, step, cast, form, key)
        wide = 2 * max(_distance(all_).values())
        big = blur({(x, y): self.face[y * W + x] for x, y in dots}, 2 if wide < 7 else 4 if wide < 16 else 8)
        value = {q: sum(a * b for a, b in zip(n, key)) for q, n in big.items()}
        inner = [q for q in dots if all((q[0] + a, q[1] + b) in all_ for a, b in N4)]      # the outline will cover the rest
        ranks = sorted(value[q] for q in (inner if len(inner) > 30 else dots))
        turn, shine = TURN, max(SHINE, ranks[int(len(ranks) * .8)])
        if len(dots) > 60:                                                    # a large piece always has some shade, and never more than two fifths of it
            turn = max(ranks[int(len(ranks) * .14)], min(ranks[int(len(ranks) * .42)], TURN))
        under = {q for q in dots if self.shut[q] > COVER} | cast & all_
        dark = {q for q in dots if value[q] < (.1 if look.get('calm') else turn) and not (look.get('calm') and big[q][2] > .5)}
        dark = clean(dark | under, all_, max(6, min(40, len(dots) * .07)))
        for g in groups(dark):
            rim = sum((x + a, y + b) not in all_ for x, y in g for a, b in N4)
            if len(g) < len(dots) * .3 and rim < LOOSE * math.sqrt(len(g)) and not under & set(g):
                dark -= set(g)
        light, line = set(), set()
        if kind == 'metal':
            half = unit((key[0], key[1], key[2] + 1))
            mirror = {q: sum(a * b for a, b in zip(n, half)) for q, n in big.items()}
            top = max(.86, sorted(mirror.values())[-max(1, len(dots) // 9)])
            light = clean({q for q in dots if mirror[q] > top and q not in dark}, all_, 3, 0)
            for x, y in dots:
                i = y * W + x
                if y and self.part[i - W] != p and self.figure.get(self.part[i - W], 0) == self.figure.get(p) and self.near[i - W] > self.near[i]:
                    line.add((x, y))
        elif look.get('sheen'):
            for x, y in dots:                                                 # n: how far up this place on the head faces
                n, up, down = -big[x, y][1], .06 + .12 * noise(x // 2, 0, 3), .08 + .2 * noise(x // 2, 1, 7)
                if (x, y) not in dark and .46 - down < n < .46 + up and noise(x // 5, 1, 5) > .2:
                    light.add((x, y))
        elif kind != 'hair' and wide > 6 and not look.get('calm'):
            light = clean({q for q in dots if value[q] > shine and q not in dark}, all_, max(6, len(dots) * .06))
        for x, y in dots:
            i = y * W + x
            far, q = self.back[i], (x, y)
            k = SHADE if q in dark else (BRIGHT if kind == 'metal' else LIGHT) if q in light else BASE
            k = max(DEEP, k - (q in line) - (far > 1))
            step[q] = max(DEEP, min(look.get('top', BRIGHT), BRIGHT - far, k + self.off[i]))

    def _edges(self, step):
        """The outline by the way it faces, and the darkest colour in the gaps where materials meet, if they are longer than two dots."""
        edge, gaps = self._outline(step)
        for g in groups(gaps):
            if len(g) > 2:
                step.update(dict.fromkeys(g, INK))
        W, H, who, light = self.w, self.h, self.figure, unit((*self.day.key[:2], 0))
        size, turn, under = {}, {}, {}
        for x, y in edge:
            n, i = [0., 0.], y * W + x
            for a in range(-2, 3):                                            # from the figure to what is not the figure
                for b in range(-2, 3):
                    X, Y = x + a, y + b
                    if (a or b) and (not (0 <= X < W and 0 <= Y < H) or who.get(self.part[Y * W + X]) != who[self.part[i]]):
                        d = a * a + b * b
                        n[0], n[1] = n[0] + a / d, n[1] + b / d
            size[self.thing(i)] = size.get(self.thing(i), 0) + 1
            turn[x, y] = sum(a * b for a, b in zip(unit((*n, 0)), light))
        for x, y in set(step) - edge.keys():                                  # a piece on top throws a line of shade on the one below, on the side away from the light
            i = y * W + x
            if self.part[i] not in who or step[x, y] == INK or (x, y) in self.meant:
                continue
            n = [sum(v) for v in zip((0, 0), *((-a, -b) for a, b in N8 if self._over(x + a, y + b, i)))]
            if any(n):
                t = sum(a * b for a, b in zip(unit((*n, 0)), light))
                if t < LINE[1]:
                    under[x, y] = t
        under = {q for g in groups(under) if len(g) > 2 for q in g}
        self.line = {}
        for (x, y), t in turn.items():
            i = y * W + x
            tones = (SHADE if size[self.thing(i)] >= 24 else DEEP, DEEP, LOW)
            shady = 2 * sum(k <= SHADE for k in edge[x, y]) > len(edge[x, y])
            self.line[x, y] = LOW if shady else tones[sum(t < c for c in LINE)]
        for x, y in under:
            self.line[x, y] = max(self.fit(y * W + x, DEEP), min(SHADE, step[x, y] - 1))
        settle({(x, y): self.thing(y * W + x) for x, y in self.line}, self.line, lambda who: 3)
        for (x, y), k in self.line.items():
            plane = self.plane(y * W + x)
            self.line[x, y] = step[x, y] = max(k, DEEP) if plane == FAR else min(k, DEEP) if plane == NEAR else k

    def _over(self, x, y, i):
        """does another piece of the same figure lie on dot number i from here?"""
        if not (0 <= x < self.w and 0 <= y < self.h):
            return False
        j = y * self.w + x
        return self.part[j] != self.part[i] and self.figure.get(self.part[j]) == self.figure[self.part[i]] and self.near[j] > self.near[i] + .8 and (x, y) not in self.meant

    def lamplight(self):
        """The rings of light keep even edges. By day a flame lights floors and what is lit for the most part; it does not pick out single bricks,
        and it leaves skin and the near and far planes in their few tones."""
        W, out, few = self.w, [], set()
        if not self.day.lamps:
            few = {k for k, (low, high) in self.span.items() if high < LIGHT or self.planes and self.planes.of.get(k[0]) in (FAR, NEAR)}
        for level in super().lamplight():
            size, near = {}, {}
            for (x, y), k in level.items():
                p = self.part[y * W + x]
                size[p], near[p] = size.get(p, 0) + 1, near.get(p, 0) + (k > 2)
            if not self.day.lamps:
                for x, y in level:
                    p = self.part[y * W + x]
                    if near[p] < size[p] * .5 and self.face[y * W + x][1] > -.7 or self.thing(y * W + x) in few:
                        level[x, y] = 0
            same = {(x, y): self.figure.get(self.part[y * W + x], self.part[y * W + x]) for x, y in level}
            settle(same, level, lambda who: 24)
            out.append(level)
        return out


def blur(face, times):
    """directions averaged with their neighbours, so that only the large form is left"""
    for _ in range(times):
        new = {}
        for x, y in face:
            near = [face[q] for q in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if q in face]
            new[x, y] = unit([sum(c) for c in zip(*near)])
        face = new
    return face


def groups(dots, by=N8):
    """the connected pieces of a set of dots"""
    left = set(dots)
    for start in sorted(left):
        if start not in left:
            continue
        left.remove(start)
        todo, piece = [start], []
        while todo:
            x, y = todo.pop()
            piece.append((x, y))
            for q in [(x + a, y + b) for a, b in by]:
                if q in left:
                    left.remove(q)
                    todo.append(q)
        yield piece


def clean(mask, inside, least, rounds=2):
    """a set of dots with an even edge, without holes and islands under `least` dots"""
    for _ in range(rounds):
        new = set()
        for x, y in inside:
            near = [q for q in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)) if q in inside]
            if 2 * sum(q in mask for q in near) + ((x, y) in mask) > len(near):
                new.add((x, y))
        mask = new
    for g in list(groups(inside - mask, N4)):
        if len(g) < min(least, len(inside)):
            mask = mask | set(g)
    for g in list(groups(mask, N4)):
        if len(g) < min(least, len(inside)):
            mask = mask - set(g)
    return mask
