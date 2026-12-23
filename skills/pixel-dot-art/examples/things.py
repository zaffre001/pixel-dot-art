"""Single subjects in the lit style: items, a creature, a character. Copy the function nearest to what you need.

  dot.py paint things.py                all six, sharing one small set of colours
  dot.py paint things.py draw knight    only the knight

Each function draws on a Frame around a foot point (x, y), so that the same thing can also stand in a scene (see street.py).
"""
import math

from dotlib.lit import (BASE, DAYS, DEEP, INK, LIGHT, SHADE, UP, Frame, Mat, Shape, blob, curve, ellipse, limb, poly, rect, unit)

DAY = DAYS['day']
RED, LEAF, WOOD, LINEN = Mat('#b9443c', .15), Mat('#5f8a3c', .3), Mat('#a06a45'), Mat('#d6d2c8', .25)
STEEL, GOLD, IRON, LEATHER = Mat('#9aa3b4'), Mat('#cda045', .1), Mat('#4c5468'), Mat('#7a4c34')
GLASS, WINE, CORK, GEL = Mat('#a9ccd2', .4), Mat('#a93350', .5), Mat('#c08a4c'), Mat('#62ac48', .5)
SKIN, HAIR, BLUE, CREAM = Mat('#cc9478', flesh=True), Mat('#b07a3c', .2), Mat('#40709f', .1), Mat('#d9c7a4', .2)
WHITE = Mat('#ffffff', flat=True)
KEEP = ((WHITE, BASE), (SKIN, BASE), (SKIN, SHADE), (GOLD, BASE), (RED, BASE), (LEAF, BASE), (GEL, LIGHT), (GEL, SHADE), (CORK, BASE), (STEEL, LIGHT))


# ---- items -----------------------------------------------------------------------------------------------------------------
def apple(f, x, y):
    """one round form with a dent: the dent is a dark hollow, not a line"""
    body = ellipse(x - 4.2, y - 11.5, 9, 10.8, 6) | ellipse(x + 4.2, y - 11.5, 9, 10.8, -6) | ellipse(x, y - 9, 8, 7.6)

    def form(a, b):
        u, v = (a + .5 - x) / 13.4, (b + .5 - y + 11.5) / 11.6
        return unit((u, v, math.sqrt(max(.05, 1 - u * u - v * v))))
    f.put(body, RED, near=0, face=form, part='apple', bulge=6)
    f.put(ellipse(x + .4, y - 20.4, 4.6, 1.9), RED, near=6, part='dent', fix=DEEP)
    f.put(limb([(x + .4, y - 19.6, 2), (x + .8, y - 24, 2), (x + 3, y - 27.4, 2.6)]), LEATHER, near=8, thick=2)
    leaf = blob([(x + 1.6, y - 24, 0), (x + 5, y - 28.4), (x + 10.4, y - 28), (x + 13.4, y - 24, 0), (x + 8, y - 22.4)])
    f.put(leaf, LEAF, near=9, thick=2, fix=lambda a, b: LIGHT if b < y - 25.4 + (a - x - 6) * .12 else SHADE)
    f.dots(x - 9, y - 17, ['.ww', 'www', 'ww.'], {'w': (WHITE, BASE)})


