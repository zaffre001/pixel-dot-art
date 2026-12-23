"""Characters in the house style: about three heads tall, three-quarter view, facing left.

Proportions, measured on the style reference and kept by the examples (share of the full height):
  head, hair included 35 % | shoulders to waist 18 % | waist to ground 47 %
  width of the hair = 1.15 x height of the head (a loose tuft not counted); it leaves the face by 6-7 dots in front
  eyes: centre 71 % down the head, 7 dots high with the lashes, together about two thirds of the face width
  shoulders narrower than the head; sleeves, hems and trousers open toward the ground
Numbers in dots are for a figure 111 dots high on a 96 x 128 grid.
"""
import math

from .paint import BASE, DEEP, HALF, LIGHT, PALE, SHADE, Shape, blob, limb, mix, ramp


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


# ---- joints: arms and legs follow shoulder-elbow-wrist and hip-knee-ankle ----
def _dir(a, b):
    n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.
    return (b[0] - a[0]) / n, (b[1] - a[1]) / n


def _across(p, d, half, width):
    """a band across the end of a limb"""
    return limb([(p[0] + d[1] * half, p[1] - d[0] * half, width), (p[0] + d[0] * .9, p[1] + d[1] * .9, width + .4),
                 (p[0] - d[1] * half, p[1] + d[0] * half, width)])


def sleeve(joints, widths=(8, 9, 11.5), depth=.45):
    """A sleeve that opens toward the wrist, creased on its shaded side and at the bend of the elbow."""
    (sx, sy), (ex, ey), (wx, wy) = joints
    d = _dir((ex, ey), (wx, wy))
    s = limb([(x, y, w) for (x, y), w in zip(joints, widths)])
    s = s.where(lambda x, y: (x - wx) * d[0] + (y - wy) * d[1] <= 0)
    r = widths[1] / 2
    s = s.flat().fold([(sx + 2.6, sy), (ex + r * .62, ey + 1), (wx + r * .7, wy)], depth, 4.4)
    return s.fold([(ex - r, ey - 2.5), (ex, ey - .5), (ex + r, ey - 1)], depth * .55, 2.2)


def cuff(joints, half=6.2, width=4.2):
    return _across(joints[2], _dir(joints[1], joints[2]), half, width).tube()


def fist(c, joints, skin, group, size=1., light=0.):
    """A loose fist past the cuff, with two short finger lines."""
    d = _dir(joints[1], joints[2])
    ox, oy = joints[2][0] + d[0] * 1.6, joints[2][1] + d[1] * 1.6

    def at(u, v):                                            # u along the forearm, v across it (to the right)
        return ox + (d[0] * u + d[1] * v) * size, oy + (d[1] * u - d[0] * v) * size
    c.add(blob([at(0, -4), at(4, -4.8), at(8, -3.6), at(10, -.4), at(8.2, 3.6), at(3.6, 4.6), at(0, 4)]).flat()
          .fold([at(1, 5), at(9.5, 3)], .45, 3.2), skin, group=group, light=light)
    for v, a, b in ((-1.6, 5, 8), (1.2, 6.6, 9)):
        c.add(limb([(*at(a, v), 1), (*at(b, v), 1)]), skin, group=group, line=False, cast=0, light=-.34 + light)


def trouser(joints, widths=(12, 10.6, 11.6), depth=.50):
    ax, ay = joints[2]
    s = limb([(x, y, w) for (x, y), w in zip(joints, widths)]).where(lambda x, y: y <= ay)
    (hx, hy), (kx, ky), _ = joints
    s = s.flat().fold([(hx + 4.6, hy + 1), (kx + 2, ky), (ax - 1, ay)], depth, 4.6)
    return s.fold([(kx - 5, ky + 2.5), (kx, ky + .5), (kx + 5, ky - 3)], depth * .5, 2.2)


def boot(c, ankle, leather, sole, group, toe=12.5, light=0.):
    """A short round boot seen in three-quarter view; the ground is 12.5 dots under the ankle."""
    x, y = ankle
    s = blob([(x - 4.8, y, 0), (x - 5.6, y + 3), (x - toe + 2.6, y + 4.8), (x - toe - .4, y + 9), (x - toe + 2, y + 12.5, 0),
              (x + 2.6, y + 12.5, 0), (x + 5.4, y + 10), (x + 4.4, y + 5), (x + 4.8, y, 0)])
    c.add(s.puff(5).fold([(x - 7, y + 4), (x - 2, y + 6.4), (x + 4, y + 3)], .3), leather, group=group, light=light)
    c.add(s.where(lambda a, b: b > y + 10.8), sole, group=group, line=False, cast=0)
