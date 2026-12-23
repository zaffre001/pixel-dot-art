"""Characters in the house style: about three heads tall, three-quarter view, facing left.

Proportions, measured on the style reference and kept by the examples (share of the full height):
  head, hair included 35 % | shoulders to waist 18 % | waist to ground 47 %
  width of the hair = 1.15 x height of the head (a loose tuft not counted); it leaves the face by 6-7 dots in front
  eyes: centre 71 % down the head, 7 dots high with the lashes, together about two thirds of the face width
  shoulders narrower than the head; sleeves, hems and trousers open toward the ground
Numbers in dots are for a figure 111 dots high on a 96 x 128 grid.
"""
import math

from .paint import BASE, DEEP, HALF, LIGHT, PALE, SHADE, Shape, mix, ramp


def strand(pts, root=.60, shine=.97, tip=.34, at=.34, edge=.42):
    """One strand of hair is one plane. pts: [(x, y, width) ...] from root to tip; end with width 1.
    The tone runs along the strand: deeper at the root, a bright band at `at`, deep at the tip. `edge` darkens the
    side that turns away from the light. Lay strands from the back of the head to the front, each its own group,
    all with part='hair', so that they are told apart by planes and not by lines."""
    n = len(pts) - 1
    line = []
    for i in range(n):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n)]
        for k in range(10):
            t = k / 10
            line.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    line.append(tuple(pts[-1]))
    last = len(line) - 1
    m = max(q[2] for q in line)
    px, val = {}, {}
    for y in range(int(min(q[1] for q in line) - m), int(max(q[1] for q in line) + m) + 1):
        for x in range(int(min(q[0] for q in line) - m), int(max(q[0] for q in line) + m) + 1):
            d, i, r = min((math.hypot(x + .5 - a, y + .5 - b) / max(.45, w / 2), i, max(.45, w / 2))
                          for i, (a, b, w) in enumerate(line))
            if d > 1:
                continue
            a, b, _ = line[i]
            q, s = line[max(i - 1, 0)], line[min(i + 1, last)]
            tx, ty = s[0] - q[0], s[1] - q[1]
            size = math.hypot(tx, ty) or 1.
            u = ((x + .5 - a) * -ty + (y + .5 - b) * tx) / size / r
            t = i / last
            if t < at:
                v = root + (shine - root) * math.sin(math.pi / 2 * t / at)
            else:
                v = shine + (tip - shine) * ((t - at) / (1 - at)) ** 1.25
            away = u * (-ty * .75 + tx * .65) / size          # > 0: right or lower side of the strand
            px[x, y] = (0, 0, 1)
            val[x, y] = v - edge * 1.3 * max(0, away - .15) * min(1., t / at) + .10 * min(0, away)
    return Shape(px, val)


# k lash, d dark iris, c middle, g bright, l light rim, h glint, w white. Seven dots high, lashes included.
EYE_NEAR = ['.kkkkkkk.', 'kkddddddk', '.dhddcwwk', '.ddccgwwk', '.dccggww.', '..cgggw..', '..cll....']
EYE_FAR = ['kkkkkk', 'kwdddd', 'kwdhdd', '.wddcc', '.wdccg', '..cggg', '...ll.']


def eyes(c, x, y, iris, lash='#4a2430', gap=13):
    """Both eyes of a three-quarter face. x, y: first dot of the far (left) eye; the near eye starts `gap` dots on.
    The iris keeps to its own hue and the glint is a pale tint of it, so that the eyes stay quiet."""
    r = ramp(iris)
    tones = {'k': lash, 'd': r[SHADE], 'c': r[HALF], 'g': r[BASE], 'l': r[LIGHT], 'h': mix(r[PALE], '#ffffff', .2),
             'w': '#e9e6f2'}
    c.dots(x, y, EYE_FAR, tones)
    c.dots(x + gap, y, EYE_NEAR, tones)


BROWS = {'calm': (['..bbb', 'bb...'], ['bbbbb..', '.....bb']),       # outer ends fall: friendly
         'firm': (['bbb..', '...bb'], ['...bbbb', 'bbb....'])}       # inner ends fall: resolute


def brows(c, x, y, hair, mood='calm', gap=13):
    """Eyebrows, in the dark tone of the hair, always lighter than the lashes. x: as for eyes(). y: three dots above the
    lashes, which leaves one row of skin between brow and lash; keep the fringe at least one row above them."""
    r = ramp(hair)
    b = {'b': mix(r[DEEP], r[SHADE], .4)}
    far, near = BROWS[mood]
    c.dots(x, y, far, b)
    c.dots(x + gap + 1, y, near, b)