def potion(f, x, y):
    """Glass shows the light behind it: the wine is darkest under the light and glows on the far side."""
    cy, r = y - 13, 12.6
    f.put(ellipse(x, cy, r, r), GLASS, near=0, bulge=4, part='glass', fix=lambda a, b: SHADE if (a - x) + (b - cy) > 9 else BASE)
    level = cy - 3.4
    wine = Shape({p: n for p, n in ellipse(x, cy, r - 2, r - 2).px.items() if p[1] >= level + .5})

    def glow(a, b):
        d = (a + .5 - x) * .62 + (b + .5 - cy) * .78                       # along the light, away from it
        return DEEP if d < -5.4 else SHADE if d < 1.2 else BASE if d < 6 else LIGHT
    f.put(wine, WINE, near=6, part='wine', fix=glow)
    f.put(ellipse(x, level + 1, 10.4, 2), WINE, near=7, part='wine top', fix=LIGHT)
    for a, b in ((x + 3, cy + 1), (x - 3, cy + 6), (x + 1, cy + 4)):
        f.put(rect(a, b, 2, 2), WINE, near=8, fix=LIGHT)
    f.put(rect(x - 3.6, y - 32, 7.2, 8.4), GLASS, near=1, part='neck', fix=lambda a, b: LIGHT if a < x - 1 else BASE if a < x + 2 else SHADE)
    f.put(blob([(x - 3, y - 37.6, 0), (x + 3, y - 37.6, 0), (x + 3.6, y - 31, 0), (x - 3.6, y - 31, 0)]).tube(), CORK, near=2, thick=4)
    f.put(rect(x - 5, y - 32.4, 10, 3), GLASS, near=5, thick=3, fix=lambda a, b: LIGHT if a < x + 1 else SHADE)
    f.put(limb([(x - 4, y - 28, 1.4), (x + 1, y - 26.6, 1.4), (x + 4.4, y - 28.4, 1.4)]), LEATHER, near=6, thick=1)     # a tag on a string
    f.put(limb([(x + 4, y - 28, 1.2), (x + 8, y - 24, 1.2)]), LEATHER, near=7, thick=1)
    f.put(poly([(x + 7, y - 25), (x + 11, y - 26), (x + 14.6, y - 17), (x + 9, y - 15.4)]), CREAM, near=9, thick=2)
    f.dots(x + 10, y - 21, ['kk', '.k'], {'k': (LEATHER, SHADE)})
    f.dots(x - 9, cy - 6, ['..ww', '.ww.', '.w..', 'ww..', 'w...'], {'w': (WHITE, BASE)})


def mushroom(f, x, y, s=1., near=0., lean=0.):
    """the cap throws its shade on the stem; under the cap only the light from the ground arrives"""
    stem = blob([(x - 4 * s + lean, y - 15 * s, 0), (x + 4 * s + lean, y - 15 * s, 0), (x + 4.6 * s, y - 4 * s), (x + 5.4 * s, y, 0), (x - 5.4 * s, y, 0),
                 (x - 4.6 * s, y - 4 * s)]).tube()
    f.put(stem, CREAM, near=near, part=('stem', x), thick=8 * s, bulge=3)
    X, Y = x + lean, y - 14 * s
    f.put(ellipse(X, Y, 12.6 * s, 3.6 * s), CREAM, near=near + 5, part=('gills', x), face=(0, .9, .4), off=lambda a, b: -1 if (a - round(X)) % 3 == 0 else 0)
    cap = blob([(X - 14 * s, Y, 0), (X - 13.4 * s, Y - 5 * s), (X - 8 * s, Y - 11.6 * s), (X, Y - 14 * s), (X + 8 * s, Y - 11.6 * s),
                (X + 13.4 * s, Y - 5 * s), (X + 14 * s, Y, 0), (X + 7 * s, Y + 1.4 * s), (X, Y + .2 * s), (X - 7 * s, Y + 1.4 * s)])

    def dome(a, b):
        u, v = (a + .5 - X) / (14.6 * s), (b + .5 - Y + 2 * s) / (13 * s)
        return unit((u, v, math.sqrt(max(.04, 1 - u * u - v * v))))
    f.put(cap, RED, near=near + 9, face=dome, part=('cap', x), thick=9 * s, bulge=3)
    for a, b, r in ((-6.4, -6.6, 2.7), (1.6, -10.6, 2.3), (4.6, -4, 2.9), (-11, -2, 1.4), (10.6, -5.6, 1.5)):
        if r * s > 1.2:
            f.put(ellipse(X + a * s, Y + b * s, r * s * 1.05, r * s * .85) & cap, LINEN, near=near + 9.2, face=dome, part=('cap', x), thick=9 * s, bulge=3)


