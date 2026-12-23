"""Single subjects in the lit style: items, a creature, a character. Copy the function nearest to what you need.

  dot.py paint things.py                all six, sharing one small set of colours
  dot.py paint things.py draw knight    only the knight: cloth, plate, blade, leather, a face and a hand, each laid in its own way

Each function draws on a Frame around a foot point (x, y), so that the same thing can also stand in a scene (see street.py).
"""
import math

from dotlib.lit import (BASE, DAYS, DEEP, INK, LIGHT, SHADE, UP, Frame, Mat, Shape, blob, curve, ellipse, limb, poly, rect, unit)

DAY = DAYS['day']
RED, LEAF, WOOD, LINEN = Mat('#b9443c', .15), Mat('#5f8a3c', .3), Mat('#a06a45'), Mat('#d6d2c8', .25)
STEEL, GOLD, IRON, LEATHER = Mat('#9aa3b4'), Mat('#cda045', .1), Mat('#4c5468'), Mat('#7a4c34')
GLASS, WINE, CORK, GEL = Mat('#a9ccd2', .4), Mat('#a93350', .5), Mat('#c08a4c'), Mat('#62ac48', .5)
SKIN, HAIR, BLUE, CREAM = Mat('#cc9478', flesh=True), Mat('#b07a3c', .2), Mat('#40709f', .1), Mat('#d9c7a4', .2)
HIDE, CHEEK, BROW = Mat('#5c3a2c'), Mat('#b07a62', flesh=True), Mat('#dcac8e', flesh=True)      # dark leather; skin that turns away; skin that shines
WHITE = Mat('#ffffff', flat=True)
KEEP = ((WHITE, BASE), (SKIN, BASE), (SKIN, SHADE), (GOLD, BASE), (RED, BASE), (LEAF, BASE), (GEL, LIGHT), (GEL, SHADE), (CORK, BASE), (STEEL, LIGHT),
        (STEEL, BASE), (STEEL, SHADE), (STEEL, DEEP), (SKIN, DEEP), (CHEEK, BASE), (BROW, LIGHT), (HIDE, BASE), (HIDE, SHADE), (RED, DEEP))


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
    outline tells the story even as a plain shadow. Every material has its own hand: cloth is calm, plate and face carry the detail."""
    def P(*pts):
        return [(X + q[0], Y + q[1], *q[2:]) for q in pts]

    def put(shape, mat, z, part, bulge=2.5, tone=None, **k):
        """tone: fn(x, y) -> the step itself, for folds, bands and edges one dot wide (laid with `off`, so cleaning leaves them)"""
        if tone:
            k.update(face=(0, -.1, .99), shaded=False, off=lambda x, y: tone(x, y) - BASE)
        k.setdefault('thick', 7)
        k.setdefault('actor', True)
        return f.put(shape, mat, near=near + z, bulge=bulge, part=part, **k)

    def folds(ox, oy, n, turn, calm):
        """cloth: folds start where it hangs and widen toward the hem; a lit ridge, a dark valley, a ridge"""
        def step(x, y):
            u, d = (math.atan2(y + .5 - oy, x + .5 - ox) * n + turn) % 1, math.hypot(x - ox, y - oy)
            return SHADE if d < calm or .46 < u < .64 or u > .9 else BASE if u < .5 else DEEP if d > calm + 8 else SHADE
        return step

    def lames(cx, cy, r):
        """plate: one broad bright mass on top, thin bent bands below it"""
        def step(x, y):
            v = y + .5 - cy - ((x + .5 - cx) / r) ** 2 * 1.8
            return (LIGHT if x < cx + r * .3 else BASE) if v < 0 else DEEP if int(v) % 3 == 0 else BASE if x < cx - r * .1 else SHADE
        return step
    put(blob(P((-10, -58), (10, -58), (20, -47), (30, -37), (37, -25, 0), (29, -21), (32, -11, 0), (20, -10), (14, -5, 0), (4, -13), (-8, -14), (-13, -30))), RED, -4,
        'cape', 2, tone=folds(X + 4, Y - 62, 4.6, .15, 16))

    # the blade, across: a grey edge, a bright line (brighter near the hilt), two tones of the flat, a dark back of two dots
    for k in range(33):
        a, b = X + 23 + round(k / 3.2), Y - 77 - k
        wide = max(1, X + 29 + round(min(k, 22) / 3.2 - max(0, k - 22) * .2) - a)
        row = [SHADE, LIGHT, BASE, SHADE, DEEP, DEEP]
        row = row[:wide - 1] + [DEEP]
        for q, step in enumerate(row):
            f.dots(a + q, b, ['x'], {'x': (WHITE if q == 1 and k < 13 else STEEL, step)})
    put(limb(P((18.6, -76.4, 3), (32, -73, 3)), smooth=False), GOLD, 3, 'guard', 1, thick=3)
    for a, b in ((20, -76), (30, -74)):
        f.dots(X + a, Y + b, ['w'], {'w': (WHITE, BASE)})
    put(limb(P((24.6, -74, 3), (22.4, -61, 3)), smooth=False), HIDE, 2, 'grip', 1, thick=2)
    put(limb(P((10, -55, 8), (20, -54.6, 7), (22.6, -63, 6.4))), STEEL, 2, 'sword arm')
    # legs braced; the weight is on one of them. Leather stays in its dark tones, a little light only where it swells
    for side, pts, foot in (('l', ((-5, -32, 10), (-10.6, -19, 8.4), (-13, -7, 7)), -14), ('r', ((5, -32, 10), (8, -19, 8.4), (8.6, -7, 7)), 9)):
        put(limb(P(*pts)), STEEL, 0, 'leg ' + side)
        kx, ky = X + round(pts[1][0]), Y - 21
        put(ellipse(kx, ky, 5, 5.6), STEEL, 4, 'knee ' + side, 1, tone=lames(kx, ky, 5))
        put(blob(P((foot - 4.4, -9, 0), (foot + 4.4, -9, 0), (foot + 5.4, -4), (foot + 5.6, 0, 0), (foot - 6, 0, 0), (foot - 5.6, -4))), HIDE, 3, 'boot ' + side,
            tone=lambda a, b, fx=X + foot: BASE if a < fx and Y - 7 < b < Y - 3 else DEEP if b == Y - 8 or a > fx + 3 else SHADE)
        f.dots(kx - 4, ky - 4, ['..w.....', '........', '........', '.......w', '.......k', '..l.....'],
               {'w': (WHITE, BASE), 'k': (STEEL, INK), 'l': (STEEL, LIGHT)})
    # a coat over mail, belted: above the belt it lies smooth, below it hangs in folds
    put(blob(P((-10, -58), (-11, -48), (-8.4, -38, 0), (8.4, -38, 0), (11, -48), (10, -58), (0, -60.6))).tube(), STEEL, 2, 'mail', 4)
    skirt = folds(X, Y - 58, 5., .3, 0)
    put(blob(P((-7.6, -58.6, 0), (-9, -47), (-7.6, -38), (-12.6, -25, 0), (-5, -22.6), (0, -25), (6, -22.6), (13, -25.4, 0), (7.8, -38), (9, -47), (7.6, -58.6, 0),
              (0, -55))), BLUE, 4, 'coat', 3,
        tone=lambda x, y: skirt(x, y) if y > Y - 37 else BASE if x < X + 3 - max(0, y - Y + 50) * .5 else SHADE if x < X + 6 else DEEP)
    put(limb(P((-8.4, -38.6, 3.4), (0, -37.4, 3.4), (8.4, -38.6, 3.4))), HIDE, 8, 'belt', 1)
    for a in (-6, -4, 4, 6):                                                 # stitches
        f.dots(X + a, Y - 38, ['s'], {'s': (LEATHER, BASE)})
    put(rect(X - 2, Y - 40, 5, 5), GOLD, 10, 'buckle', 0)
    f.dots(X - 1, Y - 39, ['w..', '.kk', '.k.'], {'w': (WHITE, BASE), 'k': (HIDE, SHADE)})
    for side, cx in (('r', X + 12), ('l', X - 12)):
        put(ellipse(cx, Y - 54, 7, 7), STEEL, 8, 'shoulder ' + side, 2, tone=lames(cx, Y - 55, 7))
    # every single dot here has a name: a glint on the crown, a rivet (bright over dark) at the end of a band, light on a band's edge
    f.dots(X + 6, Y - 60, ['.............',
                           '....w........',
                           '..........s..',
                           '..w....w.....',
                           '.............',
                           '.........s...',
                           '.w.........w.',
                           '.k.........k.',
                           '......l......',
                           '..w.......l..',
                           '..k..........',
                           '.....l...w...',
                           '.........k...'], {'w': (WHITE, BASE), 'k': (STEEL, INK), 'l': (STEEL, LIGHT), 's': (STEEL, SHADE)})

    # Head: an open helmet. The lit triangle of the forehead tells which way it looks; two dark dots of lid, a white and a pupil
    # make an eye, with shade beside it.
    put(blob(P((-7.6, -79), (-8, -69), (-5.6, -62), (0, -59.4), (5.6, -62), (8, -69), (7.6, -79))), SKIN, 5, 'face', 1, fix=SHADE)
    put(blob(P((-10.4, -76, 0), (-10, -82), (-5.4, -87.6), (0, -88.8), (5.4, -87.6), (10, -82), (10.4, -76, 0), (0, -78.4))), STEEL, 9, 'helmet', 4)
    put(blob(P((-10.4, -77, 0), (-7, -77, 0), (-7.4, -67), (-4, -60.4, 0), (-8, -62.4), (-10.4, -67))), STEEL, 9, 'cheek l', 1, thick=2)
    put(blob(P((10.4, -77, 0), (7, -77, 0), (7.4, -67), (4, -60.4, 0), (8, -62.4), (10.4, -67))), STEEL, 9, 'cheek r', 1, thick=2)
    put(limb(P((-10.6, -76, 3), (0, -78.6, 3), (10.6, -76, 3))), GOLD, 11, 'brow', 1)
    f.dots(X - 7, Y - 76, ['.dssssssssssd.',
                           'dsllllllhhhhsd',
                           'dhhllllhhhhhsd',
                           'dkkkllhkkkhhsd',
                           'dhhhllhhhhhhsd',
                           'dskkblskkshhsd',
                           'dswkbbswkshhsd',
                           'hhhbbbhhhhhhss',
                           'hbbbblshhbhhss',
                           '.bbbbdsdhhhss.',
                           '.hbbhhhhhhhss.',
                           '..hdddddhhss..',
                           '..hblbhhhhss..',
                           '...hbbbhhss...',
                           '....hhhsss....'],
           {'l': (BROW, LIGHT), 'b': (SKIN, BASE), 'h': (CHEEK, BASE), 's': (SKIN, SHADE), 'd': (SKIN, DEEP), 'k': (HIDE, INK), 'w': (WHITE, BASE)})
    for a, b, mat in ((-3, -87, 0), (-6, -84, 0), (-7, -81, 0),                              # glints on the crown, in the light
                      (-8, -80, 1), (-3, -82, 1), (2, -82, 1), (7, -80, 1),                  # rivets over the brow
                      (-9, -73, 1), (-9, -67, 1), (8, -73, 1), (8, -67, 1),                  # and on the cheek plates
                      (-6, -78, 0), (4, -78, 0)):                                            # light on the gold
        f.dots(X + a, Y + b, ['w', 'k'] if mat else ['w'], {'w': (WHITE, BASE), 'k': (STEEL, INK)})

    # the plume, as hair: a dark mass, a middle tone on its crown, short bright strands
    strands = {}
    for step, lines in ((SHADE, (((0, -88, 2.6), (3, -93.4, 3.4), (9, -95.6, 3.4), (17, -91, 1)),)),
                        (BASE, (((-.6, -90, 1.6), (1.6, -95, 2), (7, -97.6, 2), (11.6, -97, 1)), ((5.4, -94, 1.2), (12, -94.6, 1.6), (18, -90.4, 1)))),
                        (LIGHT, (((1.4, -95.6, 1), (4.4, -97.4, 1.2), (7.6, -98, 1)),))):
        for line in lines:
            strands.update({q: step for q in limb(P(*line)).px})
    put(blob(P((-3, -87, 0), (-1, -95), (7, -99.6), (15, -97), (21.6, -88, 0), (13, -91), (7, -89.6), (3, -86, 0))), RED, 6, 'plume', 3,
        tone=lambda x, y: strands.get((x, y), DEEP))

    # the fist: a dark row under each finger, one bright dot on its back; the gaps show in the outline
    f.dots(X + 18, Y - 71, ['..oooooo.', '.ossssbdo', '..oddddso', '.ossssbdo', '..oddddso', '.ossssbdo', '..oddddso', '.ossssbo.', '..ooooo..'],
           {'b': (LEATHER, LIGHT), 's': (HIDE, BASE), 'd': (HIDE, DEEP), 'o': (HIDE, INK)})

    # the shield: the nearest thing, bowed, so that one side of it turns from the light
    def bowed(x, y):
        return unit(((x - X + 15) / 12, (y - Y + 44) / 26, .8))
    put(blob(P((-25, -55, 0), (-15, -58), (-5, -55, 0), (-5, -44), (-9, -34), (-15, -27, 0), (-21, -34), (-25, -44))), GOLD, 16, 'shield', 2, face=bowed)
    put(blob(P((-23, -53.4, 0), (-15, -55.6), (-7, -53.4, 0), (-7, -44), (-10.4, -35.4), (-15, -30, 0), (-19.6, -35.4), (-23, -44))),
        lambda x, y: CREAM if (x < X - 15) == (y < Y - 44) else RED, 17, 'shield', 2, face=bowed)
    f.dots(X - 17, Y - 46, ['.ggg.', 'gwggg', 'ggggk', 'gggkk', '.gkk.'], {'g': (GOLD, BASE), 'w': (WHITE, BASE), 'k': (GOLD, SHADE)})      # the boss
    for a, b in ((-24, -53), (-15, -57), (-24, -44), (-20, -35), (-6, -53), (-7, -42)):      # rivets: a bright dot over a dark one
        f.dots(X + a, Y + b, ['w', 'k'], {'w': (WHITE, BASE), 'k': (GOLD, DEEP)})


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
