"""Single subjects in the lit style: people, a creature, items. Copy the function nearest to what you need.

  dot.py paint things.py                all of them, sharing one small set of colours
  dot.py paint things.py draw knight    only one

Each function draws on a Frame around a foot point (x, y), so that the same thing can also stand in a scene (see forge.py).
Everything keeps to two or three tones, the faces too: a face shaded finer than the clothes looks as if it came from a photograph.
"""
import math

from dotlib.lit import (BASE, DAYS, DEEP, INK, LIGHT, SHADE, Frame, Mat, Shape, blob, ellipse, limb, poly, rect)

DAY = DAYS['day']
SKIN, EYE, WHITE = Mat('#d39c7e', flesh=True), Mat('#39455f'), Mat('#ffffff', flat=True)
HAIR, BEARD = Mat('#9a5a34', .2), Mat('#c0702c', .2)
RED, BLUE, LINEN = Mat('#b9443c', .15), Mat('#40709f', .1), Mat('#d6d2c8', .25)
STEEL, GOLD, IRON, HIDE = Mat('#9aa3b4'), Mat('#cda045', .1), Mat('#4c5468'), Mat('#6d4634')
WOOD, LEAF, JELLY, GLASS, WINE = Mat('#a06a45'), Mat('#5f8a3c', .3), Mat('#b4609c', .45), Mat('#a9ccd2', .4), Mat('#a93350', .5)
KEEP = ((SKIN, BASE), (SKIN, SHADE), (SKIN, DEEP), (EYE, INK), (WHITE, BASE), (HAIR, BASE), (HAIR, SHADE), (HAIR, LIGHT), (HAIR, DEEP), (BEARD, LIGHT),
        (STEEL, LIGHT), (STEEL, BASE), (STEEL, SHADE), (STEEL, DEEP), (HIDE, BASE), (HIDE, SHADE), (RED, BASE), (RED, SHADE), (RED, DEEP), (GOLD, BASE))


# ---- tones for each kind of surface ----------------------------------------------------------------------------------------
def folds(ox, oy, n, turn=0., calm=8):
    """cloth: folds start where it hangs, at (ox, oy), and widen toward the hem; a lit ridge, then a dark valley"""
    def step(x, y):
        u, d = (math.atan2(y + .5 - oy, x + .5 - ox) * n + turn) % 1, math.hypot(x - ox, y - oy)
        return SHADE if d < calm else BASE if u < .56 else SHADE if u < .74 or d < calm + 9 else DEEP
    return step


def plate(cx, cy, r, bands=3):
    """armour: one broad bright mass on top, thin bent bands below it"""
    def step(x, y):
        v = y + .5 - cy - ((x + .5 - cx) / r) ** 2 * 1.8
        return (LIGHT if x < cx + r * .3 else BASE) if v < 0 else DEEP if int(v) % bands == 0 else BASE if x < cx else SHADE
    return step


def hide(cx, cy, r):
    """leather: dark tones only, a little light where it swells"""
    return lambda x, y: BASE if math.hypot(x + .5 - cx + r * .3, (y + .5 - cy) * 1.3 + r * .3) < r * .5 else SHADE if x < cx + r * .45 else DEEP


def glints(f, x, y, spots, dark=None):
    """single bright dots that have a name: a reflection, or a rivet when a dark dot lies under it"""
    for a, b in spots:
        f.dots(x + a, y + b, ['w', 'k'] if dark else ['w'], {'w': (WHITE, BASE), 'k': (dark, DEEP)})


# ---- heads and hands are laid by hand --------------------------------------------------------------------------------------
def letters(hair, cloth=RED):
    return {'o': (hair, INK), 'h': (hair, DEEP), 'b': (hair, DEEP), 'm': (hair, SHADE), 'H': (hair, BASE), 'L': (hair, LIGHT),
            's': (SKIN, BASE), 'd': (SKIN, SHADE), 'n': (SKIN, DEEP), 'e': (EYE, INK), 'w': (WHITE, BASE),
            'R': (cloth, BASE), 'r': (cloth, SHADE), 'q': (cloth, DEEP), 'Q': (cloth, INK)}