def chest(f, x, y):
    """an open box with a heap of gold: the lid's inside is a quiet dark behind it, so that the gold is the brightest thing"""
    w, h = 42, 17
    top = y - h
    f.put(blob([(x - 1, top + 1, 0), (x - 1.6, top - 12), (x + 4, top - 19.4), (x + 12, top - 21), (x + w - 12, top - 21), (x + w - 4, top - 19.4),
                (x + w + 1.6, top - 12), (x + w + 1, top + 1, 0)]), WOOD, near=0, thick=6, part='lid', face=lambda a, b: UP if b < top - 18 else (0, 0, 1))
    f.put(blob([(x + 2.4, top + 1, 0), (x + 2, top - 11), (x + 6, top - 16.4), (x + 13, top - 17.6), (x + w - 13, top - 17.6), (x + w - 6, top - 16.4),
                (x + w - 2, top - 11), (x + w - 2.4, top + 1, 0)]), WINE, near=-8, part='lining', fix=lambda a, b: DEEP if b < top - 10 or a < x + 9 else SHADE)
    for a in (x + 5, x + w - 9):
        f.put(poly([(a, top - 17), (a + 4, top - 18), (a + 4, top - 21), (a, top - 20)]), IRON, near=2, thick=1, face=UP)
    heap = blob([(x + 1, top + 2, 0), (x + 4, top - 3), (x + 12, top - 7), (x + 20, top - 10), (x + 28, top - 7.6), (x + w - 5, top - 3), (x + w - 1, top + 2, 0)])
    f.put(heap, GOLD, near=6, part='heap', thick=4, fix=SHADE)
    coins = ((9, -4), (15, -7.4), (21, -9.6), (28, -7), (34, -4), (5.4, -1), (12.4, -2.4), (19, -5), (25.6, -4.4), (31, -1.6), (37, -.6), (17, -.6), (24, -.4))
    for i, (a, b) in enumerate(coins):                                      # each coin: a lit top, its own dark edge
        f.put(ellipse(x + a, top + b + 1, 3.6, 2), GOLD, near=8 + i * .3, thick=0, fix=DEEP, part=('edge', i))
        f.put(ellipse(x + a, top + b, 3.4, 1.8), GOLD, near=8.1 + i * .3, thick=0, fix=LIGHT if a < 24 else BASE, part=('coin', i))
    f.put(poly([(x + 28, top - 12), (x + 32, top - 12), (x + 34, top - 9), (x + 30, top - 4.6), (x + 26, top - 9)]), BLUE, near=14, thick=2,
          fix=lambda a, b: LIGHT if a < x + 29 and b < top - 8 else BASE if a < x + 31 else SHADE)
    f.put(rect(x, top, w, h), WOOD, near=16, part='front', thick=12, off=lambda a, b: -1 if (y - b) % 6 == 0 else 0)
    for a in (x + 4, x + w - 9):
        f.put(rect(a, top, 5, h), IRON, near=17, part=('band', a), thick=1)
        f.dots(a + 1, y - 4, ['ww'], {'w': (STEEL, LIGHT)})
    f.put(rect(x - 1, top - 1, w + 2, 3), GOLD, near=18, thick=2, part='rim', off=lambda a, b: -1 if b == top + 1 else 0)
    f.put(blob([(x + 17, top - 1, 0), (x + 25, top - 1, 0), (x + 25, top + 6), (x + 21, top + 9), (x + 17, top + 6)]), GOLD, near=18.6, thick=2, part='lock')
    f.dots(x + 20, top + 2, ['kk', 'kk', '.k'], {'k': (IRON, INK)})
    for a, b in ((x - 6, y + 1), (x + 48, y), (x + 54, y + 2)):             # some did not fit in
        f.put(ellipse(a, b - 1, 3.6, 2), GOLD, near=20, thick=0, fix=DEEP, part=('floor edge', a))
        f.put(ellipse(a, b - 2, 3.4, 1.8), GOLD, near=20.1, thick=0, fix=BASE, part=('floor coin', a))


