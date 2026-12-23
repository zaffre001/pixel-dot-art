"""The simple way to shade: a piece has a lit part and one shade with one clean edge. Nothing finer.

Cel is a Frame (lit.py) that lays its tones like this; everything else (shapes, materials, hours, lamps) stays the same.
The way of thinking comes from a cel shader that the maintainer gave as an example; the code is written new, for dots:

  1. The lit part takes the light tone (LIGHT) as one flat colour, and the middle colour of the material (BASE) is the shade. There is no light patch on top.
  2. The edge between them follows the large form: small bumps bend it, they never make a patch of their own.
  3. Shade starts at the rim of a piece or under something that covers it. An island of shade in the middle of a lit face goes.
  4. A face stays open: shade only where it turns away at its outline, and under hair and hat.
  5. What tells the build of a thing stays as a line one tone darker: the partings between large locks of hair, the seam where one plate lies on another.
     Only metal has a third tone, a small hard glint.
  6. The light comes from the side the figure looks to (Day.front), so that face and chest are not in their own shade.
  7. The colours are those of references/coloring.md; ramps.RED can turn all of them together: Cel(w, h, DAY.front(1, ramps.RED)).
"""
from .lit import BASE, BRIGHT, DEEP, LIGHT, N4, N8, SHADE, Frame, _distance, math, settle, unit

TURN, COVER = .28, .45                                  # cosine of the angle where shade begins; how far covered a dot is when it lies in shade
LOOSE = 1.5                                            # a patch of shade with less rim than this (times the root of its size) hangs loose in a lit face


class Cel(Frame):
    simple = True

    def put(self, shape, mat, *args, calm=False, **settings):
        """as Frame.put.   calm=True: a face (3)."""
        out = super().put(shape, mat, *args, **settings)
        part = settings.get('part') or self.count
        self.set[part].update(calm=calm)
        return out

    def light(self, reach=90):
        size = {}
        for p in self.part:
            size[p] = size.get(p, 0) + 1
        for p, n in size.items():                                             # no crumbs of shade on walls and floors either
            self.least[p] = max(self.least.get(p, 4), 6 if p in self.figure else min(30, n * .02))
        step = super().light(reach)
        for x, y in step:                                                     # the lit part takes the light tone, and the middle colour becomes the shade
            i = y * self.w + x
            if self.fix[i] is None:
                step[x, y] = max(step[x, y], min(LIGHT, step[x, y] + 1))
        return step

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
        turn = TURN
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
        for x, y in dots:
            i = y * W + x
            far, q = self.back[i], (x, y)
            k = SHADE if q in dark else BRIGHT if q in light else BASE
            k = max(DEEP, k - (q in line) - (far > 1))
            step[q] = max(DEEP, min(look.get('top', BRIGHT), BRIGHT - far, k + self.off[i]))

    def _edges(self, step):
        """One dark line round a figure, and in the gaps where its materials meet, if they are longer than two dots."""
        edge, gaps = self._outline(step)
        for g in groups(gaps):
            if len(g) > 2:
                edge.update(dict.fromkeys(g, DEEP))
        step.update(dict.fromkeys(edge, DEEP))

    def lamplight(self):
        """The rings of light keep even edges. By day a flame lights floors and what is lit for the most part; it does not pick out single bricks."""
        W, out = self.w, []
        for level in super().lamplight():
            size, near = {}, {}
            for (x, y), k in level.items():
                p = self.part[y * W + x]
                size[p], near[p] = size.get(p, 0) + 1, near.get(p, 0) + (k > 2)
            if not self.day.lamps:
                for x, y in level:
                    p = self.part[y * W + x]
                    if near[p] < size[p] * .5 and self.face[y * W + x][1] > -.7:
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