YOUNG = ['..........hh............',
         '.......hhhHLh.ooo.......',
         '.....hhHHHHLHhHHHoo.....',
         '....hHLLHHHHLHHHHHHoooo.',
         '...hHLHHHHHHHHHHHHHmmo..',
         '..hHLHHHHLLHHHHLHHHmmmo.',
         '..hHHHHHLHHHHHLLHHHmmmo.',
         '.hHHHHHHLHHHHHHLHHHmmmmo',
         '.hHHHmHHHHHmHHHHHHmmmmmo',
         '.hHHmHHHHmHHHHmHHmmmmmo.',
         '.hHmsmHHmssmHHsmHmmmmmo.',
         '.hmsssmHsssssmssmsssmmo.',
         '..hsbbsmssbbbssssssdsmo.',
         '..hssssssssssssssssddo..',
         '..hseesssseeesssssdddo..',
         '..hseewssseeewsssssddo..',
         '..hseewssseeewssssdddo..',
         '..hsssssssssssssssddo...',
         '...hssssssnssssssddo....',
         '...hssnnnnsssssssddo....',
         '....hssssssssssddoo.....',
         '.....hhsssssdddoo.......',
         '.......hhosdddo.........',
         '.........osdddo.........']
BEARDED = ['.........qqqqqqqq.........',
           '.......qqRRRRRRRRQQ.......',
           '.....qqRRRRRRRRRRRRQ......',
           '....qRRRRRRRRRRRRRRrrQ....',
           '...qRRRRRRRRRRRRRRRRrrQ...',
           '...qRRRRRRRRRRRRRRRRrrQ...',
           '..qrrRRRRRRRRRRRRRRRRrrQ..',
           '.QqrrrrrrRRRRRRRRRRrrrrQ..',
           'qRrqrrrrrrrrrrrrrrrrrrrQ..',
           'qrRqhsssssssssssssssssdo..',
           '.qrqmmsssbbbbssssbbbbsdo..',
           '..q.hmssssssssssssssssdo..',
           '....hHHssseeesssseeessdo..',
           '...hHHHHssweessssweessdo..',
           '...hHLHHssweessssweessdo..',
           '...hHLHHssssssssssssssdo..',
           '...hHHLHHHHsHHHHHHHsssdo..',
           '...hHHLHHHHHHHHHHHHHHmmo..',
           '...hHHHLHHHHHnnnnHHHHmmo..',
           '....hHHHLHHLHHHHHHHHmmmo..',
           '....hHHHHHHLHHHHLHHHmmo...',
           '.....hHHHHHHLHHHLHHmmmo...',
           '......hHHHHHHLHHHHmmmo....',
           '.......hhHHHHHLHmmmoo.....',
           '.........hhHHHHmmoo.......',
           '...........hhhhoo.........']
FIST = ['.oooooo.', 'oLsssddo', '.okkkkdo', 'oLsssddo', '.okkkkdo', 'oLsssddo', '..ooooo.']       # a dark row under each finger, light on its back


def fist(f, x, y, mat, near, part, flip=False):
    f.dots(x - 4, y - 3, [r[::-1] if flip else r for r in FIST],
           {'o': (mat, INK), 'L': (mat, LIGHT), 's': (mat, BASE), 'd': (mat, SHADE), 'k': (mat, DEEP)}, near=near, thick=5, part=part)