# ---- a creature ------------------------------------------------------------------------------------------------------------
def slime(f, x, y):
    """It lands from a jump, so it is wide and leans on. Gel lets the light through: bright at the far foot, with a coin it swallowed."""
    body = blob([(x - 20, y, 0), (x - 21.6, y - 5), (x - 18, y - 14), (x - 10, y - 23), (x - 1, y - 27), (x + 5, y - 31.6, .4), (x + 7, y - 25.6),
                 (x + 14.6, y - 16), (x + 19.6, y - 6), (x + 18.6, y, 0)])

    def glow(a, b):
        u, v = (a + .5 - x + 1) / 21, (b + .5 - y + 11) / 17
        d = u * .6 + v * .8
        return LIGHT if d > .6 or (b > y - 3 and u > -.5) else BASE if d > .22 or d < -.55 else SHADE
    f.put(body, GEL, near=0, part='gel', fix=glow, least=10)
    f.put(ellipse(x + 8, y - 8, 4, 4), GOLD, near=6, part='coin', fix=lambda a, b: SHADE if (a - x - 8) + (b - y + 8) > -1 else BASE)
    f.put(blob([(x - 12, y - 18), (x - 8, y - 22), (x - 4, y - 23.4), (x - 7, y - 20), (x - 11, y - 15.6)]), GEL, near=7, part='sheen', fix=LIGHT)
    f.dots(x - 11, y - 20, ['..ww', '.ww.'], {'w': (WHITE, BASE)})
    eye = {'k': (IRON, INK), 'w': (WHITE, BASE)}
    f.dots(x - 13, y - 14, ['.kk.', 'kwkk', 'kkkk', '.kk.'], eye)
    f.dots(x - 3, y - 14, ['.kk.', 'kwkk', 'kkkk', '.kk.'], eye)
    f.dots(x - 8, y - 9, ['k...k', '.kkk.'], eye)
    for a, b, r in ((x - 26, y - 5, 1.7), (x + 24, y - 9, 2.1), (x + 28, y - 2, 1.4)):                          # drops thrown off by the landing
        f.put(ellipse(a, b, r, r), GEL, near=2, fix=BASE)


