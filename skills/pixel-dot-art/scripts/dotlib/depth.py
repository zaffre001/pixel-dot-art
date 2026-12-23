"""Planes: what lies near, in the middle and far off, measured from the nearness of every part of a Frame (lit.py).

Pixelcore (github.com/xikhar/pixelcore, MIT) thinks of a picture as planes with gaps between them, and James Gurney ("Color and Light", his posts
on value stepping) lets the values close up from plane to plane. Here a plane never gets a colour of its own: it is told apart by the tones it may use
(references/coloring.md, rule 5).

  MID   where the subject acts: every tone, so the strongest contrast is there
  FAR   behind it: middle tone and shade only. The light tones go first (rule 5), and the darkest ones too, so that the values lie close together
  NEAR  in front of it, at the edges of the picture: one tone darker, a frame that one looks past

    f.planes = depth.split(f)          the simple way (cel.py) then paints by plane
    dot.py paint SCRIPT --planes       prints the table and saves a picture of the planes; it changes no colour
"""
import math

from .color import rgb_to_oklab

FAR, MID, NEAR = range(3)
NAMES = ('far', 'mid', 'near')
N2 = ((1, 0), (0, 1))


class Planes:
    """of: {thing: plane}; a ground that runs through several planes has none (None): it ties them together.   cuts: the nearness where one plane ends."""

    def __init__(self, of, cuts, subject):
        self.of, self.cuts, self.subject = of, cuts, subject

    def tone(self, plane, k):
        """the tone that a plane shows for the tone k (0 INK, 1 DEEP ... 5 BRIGHT)"""
        if plane == FAR:
            return max(2, min(3, k))
        if plane == NEAR:
            return max(1, min(3, k - 1))
        return k

    def at(self, f, i):
        """the plane of dot number i; on the ground it goes by the dot"""
        plane = self.of.get(thing(f, i))
        return plane if plane is not None else FAR if f.near[i] < self.cuts[0] else NEAR if f.near[i] > self.cuts[1] else MID


def thing(f, i):
    """what a dot belongs to: its figure, or its part of the place"""
    return f.figure.get(f.part[i], f.part[i])


def split(f, subject=None, least=.08, **given):
    """Sort the things of a Frame into planes. subject: names of the figures that act; None = all that a model placed as figures ('smith/apron' -> 'smith').
    Near is what lies wholly in front of them. Far begins behind the widest gap behind them that still leaves `least` of the picture to it
    (a thinner plane looks like a stripe).   given: the last word is yours, such as lantern=NEAR (a name that is no word goes into **{'...': NEAR})."""
    size, depth = f.w * f.h, {}
    for i, p in enumerate(f.part):
        if p is not None:
            depth.setdefault(thing(f, i), []).append(f.near[i])
    for d in depth.values():
        d.sort()
    at = lambda name, q: depth[name][min(len(depth[name]) - 1, int(len(depth[name]) * q))]         # noqa: E731
    if subject is None:
        subject = {p.split('/')[0] for p in f.part if isinstance(p, str) and '/' in p} or {max(depth, key=lambda n: at(n, .5))}
    subject = {subject} if isinstance(subject, str) else set(subject)
    back, front = min(at(n, .02) for n in subject), max(at(n, .98) for n in subject)
    behind = sorted((at(n, .5), n) for n in depth if n not in subject and at(n, .9) < back)
    gaps, seen = [], 0
    for (d, n), (e, _) in zip(behind, behind[1:] + [(back, None)]):
        seen += len(depth[n])
        if seen >= least * size:
            gaps.append((e - d, (d + e) / 2))
    cuts = (max(gaps)[1] if gaps else -math.inf, front)
    of = {}
    for n in depth:
        if n in subject:
            of[n] = MID
        elif at(n, .05) < cuts[0] and at(n, .95) > back:                         # floor, street, river
            of[n] = None
        else:
            of[n] = NEAR if at(n, .1) > front else FAR if at(n, .5) < cuts[0] else MID
    return Planes({**of, **given}, cuts, subject)


def measure(f, pic, planes):
    """-> ({plane: share, lightness (dark end, middle, light end), chroma}, {'mid|far': difference where they meet}).
    The difference is the median distance in OKLab of dots that touch across the border; under .10 the two planes run into each other."""
    where, dots, meet = {}, {}, {}
    lab = {c: rgb_to_oklab(c) for c in set(pic.values())}
    for q, c in pic.items():
        where[q] = planes.at(f, q[1] * f.w + q[0])
        dots.setdefault(where[q], []).append(lab[c])
    for (x, y), a in where.items():
        for q in ((x + dx, y + dy) for dx, dy in N2):
            if q in where and where[q] != a and None not in (planes.of.get(thing(f, y * f.w + x)), planes.of.get(thing(f, q[1] * f.w + q[0]))):
                meet.setdefault(tuple(sorted((a, where[q]), reverse=True)), []).append(math.dist(lab[pic[x, y]], lab[pic[q]]))
    table = {}
    for plane in sorted(dots, reverse=True):
        v = sorted(d[0] for d in dots[plane])
        table[NAMES[plane]] = {'share': round(100 * len(v) / len(pic), 1), 'lightness': [round(v[int((len(v) - 1) * k)], 2) for k in (.05, .5, .95)],
                               'chroma': round(sum(math.hypot(d[1], d[2]) for d in dots[plane]) / len(v), 3)}
    return table, {f'{NAMES[a]}|{NAMES[b]}': round(sorted(v)[len(v) // 2], 2) for (a, b), v in sorted(meet.items(), reverse=True)}


GREY = {NEAR: 48, MID: 128, FAR: 214}


def picture(f, pic, planes):
    """two pictures in one, side by side: the planes in three greys, and the picture without its hues. -> (w, h, rgba)"""
    rows, gap = [], [(255, 255, 255, 255)] * 4
    for y in range(f.h):
        a, b = [], []
        for x in range(f.w):
            c = pic.get((x, y))
            g, v = (0, 0) if c is None else (GREY[planes.at(f, y * f.w + x)], round(255 * max(0., min(1., rgb_to_oklab(c)[0]))))
            a.append((g, g, g, 255 if c else 0))
            b.append((v, v, v, 255 if c else 0))
        rows += a + gap + b
    return 2 * f.w + 4, f.h, rows