def sword(f, x, y, near, length=34, lean=-.2, broken=False):
    """across the blade: a grey edge, a bright line (brightest near the hilt), two tones of the flat, a dark back of two dots.
    (x, y): the middle of the guard"""
    for k in range(length):
        left, right = -3 + round(k * lean), 3 + round(k * lean)
        if broken:                                                          # it snapped along a ragged slant
            left += max(0, round((k - length + 6) * .9) + k % 2)
        else:
            right -= max(0, round((k - length + 9) * .7))
        for q, a in enumerate(range(left, right)):
            step = DEEP if a >= right - 1 else (SHADE, LIGHT, BASE, SHADE, DEEP, DEEP)[min(q, 5)]
            f.put(rect(x + a, y - 2 - k, 1, 1), WHITE if q == 1 and k < length * .42 else STEEL, near=near, thick=2, part='blade', fix=step)
            f.meant.add((x + a, y - 2 - k))
    f.dots(x - 7, y - 2, ['.oooooooooooo.', 'oggwgggggggddo', 'oddddddddddddo', '.oooooooooooo.'],
           {'g': (GOLD, BASE), 'd': (GOLD, SHADE), 'o': (GOLD, INK), 'w': (WHITE, BASE)}, near=near + 1, thick=3, part='guard')


# ---- people ----------------------------------------------------------------------------------------------------------------
def person(f, X, Y, near, name):
    """-> (P, put): points measured from the feet (X, Y); surfaces placed relative to the body"""
    def P(*pts):
        return [(X + q[0], Y + q[1], *q[2:]) for q in pts]

    def put(shape, mat, z, part, bulge=2.5, **k):
        k.setdefault('thick', 7)
        return f.put(shape, mat, near=near + z, bulge=bulge, part=(name, part), actor=True, **k)
    return P, put


def knight(f, X, Y, near=40, broken=False):
    """71 dots high. A young knight shows a sword (in forge.py a broken one); the other hand rests on the hip, the cape blows back."""
    P, put = person(f, X, Y, near, 'knight')
    put(blob(P((-6, -47), (8, -47), (17, -38), (25, -26), (34, -17, 0), (27, -13), (28, -5, 0), (17, -6), (10, -2, 0), (1, -6), (-8, -5, 0))), RED, -6, 'cape',
        tone=folds(X, Y - 54, 4.4, .1, 16))
    # legs: the far one forward
    for side, a, z in (('far', -6, -2), ('near', 5, 0)):
        put(limb(P((a * .6, -22, 8), (a, -12, 7.4), (a - .6, -4, 6.4))), STEEL, z, side + ' leg')
        put(ellipse(X + a - .4, Y - 13, 4.4, 4.4), STEEL, z + 3, side + ' knee', 1, tone=plate(X + a - .4, Y - 13, 4.4))
        put(blob(P((a + 3.4, -7, 0), (a - 3.6, -7, 0), (a - 5, -4), (a - 9, -2.6), (a - 9, 0, 0), (a + 4, 0, 0), (a + 4.4, -4))), HIDE, z + 2, side + ' boot',
            tone=hide(X + a - 2, Y - 3, 6))
    # the far arm holds the sword before him
    put(limb(P((-7, -42, 7), (-13, -34, 6.4), (-18, -33, 6))), STEEL, 1, 'far arm')
    hx, hy = X - 20, Y - 34
    f.dots(hx - 2, hy + 3, ['okko', 'osdo', 'okko', 'gggo', 'gddo', '.oo.'], {'o': (HIDE, INK), 'k': (HIDE, DEEP), 's': (HIDE, BASE), 'd': (HIDE, SHADE), 'g': (GOLD, BASE)},
           near=near + 5, thick=3, part='grip')
    sword(f, hx, hy - 6, near + 5, 18 if broken else 33, broken=broken)
    fist(f, hx, hy, HIDE, near + 8, 'far fist')
    # body: a tunic that hangs from the belt, a breastplate over it
    put(blob(P((-7, -30, 0), (7, -30, 0), (9, -24), (11, -16, 0), (5, -14.6), (0, -16), (-6, -14.4), (-11, -16, 0), (-9, -24))), BLUE, 4, 'tunic',
        tone=folds(X + .5, Y - 46, 5.4, .2, 14))
    put(blob(P((-7, -47), (-9.6, -41), (-9, -34), (-7, -28.6, 0), (7, -28.6, 0), (8.6, -35), (8.6, -42), (6, -47))), STEEL, 5, 'breastplate', 3, tone=plate(X - 1, Y - 36, 9, 3))
    put(limb(P((-7.6, -28.6, 3), (0, -27.6, 3), (7.6, -28.6, 3))), HIDE, 8, 'belt', 1)
    f.dots(X - 4, Y - 30, ['gggg', 'gkkd', 'gddd'], {'g': (GOLD, BASE), 'd': (GOLD, SHADE), 'k': (HIDE, INK)})
    # the near arm: hand on the hip, so that the background shows between arm and body
    put(limb(P((9, -42, 7), (16.4, -34, 6.4), (10.4, -27.6, 5.6))), STEEL, 9, 'near arm')
    fist(f, X + 9, Y - 27, HIDE, near + 12, 'near fist', flip=True)
    put(ellipse(X + 9.6, Y - 42, 6.4, 6), STEEL, 12, 'shoulder', 2, tone=plate(X + 9.6, Y - 42.4, 6.4))
    put(ellipse(X - 9, Y - 42.6, 5, 5), STEEL, 7, 'far shoulder', 2, tone=plate(X - 9, Y - 43, 5))
    glints(f, X, Y, ((-5, -44), (-6, -40), (7, -46), (10, -45), (-12, -46), (-9, -16), (2, -16)))      # reflections
    glints(f, X, Y, ((4, -42), (15, -41), (-7, -34), (5, -34), (-6, -11), (5, -11), (-13, -41)), STEEL)      # rivets
    for a in (-7, 2, 5):                                                                              # studs on the belt
        f.dots(X + a, Y - 28, ['g'], {'g': (GOLD, BASE)})
    for a in (-8, 3):                                                                                 # a buckle on each boot
        f.dots(X + a, Y - 5, ['kgk'], {'g': (GOLD, BASE), 'k': (HIDE, DEEP)})
    # a scarf round the neck, then the head
    put(blob(P((-9, -46), (-4, -49.6), (4, -49.6), (9, -46), (5, -42.6), (-4, -42.4))), RED, 13, 'scarf', tone=lambda x, y: BASE if y < Y - 46 and x < X + 4 else SHADE)
    f.dots(X - 12, Y - 71, YOUNG, letters(HAIR), near=near + 14, thick=14, part='head')