# ---- a character -----------------------------------------------------------------------------------------------------------
def knight(f, X, Y, near=40):
    """86 dots high, sword up, shield before the body. The shield covers half of the body and the cape blows one way, so the
    outline tells the story even as a plain shadow."""
    def P(*pts):
        return [(X + q[0], Y + q[1], *q[2:]) for q in pts]

    def put(shape, mat, z, part, bulge=2.5, **k):
        k.setdefault('thick', 7)
        return f.put(shape, mat, near=near + z, bulge=bulge, part=part, actor=True, **k)

    def folds(x, y):
        t = math.atan2(y + .5 - (Y - 62), x + .5 - X)
        return unit((-.75 if t * 5 % 1 < .62 else 1.1, -.1, .8))
    put(blob(P((-10, -58), (10, -58), (20, -47), (30, -37), (37, -25, 0), (29, -21), (32, -11, 0), (20, -10), (14, -5, 0), (4, -13), (-8, -14), (-13, -30))), RED, -4,
        'cape', 2, face=folds, least=12)
    # sword arm, the blade in two halves: one for the light, one for the shade
    put(poly(P((23, -76), (28, -76), (35, -104), (34, -108), (30, -104))), STEEL, 1, 'blade', 0, thick=2,
        face=lambda x, y: (-.6, -.5, .6) if x + .5 - X < 25.6 + (Y - 76 - y) / 4 else (.7, .5, .4))
    put(limb(P((18.6, -76.4, 3), (32, -73, 3)), smooth=False), GOLD, 3, 'guard', 1, thick=3)
    put(limb(P((24.6, -74, 3), (23, -66, 3)), smooth=False), LEATHER, 2, 'grip', 1, thick=2)
    put(limb(P((10, -55, 8), (20, -54.6, 7), (23, -65, 6.4))), STEEL, 2, 'sword arm')
    put(ellipse(X + 23.4, Y - 68.6, 4, 3.6), LEATHER, 5, 'glove', 1)
    # legs braced; the weight is on one of them
    for side, pts, foot in (('l', ((-5, -32, 10), (-10.6, -19, 8.4), (-13, -7, 7)), -14), ('r', ((5, -32, 10), (8, -19, 8.4), (8.6, -7, 7)), 9)):
        put(limb(P(*pts)), STEEL, 0, 'leg ' + side)
        put(ellipse(X + pts[1][0], Y - 20, 4.8, 4.4), STEEL, 4, 'knee ' + side, 1)
        put(blob(P((foot - 4.4, -9, 0), (foot + 4.4, -9, 0), (foot + 5.4, -4), (foot + 5.6, 0, 0), (foot - 6, 0, 0), (foot - 5.6, -4))), LEATHER, 3, 'boot ' + side)
    # a coat over mail, belted
    put(blob(P((-10, -58), (-11, -48), (-8.4, -38, 0), (8.4, -38, 0), (11, -48), (10, -58), (0, -60.6))).tube(), STEEL, 2, 'mail', 4)
    put(blob(P((-7.6, -58.6, 0), (-9, -47), (-7.6, -38), (-12.6, -25, 0), (-5, -22.6), (0, -25), (6, -22.6), (13, -25.4, 0), (7.8, -38), (9, -47), (7.6, -58.6, 0),
              (0, -55))), BLUE, 4, 'coat', 3,
        face=lambda x, y: unit((-.6 if x < X - 3 else .16 if x < X + 3 + max(0, y - Y + 38) * .35 else 1.2, -.12, .75)), least=8)
    put(limb(P((-8.4, -38.6, 3.4), (0, -37.4, 3.4), (8.4, -38.6, 3.4))), LEATHER, 8, 'belt', 1)
    put(rect(X - 2, Y - 40, 5, 5), GOLD, 10, 'buckle', 0)
    put(ellipse(X + 11.4, Y - 55.6, 6, 5.2), STEEL, 8, 'shoulder r', 2)
    put(ellipse(X - 11.4, Y - 55.6, 6, 5.2), STEEL, 8, 'shoulder l', 2)
    # head: an open helmet; its brow shades the eyes, the light finds the chin
    put(blob(P((-7.6, -77), (-8, -69), (-5.6, -62), (0, -59.4), (5.6, -62), (8, -69), (7.6, -77))), SKIN, 5, 'face', 1,
        face=lambda x, y: (-.1, -.1, .98) if x < X + 3 else (.8, .2, .5))
    put(blob(P((-10.4, -73, 0), (-10, -80), (-5.4, -86.4), (0, -87.6), (5.4, -86.4), (10, -80), (10.4, -73, 0), (0, -75.4))), STEEL, 9, 'helmet', 4)
    put(blob(P((-10.4, -74, 0), (-6.6, -74, 0), (-7, -67), (-3.6, -60.4, 0), (-8, -62.4), (-10.4, -67))), STEEL, 9, 'cheek l', 1, thick=2)
    put(blob(P((10.4, -74, 0), (6.6, -74, 0), (7, -67), (3.6, -60.4, 0), (8, -62.4), (10.4, -67))), STEEL, 9, 'cheek r', 1, thick=2)
    put(limb(P((-10.6, -73, 3), (0, -75.6, 3), (10.6, -73, 3))), GOLD, 11, 'brow', 1)
    put(blob(P((-3, -86, 0), (-1, -94), (7, -98.6), (15, -96), (20.6, -88, 0), (13, -90), (7, -88.6), (3, -85, 0))), RED, 6, 'plume', 3, least=6)
    f.dots(X - 5, Y - 71, ['kk.....kk', 'kk.....kk', 'kk.....kk'], {'k': (LEATHER, INK)})
    f.dots(X - 2, Y - 64, ['mmmm'], {'m': (SKIN, DEEP)})

    # the shield: the nearest thing, bowed, so that one side of it turns from the light
    def bowed(x, y):
        return unit(((x - X + 15) / 12, (y - Y + 44) / 26, .8))
    put(blob(P((-25, -55, 0), (-15, -58), (-5, -55, 0), (-5, -44), (-9, -34), (-15, -27, 0), (-21, -34), (-25, -44))), GOLD, 16, 'shield', 2, face=bowed)
    put(blob(P((-23, -53.4, 0), (-15, -55.6), (-7, -53.4, 0), (-7, -44), (-10.4, -35.4), (-15, -30, 0), (-19.6, -35.4), (-23, -44))),
        lambda x, y: CREAM if (x < X - 15) == (y < Y - 44) else RED, 17, 'shield', 2, face=bowed)


SIZES = {'apple': (apple, 32, 32, 15, 30), 'potion': (potion, 40, 44, 18, 42), 'mushroom': (None, 48, 44, 0, 0), 'chest': (chest, 72, 44, 12, 40),
         'slime': (slime, 64, 40, 32, 37), 'knight': (knight, 72, 112, 29, 110)}


def draw(only=None):
    out = {}
    for name, (thing, w, h, x, y) in SIZES.items():
        if only in (None, name):
            out[name] = f = Frame(w, h, DAY)
            if name == 'mushroom':                                           # a family, no two alike
                mushroom(f, 20, 40, 1.12, lean=-1)
                mushroom(f, 38, 41, .62, near=14, lean=2)
            else:
                thing(f, x, y)
    return out