def smith(f, X, Y, near=40, glow=None):
    """72 dots high, broad. He lifts the hammer behind his head; the other hand holds the work on the anvil."""
    P, put = person(f, X, Y, near, 'smith')
    for side, a, z in (('far', 7, -2), ('near', -7, 0)):
        put(limb(P((a * .7, -22, 10), (a, -12, 9), (a, -5, 8))), IRON, z, side + ' leg')
        put(blob(P((a - 4, -8, 0), (a + 4, -8, 0), (a + 5, -4.6), (a + 9.4, -3), (a + 9.4, 0, 0), (a - 5, 0, 0), (a - 5, -4))), HIDE, z + 2, side + ' boot',
            tone=hide(X + a + 1, Y - 3.6, 6.6))
    # far arm, reaching to the anvil with tongs
    put(limb(P((9, -42, 9), (17, -36, 8), (24, -33, 6.6))), SKIN, 0, 'far arm', 1)
    f.put(limb(P((27, -33, 2), (40, -30, 2)), smooth=False), IRON, near=near + 1, thick=2, part='tongs', fix=SHADE)
    fist(f, X + 27, Y - 33, SKIN, near + 4, 'far fist', flip=True)
    put(blob(P((-9, -46), (-14, -39), (-12, -28), (-11, -18, 0), (11, -18, 0), (12, -28), (13, -39), (9, -46))).tube(), LINEN, 2, 'shirt', 4,
        tone=lambda x, y: BASE if x < X + 5 else SHADE)
    # the apron: leather, one stiff fold
    put(blob(P((-5, -44, 0), (9, -44, 0), (11, -30), (13, -12, 0), (4, -10), (-7, -11, 0), (-7, -30))), HIDE, 7, 'apron', 3,
        tone=lambda x, y: DEEP if x > X + 9 or y > Y - 27 and x in (X - 3 + (y - Y + 27) // 9, X + 5 + (y - Y + 27) // 7) else BASE if x < X + 4 - (y - Y + 44) * .16 else SHADE)
    f.dots(X - 7, Y - 29, ['kkkkkkkkkkkkkkkkkkk', 'okkkkkkkkkkkkkkkkko'], {'k': (HIDE, DEEP), 'o': (HIDE, INK)})
    f.dots(X - 12, Y - 72, BEARDED, letters(BEARD), near=near + 12, thick=16, part='smith head')
    # the hammer arm, nearest of all
    put(limb(P((-11, -41, 10), (-21, -45, 9), (-20, -55, 7.4))), SKIN, 14, 'arm', 2)
    put(blob(P((-15.6, -46), (-7, -46), (-5.4, -39), (-10, -34.6), (-16, -37.6))), LINEN, 16, 'sleeve', 2, tone=lambda x, y: BASE if x < X - 8 else SHADE)
    f.put(limb(P((-19, -52, 3), (-23, -76, 3)), smooth=False), WOOD, near=near + 15, thick=3, part='haft', fix=lambda x, y: BASE if x < X - 20 - (Y - 55 - y) * .16 else SHADE)
    put(poly(P((-33, -80), (-16, -83), (-15, -74.6), (-32, -71.6))), IRON, 17, 'hammer', 0, tone=lambda x, y: BASE if y < Y - 78 - (x - X + 24) * .17 else SHADE if x < X - 19 else DEEP)
    fist(f, X - 20, Y - 58, SKIN, near + 18, 'fist')
    glints(f, X, Y, ((-30, -78), (-29, -78)))
    for a, b in ((-4, -42), (7, -42), (-6, -26), (9, -26)):                                           # rivets where the straps meet the apron
        f.dots(X + a, Y + b, ['g', 'k'], {'g': (GOLD, BASE), 'k': (HIDE, INK)})
    for a in (-9, 5):
        f.dots(X + a, Y - 6, ['kgk'], {'g': (GOLD, BASE), 'k': (HIDE, DEEP)})


# ---- a creature and items: two or three tones each, and one line round them so that they hold on any ground -----------------------
def sprite(f, near, name):
    def put(shape, mat, z=0, part='', bulge=1., **k):
        k.setdefault('thick', 6)
        return f.put(shape, mat, near=near + z, bulge=bulge, part=(name, part), actor=True, **k)
    return put


def ball(cx, cy, lit, dark):
    """tones of a big round form lit at (cx, cy): BASE within `lit` dots of it, DEEP beyond `dark`"""
    return lambda x, y: BASE if math.hypot(x + .5 - cx, y + .5 - cy) < lit else SHADE if math.hypot(x + .5 - cx, y + .5 - cy) < dark else DEEP


def slime(f, x, y, near=40, tip=True):
    """light goes through it: the lit side is the deeper one, the far lower side glows. The end of a sword is stuck in its head."""
    put = sprite(f, near, 'slime')
    if tip:                                                                 # the lost end of the knight's sword, slanting back
        for k in range(17):
            a = x + 3 + round(k * .3)
            for q in range(6 if k < 13 else 6 - (k - 12) * 2 + k % 2):                # it broke along a ragged slant
                f.put(rect(a + q, y - 24 - k, 1, 1), STEEL, near=near - 3, thick=2, part=('slime', 'tip'), fix=(SHADE, LIGHT, BASE, SHADE, DEEP, DEEP)[q])
                f.meant.add((a + q, y - 24 - k))
    body = blob([(x - 17, y - 5), (x - 14, y - 16), (x - 4, y - 25), (x + 6, y - 24), (x + 14, y - 15), (x + 18, y - 5), (x + 14, y, 0), (x - 14, y, 0)])
    put(body, JELLY, 0, 'body', 3, tone=lambda a, b: LIGHT if math.hypot(a - x + 8, (b - y + 22) * 1.15) > 27 else BASE if math.hypot(a - x + 8, (b - y + 22) * 1.15) > 15 else SHADE)
    f.dots(x - 9, y - 19, ['.www', 'www.', 'ww..', '....', 'w...'], {'w': (WHITE, BASE)})
    f.dots(x - 8, y - 12, ['ee......ee.', 'ewe.....ewe', 'eee.....eee', '.e.......e.', '....e.e....', '.....e.....'], {'e': (EYE, INK), 'w': (WHITE, BASE)})


def apple(f, x, y, near=20):
    put = sprite(f, near, 'apple')
    put(blob([(x, y - 19, 0), (x + 6, y - 21), (x + 12, y - 16), (x + 11.4, y - 8), (x + 5, y - .4), (x, y - 1), (x - 5, y - .4), (x - 11.4, y - 8), (x - 12, y - 16), (x - 6, y - 21)]),
        RED, 0, tone=ball(x - 6, y - 16, 16.5, 22))
    f.dots(x - 4, y - 20, ['kkkkkkkk', '.kkkkkk.', '...kk...'], {'k': (RED, DEEP)})
    f.dots(x - 9, y - 17, ['.ww', 'ww.', 'ww.', '...', 'w..'], {'w': (WHITE, BASE)})
    put(limb([(x, y - 18, 2), (x + 1, y - 22, 2), (x + 3, y - 25, 2.6)]), WOOD, 3, 'stem', fix=SHADE)
    put(blob([(x + 3, y - 23, 0), (x + 7, y - 28), (x + 14, y - 27, 0), (x + 10, y - 22)]), LEAF, 4, 'leaf', tone=lambda a, b: BASE if b < y - 24 else SHADE)


def potion(f, x, y, near=20):
    put = sprite(f, near, 'potion')
    neck, belly = rect(x - 4, y - 29, 8, 10), ellipse(x, y - 11, 12.4, 11.6)
    put(neck | belly, GLASS, 0, tone=lambda a, b: BASE if a < x + 3 else SHADE)
    put(Shape({p: n for p, n in ellipse(x, y - 11, 10.4, 9.6).px.items() if p[1] >= y - 13}), WINE, 1, '', fix=lambda a, b:
        LIGHT if b == y - 13 else DEEP if a < x - 4 and b < y - 6 else BASE if a + b > x + y - 6 else SHADE)
    put(rect(x - 6, y - 30, 12, 3), GLASS, 3, 'lip', tone=lambda a, b: BASE if a < x + 3 else SHADE)
    put(poly([(x - 3, y - 36), (x + 4, y - 36), (x + 3, y - 30), (x - 3, y - 30)]), WOOD, 1, 'cork', tone=lambda a, b: BASE if a < x + 1 else SHADE)
    f.dots(x - 9, y - 18, ['..ww', '.ww.', 'ww..', 'w...', '....', 'w...'], {'w': (WHITE, BASE)})
    f.dots(x + 2, y - 7, ['.w', '..', 'w.'], {'w': (WINE, LIGHT)})                                 # bubbles
    put(limb([(x - 4, y - 23, 2), (x, y - 22, 2), (x + 4, y - 23, 2)]), RED, 4, 'string', fix=SHADE)
    f.dots(x + 4, y - 23, ['.rr', 'r..', 'rr.', '..r'], {'r': (RED, SHADE)})


def mushroom(f, x, y, near=20):
    put = sprite(f, near, 'mushroom')
    put(blob([(x - 4, y - 14, 0), (x + 4, y - 14, 0), (x + 4.6, y - 5), (x + 7, y, 0), (x - 7, y, 0), (x - 4.6, y - 5)]), LINEN, 0, 'stem',
        tone=lambda a, b: SHADE if b < y - 9 or a > x + 1 else BASE)
    put(ellipse(x, y - 12, 12, 3), LINEN, 2, 'gills', tone=lambda a, b: DEEP if (a - x) % 3 == 0 else SHADE)
    put(blob([(x - 16, y - 12, 0), (x - 13, y - 21), (x - 3, y - 28), (x + 6, y - 27), (x + 14, y - 20), (x + 16, y - 12, 0), (x, y - 14)]), RED, 4, 'cap',
        tone=ball(x - 6, y - 20, 17, 22.5))
    for a, b, r in ((-7, -21, 3.2), (4, -24, 2.6), (11, -17, 2.4), (0, -16.6, 1.8), (-13, -14.6, 1.6)):
        put(ellipse(x + a, y + b, r * 1.1, r), LINEN, 6, 'cap', 0, fix=BASE if a < 8 else SHADE)


def chest(f, x, y, near=20):
    put = sprite(f, near, 'chest')
    put(blob([(x - 20, y - 16, 0), (x - 21, y - 28), (x - 16, y - 35), (x + 16, y - 35), (x + 21, y - 28), (x + 20, y - 16, 0)]), WOOD, 0, 'lid',
        tone=lambda a, b: BASE if b < y - 31 else SHADE)
    f.put(blob([(x - 17, y - 16, 0), (x - 18, y - 27), (x - 14, y - 31), (x + 14, y - 31), (x + 18, y - 27), (x + 17, y - 16, 0)]), WINE, near=near + 1, thick=2, part=('chest', 'lid'),
          fix=lambda a, b: INK if b > y - 23 else DEEP)
    heap = blob([(x - 17, y - 15, 0), (x - 12, y - 20), (x - 2, y - 24), (x + 8, y - 21), (x + 17, y - 15, 0)])
    put(heap, GOLD, 3, 'gold', tone=lambda a, b: SHADE if (a + b * 2) % 7 < 2 or a > x + 9 else BASE)
    for a, b in ((-9, -19), (-1, -22), (6, -19)):                                                  # coins on top, each with its own edge
        f.dots(x + a - 2, y + b - 1, ['.ggg.', 'gwggd', '.ddd.'], {'g': (GOLD, LIGHT), 'd': (GOLD, DEEP), 'w': (WHITE, BASE)})
    put(poly([(x + 9, y - 21), (x + 12, y - 25), (x + 16, y - 24), (x + 16, y - 19), (x + 12, y - 17)]), BLUE, 5, 'gem', tone=lambda a, b: LIGHT if a + b < x + y - 11 else BASE if a < x + 14 else SHADE)
    put(rect(x - 21, y - 16, 42, 16), WOOD, 7, 'box', tone=lambda a, b: DEEP if (b - y) in (-6, -11) else BASE if a < x + 11 + (b - y) * .5 else SHADE)
    put(rect(x - 21, y - 17, 42, 3), GOLD, 8, 'rim', tone=lambda a, b: BASE if a < x + 8 else SHADE)
    for a in (-21, 16):
        put(rect(x + a, y - 17, 5, 17), IRON, 9, ('band', a), tone=lambda p, q, a=a: BASE if p < x + a + 2 else SHADE)
        glints(f, x + a, y, ((1, -14), (1, -4)), IRON)
    f.dots(x - 4, y - 17, ['oggggggo', 'ogwgggdo', 'oggkkgdo', 'oggkkgdo', 'odgkkddo', '.oddddo.', '..oooo..'],
           {'g': (GOLD, BASE), 'd': (GOLD, SHADE), 'o': (GOLD, INK), 'k': (IRON, INK), 'w': (WHITE, BASE)}, near=near + 11, thick=2, part='lock')


SIZES = {'knight': (knight, 80, 80, 36, 77), 'smith': (smith, 88, 90, 40, 87), 'slime': (slime, 44, 46, 20, 44), 'apple': (apple, 32, 34, 14, 32),
         'potion': (potion, 32, 42, 15, 40), 'mushroom': (mushroom, 40, 34, 19, 32), 'chest': (chest, 48, 42, 24, 40)}


def draw(only=None):
    out = {}
    for name, (thing, w, h, x, y) in SIZES.items():
        if only in (None, name):
            out[name] = f = Frame(w, h, DAY)
            thing(f, x, y)
    return out
