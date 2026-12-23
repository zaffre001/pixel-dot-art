"""A forge at the foot of a hill: the reference picture of the lit style (dotlib/lit.py).

Light in one sentence: a warm afternoon sun stands on the left in front of the picture, the blue sky fills the shade, and the
furnace adds its own orange light under the roof.
Planes, far to near: sky and clouds | mountains, a castle on its crag | pines | forge, people, rocks | grass in the corner.
Story: a young knight has broken his sword, the smith is hammering out a new one, and the slime has followed him all the way
with the lost end still stuck in its head.

  dot.py paint forge.py                   the picture (320 x 180)
  dot.py paint forge.py draw golden       the same picture before sunset: only the light is changed
  dot.py paint forge.py draw night        the same forge at night: a weak moon, the furnace, a lantern
  dot.py paint forge.py sprites           its people and things on their own, transparent, in the same colours
"""
import math
import random

import things
from dotlib.lit import (BASE, DAYS, DEEP, INK, LIGHT, SHADE, UP, Frame, Lamp, Mat, Shape, blob, boards, courses, ellipse, flecks,
                        limb, noise, palette_of, poly, rect, rgb, streaks, tiles, unit)
from things import (BEARD, BLUE, EYE, GOLD, HAIR, HIDE, IRON, JELLY, LEAF, LINEN, RED, SKIN, STEEL, WHITE, WOOD, knight, slime, smith)

W, H = 320, 180

# ---- light and materials: one light of the hour, one local colour for each material (a mid-tone, as it looks without light) ----
STONE, ROCK, EARTH, GRASS, SHINGLE = Mat('#a39a90'), Mat('#8f8c96'), Mat('#b4946c'), Mat('#7d9a42', .2), Mat('#9c5f4a')
PINE, WALL, CLOUD = Mat('#4c7a4e', .2), Mat('#cfc3ae'), Mat('#dcdad6', .2)
FIRE = [Mat(c, flat=True) for c in ('#d9481e', '#ff8a2a', '#ffc04a', '#fff0b8')]               # they shine, so they are what they are
STAR = Mat('#c9d8f4', flat=True)

# the sky shows the light itself, so it belongs to the hour: from the top down
AIR = {'day': ('#4a8fcb', '#66a7d8', '#86bfe2', '#abd4e6', '#d3e6e4'),
       'night': ('#101a40', '#162350', '#1f2f62', '#2b3f74', '#3c5488'),
       'golden': ('#6f7fb4', '#9a8fb8', '#cb9fae', '#eeb596', '#fbd29a')}
ACCENTS = ((SKIN, BASE), (SKIN, SHADE), (SKIN, DEEP), (EYE, INK), (WHITE, BASE), (HAIR, BASE), (HAIR, SHADE), (HAIR, LIGHT), (BEARD, BASE), (BEARD, LIGHT),
           (RED, BASE), (RED, SHADE), (RED, DEEP), (BLUE, BASE), (STEEL, LIGHT), (STEEL, BASE), (STEEL, SHADE), (STEEL, DEEP), (HIDE, BASE), (HIDE, SHADE),
           (STONE, BASE), (STONE, SHADE), (BLUE.at(.24), BASE), (GOLD, BASE), (JELLY, BASE), (JELLY, SHADE), (JELLY, LIGHT), (LINEN, BASE), (LINEN, SHADE), (LINEN, DEEP), (LINEN, INK))

# ---- textures: each follows what the thing is built of
MASONRY, HEARTH = courses(13, 7, .22, .8, 3), courses(11, 6, .3, 1, 5)
SHINGLES, BEAM, PLANKS, BARK, WORN = tiles(8, 6, .22, 2), streaks(12, .3, 'x', 3), boards(5, 60, 'y', .3, 5), streaks(7, .22, 'y', 2), flecks(.04, 6)

GROUND, FAR = 128, -400                         # the row where the ground begins behind everything


def ground(x, y):
    """how near the ground is at this row"""
    return (y - GROUND) * 1.2


# ---- far planes ----------------------------------------------------------------------------------------------------------
def sky(f, colors, night=False):
    bands = [Mat(c, flat=True) for c in colors]

    def tone(x, y):
        e = y + 2.2 * math.sin(x * .045 + 1) + 1.4 * math.sin(x * .11)
        return bands[0 if e < 14 else 1 if e < 32 else 2 if e < 50 else 3 if e < 68 else 4]
    f.put(rect(0, 0, W, 132), tone, near=FAR * 3, fix=BASE)
    if night:
        for x, y in ((199, 12), (213, 30), (226, 8), (241, 20), (262, 6), (279, 15), (296, 9), (311, 24), (205, 47), (303, 40)):
            f.dots(x, y, ['s'], {'s': (STAR, BASE)})
    cloud(f, [(196, 62, 10), (207, 54, 13), (220, 59, 10), (229, 65, 7)], 70)
    cloud(f, [(286, 22, 7), (296, 17, 9), (307, 21, 7), (314, 24, 5)], 26)


def cloud(f, balls, base):
    """a heap of unequal balls on a flat base; its form comes from their common height"""
    h = {}
    for cx, cy, r in balls:
        for x in range(int(cx - r), int(cx + r) + 1):
            for y in range(int(cy - r), min(base, int(cy + r) + 1)):
                q = r * r - (x + .5 - cx) ** 2 - (y + .5 - cy) ** 2
                if q > 0:
                    h[x, y] = max(h.get((x, y), 0), math.sqrt(q))
    for _ in range(2):                                                        # the balls melt into each other
        h = {(x, y): sum(h.get((x + a, y + b), v) for a in (-2, 0, 2) for b in (-2, 0, 2)) / 9 for (x, y), v in h.items()}
    f.put({(x, y): unit(((h.get((x - 1, y), v) - h.get((x + 1, y), v)) / 2, (h.get((x, y - 1), v) - h.get((x, y + 1), v)) / 2, 1))
           for (x, y), v in h.items()}, CLOUD, near=FAR * 2, shaded=False)


def ridge(f, pts, mat, near, lit):
    """a far mountain: two tones only, the lit slope left of a crooked spine under each peak"""
    line = [(x, y) for x, y in pts]
    top = {}
    for (xa, ya), (xb, yb) in zip(line, line[1:]):
        for x in range(xa, xb):
            top[x] = ya + (yb - ya) * (x - xa) / (xb - xa) + 1.2 * math.sin(x * .9)
    peaks = [q for p, q, r in zip(line, line[1:], line[2:]) if q[1] < p[1] and q[1] < r[1]]
    dips = [q for p, q, r in zip(line, line[1:], line[2:]) if q[1] > p[1] and q[1] > r[1]]

    def tone(x, y):
        px, py = peaks[min(len(peaks) - 1, sum(x > a - (y - b) * .7 + 1.5 * math.sin(y * .7) for a, b in dips if a > peaks[0][0]))]      # each foot lies before the next one's
        spine = px + (y - py) * .18 + 2.5 * math.sin(y * .5)
        return BASE if x < spine and (y - top.get(x, y)) < lit + 5 * math.sin(x * .4) else SHADE
    f.put({(x, y) for x in top for y in range(int(top[x]), 132)}, mat, near=near, fix=tone)


def castle(f, x, y, night=False):
    """on its crag; two tones and two-dot windows are enough so far away"""
    crag, wall, roof, dark = ROCK.at(.34), WALL.at(.24), BLUE.at(.24), IRON.at(.4)
    f.put(blob([(x - 26, y + 34, 0), (x - 20, y + 12), (x - 17, y, 0), (x + 19, y, 0), (x + 23, y + 14), (x + 32, y + 34, 0)]), crag, near=FAR + 30,
          fix=lambda a, b: BASE if a < x - 4 + (b - y) * .3 + 3 * math.sin(b * .7) else SHADE)
    for a, b, w, h in ((-14, 0, 30, 9), (-15, 0, 8, 15), (-3, -4, 9, 22), (9, 0, 7, 17)):
        f.put(rect(x + a, y + b - h, w, h), wall, near=FAR + 31, fix=lambda p, q, a=a, w=w: BASE if p < x + a + w * .6 else SHADE)
        if w < 12:
            f.put(poly([(x + a - 1, y + b - h), (x + a + w / 2, y + b - h - w * 1.2), (x + a + w + 1, y + b - h)]), roof, near=FAR + 32,
                  fix=lambda p, q, a=a, w=w: BASE if p < x + a + w * .5 else SHADE)
            f.put(rect(x + a + w // 2, y + b - h + 3, 1, 2), FIRE[2] if night else dark, near=FAR + 32, fix=SHADE)
    for a in range(-5, 9, 3):
        f.put(rect(x + a, y - 10, 2, 1), wall, near=FAR + 31, fix=BASE)
    f.put(rect(x + 1, y - 42, 1, 6), dark, near=FAR + 32, fix=SHADE)
    f.put(poly([(x + 2, y - 42), (x + 9, y - 40.6), (x + 2, y - 38)]), RED.at(.15), near=FAR + 32, fix=BASE)


def pines(f, rnd):
    """a wood in two rows; each tree is three hanging skirts, lit on the left"""
    for row, (base, size, air) in enumerate(((116, 25, .3), (127, 32, .12))):
        x = 178 + row * 7
        while x < W + 12:
            h = size * (.75 + rnd.random() * .45)
            m = PINE.at(air)
            for k in range(3):
                t, b, w = base - h * (1 - k * .27), base - h * (.5 - k * .25), h * (.17 + k * .075)
                px = {(a, c) for a in range(int(x - w), int(x + w) + 1) for c in range(int(t), int(b) + 2)
                      if abs(a + .5 - x) < w * (c - t + .5) / (b - t) and c < b + 1.4 * math.sin(a * 1.7)}
                f.put(px, m, near=FAR + 60 + row * 20 + k, thick=2, fix=lambda a, c, x=x, t=t, b=b: DEEP if c < t + 1.5 and k else BASE if a < x - 1 and c > t + 2 else SHADE)
            x += h * (.3 + rnd.random() * .22)


# ---- play plane ----------------------------------------------------------------------------------------------------------
def yard(f):
    """trodden earth; the grass keeps to the far side and the corners, in clumps"""
    def turf(x, y):
        edge = 135 + 3 * math.sin(x * .06) + 1.6 * math.sin(x * .29) if x > 176 else 0
        return y < edge or (x - 330) ** 2 / 46 ** 2 + (y - 186) ** 2 / 30 ** 2 < 1 + .08 * math.sin(x * .8)
    f.put({(x, y): UP for x in range(W) for y in range(GROUND, H)}, lambda x, y: GRASS if turf(x, y) else EARTH, near=ground, part='floor',
          texture=lambda x, y: (0, (x // 9, y // 4)) if turf(x, y) else WORN(x, y))
    f.floors.add('floor')
    for i in range(46):                                                    # tufts: two blades each, along the edge of the grass
        x = 180 + (i * 37) % 138
        y = 136 + round(3 * math.sin(x * .06)) + i % 3
        f.put(limb([(x, y, 1.6), (x - 1, y - 3, 1)]), GRASS, near=ground(x, y) + 1, thick=0, fix=LIGHT if i % 3 else BASE)
    for x, y, w in ((196, 150, 5), (252, 171, 6), (186, 172, 4), (60, 171, 6), (120, 174, 5), (262, 150, 4), (24, 164, 5)):      # pebbles: light above, dark below
        f.put(rect(x, y, w, 1), ROCK, near=ground(x, y) + 1, thick=0, fix=LIGHT)
        f.put(rect(x, y + 1, w, 1), ROCK, near=ground(x, y) + 1, thick=0, fix=DEEP)


def shed(f, night=False):
    f.put(rect(0, 28, 176, 102), STONE, near=-34, thick=4, texture=MASONRY, fix=lambda x, y: DEEP if y < 46 else SHADE)      # no sun gets in here, only the fire
    # the furnace: a stone body, a hood that narrows into the chimney, a mouth full of fire
    f.put(poly([(12, 74), (22, 46), (24, 20), (50, 20), (52, 46), (62, 74)]), STONE, near=-12, thick=16, part='hood', texture=HEARTH,
          face=lambda x, y: (0, -.3, .95) if x < 50 else (.7, -.1, .7), fix=lambda x, y: SHADE if x < 50 - (74 - y) * .1 else DEEP)
    f.put(rect(9, 73, 56, 4), STONE, near=-6, thick=12, face=lambda x, y: UP if y < 74 else (0, .2, .97), fix=SHADE)
    f.put(rect(12, 77, 50, 62), STONE, near=-10, thick=20, part='hearth', texture=HEARTH, fix=SHADE)
    mouth = blob([(20, 122, 0), (20, 98), (37, 86), (54, 98), (54, 122, 0)])
    f.put(blob([(16, 124, 0), (16, 97), (37, 82), (58, 97), (58, 124, 0)]), ROCK, near=-8, thick=3,
          off=lambda x, y: -1 if int(math.degrees(math.atan2(y - 104, x - 37)) // 20) % 2 else 0)
    f.put(mouth, IRON, near=-16, thick=2, fix=INK)
    for k, (h, w) in enumerate(((26, 15), (20, 12), (13, 8.4), (7, 5))):                       # flames: tongues of unequal height
        f.put(blob([(37 - w, 121, 0), (37 - w * .9, 121 - h * .45), (37 - w * .55, 121 - h * .8, 0), (37 - w * .25, 121 - h * .5), (37 + w * .15, 121 - h, 0),
                    (37 + w * .5, 121 - h * .45), (37 + w * .8, 121 - h * .7, 0), (37 + w, 121, 0)]), FIRE[k], near=-14 + k, thick=0, fix=BASE)
    f.put(rect(17, 121, 40, 4), IRON, near=-6, thick=5)
    f.lamps.append(Lamp(37, 108, 16, (1.7, .74, .20) if night else (1.0, .40, .10), 150 if night else 105, halo=0, free=20, hood=-1.3))
    # tools on a rail, no two alike
    f.put(rect(82, 62, 76, 3), WOOD, near=-29, thick=4, texture=BEAM)
    for x, kind in ((88, 'tongs'), (101, 'hammer'), (114, 'shoe'), (127, 'saw'), (141, 'hammer2'), (151, 'tongs')):
        if kind == 'tongs':
            for d in (-1, 1):
                f.put(limb([(x, 65, 1.6), (x + d, 74, 1.6), (x - d * 2, 88, 1.6)]), IRON, near=-27, thick=2)
        elif kind == 'shoe':
            f.put(limb([(x - 3, 77, 2.4), (x - 4, 71, 2.4), (x, 67, 2.4), (x + 4, 71, 2.4), (x + 3, 77, 2.4)]), STEEL, near=-27, thick=2)
        elif kind == 'saw':
            f.put(poly([(x - 2, 66), (x + 3, 66), (x + 2, 90), (x - 1, 90)]), STEEL, near=-27, thick=2)
        else:
            f.put(rect(x, 66, 2, 20), WOOD, near=-28, thick=2)
            f.put(rect(x - 4, 80 if kind == 'hammer' else 83, 10, 6), IRON, near=-26, thick=3)
    f.put(rect(82, 104, 60, 3), WOOD, near=-20, thick=8, face=lambda x, y: UP if y < 105 else (0, 0, 1))                        # a bench with odds and ends
    f.dots(121, 95, ['...lllllll....', '...ssssssd....', '...ssssssd....', 'lllllll.llllll', 'ssssssd.sssssd', 'ssssssd.sssssd', 'ssssssd.sssssd', 'ssssssd.sssssd', 'ddddddd.dddddd'],     # ingots
           {'l': (STEEL, BASE), 's': (STEEL, SHADE), 'd': (STEEL, DEEP)}, near=-17, thick=3)
    f.put(rect(86, 107, 3, 24), WOOD, near=-22, thick=3)
    f.put(rect(136, 107, 3, 24), WOOD, near=-22, thick=3)


def roof(f, night=False):
    """shingles over the open front; the posts carry a beam"""
    for x in (2, 168):
        f.put(rect(x, 34, 8, 104), WOOD, near=14, thick=8, texture=BARK, face=lambda a, b, x=x: (-.3, 0, .95) if a < x + 5 else (.86, 0, .5), part=('post', x))
        f.put(rect(x - 2, 136, 12, 5), STONE, near=16, thick=10, face=lambda a, b: UP if b < 137 else (0, 0, 1))
    f.put(rect(0, 32, 184, 7), WOOD, near=18, thick=8, texture=BEAM, part='beam')
    f.put(poly([(0, 0), (164, 0), (192, 31), (0, 31)]), SHINGLE, near=lambda x, y: y * .9 - 4, thick=6, face=unit((0, -.66, .75)), part='roof', texture=SHINGLES)
    f.put(rect(0, 30, 193, 3), WOOD, near=26, thick=5, part='roof', off=lambda x, y: -1 if y == 32 else 0)
    # a sign and a lantern under the eave
    f.put(rect(181, 38, 1, 8), IRON, near=20, thick=1)
    f.put(rect(174, 45, 17, 15), WOOD, near=20, thick=2, off=lambda x, y: -1 if x in (174, 190) or y in (45, 59) else 0)
    f.dots(177, 49, ['kkkkkkkkkk.', '..kkkkkkkkk', '....kkkk...', '....kkkk...', '...kkkkkk..', '..kkkkkkkk.'], {'k': (IRON, SHADE)})
    x, y = 152, 50
    f.put(rect(x, 39, 1, 8), IRON, near=22, thick=1, fix=INK)
    f.put(poly([(x - 4, y), (x - 2, y - 4), (x + 3, y - 4), (x + 5, y)]), IRON, near=24, thick=3, fix=INK)
    f.put(rect(x - 3, y, 7, 8), FIRE[2] if night else GOLD, near=23, thick=3, fix=lambda a, b: BASE if night or a < x + 1 else SHADE)
    f.put(rect(x - 4, y + 8, 9, 2), IRON, near=24, thick=3, fix=INK)
    f.put(rect(x, y, 1, 8), IRON, near=24, thick=1, fix=INK)
    if night:
        f.dots(x - 1, y + 3, ['ww', 'ww'], {'w': (FIRE[3], BASE)})
        f.lamps.append(Lamp(x + 1, y + 4, 88, (1.35, .86, .42), 185, halo=11, free=30, hood=-.12))


def anvil(f, x, y, near=40, hot=True):
    """(x, y): the ground under the middle of the stump"""
    f.put(blob([(x - 12, y - 14, 0), (x + 12, y - 14, 0), (x + 13, y - 2), (x + 10, y, 0), (x - 10, y, 0), (x - 13, y - 2)]).tube(), WOOD, near=near, thick=14, bulge=6, texture=BARK,
          part=('anvil', 'stump'))
    f.put(ellipse(x, y - 14, 12, 3), WOOD, near=near + 3, thick=4, face=UP, part=('anvil', 'stump'))
    f.put(rect(x - 13, y - 8, 26, 2), IRON, near=near + 6.6, thick=1, part=('anvil', 'hoop'), face=lambda a, b: unit(((a - x) / 13, 0, .7)))
    iron = blob([(x - 14, y - 33, 0), (x + 13, y - 33, 0), (x + 23, y - 31, 0), (x + 13, y - 26), (x + 6, y - 23), (x + 6, y - 19), (x + 10, y - 14, 0), (x - 10, y - 14, 0),
                 (x - 6, y - 19), (x - 6, y - 23), (x - 11, y - 27)])
    f.put(iron, STEEL, near=near + 6, thick=8, bulge=2, actor=True, part=('anvil', 'iron'),
          tone=lambda a, b: LIGHT if b < y - 31 else BASE if b < y - 28 and a < x + 8 else DEEP if y - 25 < b < y - 18 and a > x + 1 or b > y - 16 else SHADE)
    if hot:                                                                 # the new blade: hottest in the middle, where it is struck
        for a in range(-9, 22):
            k = 3 if 1 < a < 10 else 2 if -3 < a < 15 else 1 if a < 19 else 0
            for b, m in ((-36, FIRE[k]), (-35, FIRE[max(0, k - 1)]), (-34, FIRE[max(0, k - 2)])):
                if a < 20 or b == -36 or a < 21 and b == -35:
                    f.put(rect(x + a, y + b, 1, 1), m, near=near + 8, thick=1, part=('anvil', 'blade'), fix=BASE)
                    f.meant.add((x + a, y + b))


def sparks(f, x, y):
    """they fly off the blow in arcs: long near it, single dots at the end"""
    for a, b, rows in ((5, -5, ['.w', 'w.']), (9, -9, ['.y', 'y.']), (-6, -6, ['w.', '.w']), (-9, -12, ['y']), (13, -4, ['yy']), (15, -13, ['o']), (2, -11, ['w', 'y']),
                       (19, -8, ['o']), (-3, -17, ['o']), (22, -2, ['oo']), (8, -16, ['y'])):
        f.dots(x + a, y + b, rows, {'w': (FIRE[3], BASE), 'y': (FIRE[2], BASE), 'o': (FIRE[1], BASE)})


def barrel(f, x, y, near):
    """staves and two hoops; swords wait in it"""
    for k, (a, high, cloth) in enumerate(((-5, 15, BLUE), (4, 11, RED))):
        ex, ey, part = x + a, y - 26 - high, ('waiting', k)
        for q, step in enumerate((SHADE, LIGHT, BASE, DEEP)):
            f.dots(ex - 2 + q, ey, ['s'] * (high + 1), {'s': (STEEL, step)}, near=near + 1, thick=2, part=part)
        f.dots(ex - 5, ey - 9, ['....oo....', '...oggo...', '....cc....', '....kc....', '....cc....', '....kc....', 'oooooooooo', 'oggggggddo', 'oooooooooo'],
               {'o': (GOLD, INK), 'g': (GOLD, BASE), 'd': (GOLD, SHADE), 'c': (cloth, BASE), 'k': (cloth, DEEP)}, near=near + 2, thick=2, part=part)
    body = blob([(x - 10, y - 26, 0), (x + 10, y - 26, 0), (x + 13, y - 13), (x + 10, y, 0), (x - 10, y, 0), (x - 13, y - 13)]).tube()
    f.put(body, WOOD, near=near, thick=14, bulge=7, part=('barrel', 0), off=lambda a, b: -1 if (a - x + 13) % 5 == 0 else 0)
    for b in (-22, -7):
        f.put(body & rect(x - 14, y + b, 28, 3), IRON, near=near + .6, thick=1, bulge=7, part=('barrel', b))
    f.put(ellipse(x, y - 26, 10, 2.2), WOOD, near=near + 5, thick=1, part=('barrel', 0), fix=DEEP)


def rock(f, pts, near, top, dents, turn):
    """three planes: a lit top, a front, a side in shade that begins at x = turn; a dent is a bright dot over a dark one"""
    shape = Shape(blob(pts).px)
    f.put(shape, ROCK, near=near, thick=10, bulge=2, part=('rock', near), actor=True,
          face=lambda x, y: UP if y < top(x) else (-.35, -.05, .93) if x < turn(y) else (.85, .1, .5), least=6)
    for x, y, w in dents:
        f.dots(x, y, ['l' * w, 'd' * w], {'l': (ROCK, BASE if x > turn(y) else LIGHT), 'd': (ROCK, DEEP)})


def rocks(f):
    rock(f, [(262, 170, 0), (264, 156), (270, 148), (281, 144), (305, 143), (317, 149), (324, 160), (324, 172, 0)], 42,
         lambda x: 149.4 + 1.4 * math.sin(x * .35) - (x - 262) * .01, ((272, 157, 3), (284, 163, 2), (281, 154, 2), (301, 160, 3), (312, 156, 2)), lambda y: 293 + (y - 146) * .35 + 1.5 * math.sin(y * .9))
    rock(f, [(250, 175, 0), (251, 167), (257, 163), (266, 163), (273, 168), (274, 175, 0)], 47,
         lambda x: 166.6 + math.sin(x * .5), ((257, 169, 2), (268, 171, 2)), lambda y: 264 + (y - 164) * .4)


# ---- near plane ----------------------------------------------------------------------------------------------------------
def near_grass(f):
    """blades close to the eye: quiet tones, in the corners, out of the action"""
    for x0, n, lean, high in ((-3, 17, .5, 26), (300, 14, -.45, 22)):
        for i in range(n):
            x, h = x0 + i * 2.3, high * (.45 + .55 * noise(i, x0, 4)) * (1 - i / n * .6 if x0 < 0 else .4 + i / n * .6)
            f.put(limb([(x, 184, 4), (x + lean * h * .3, 182 - h * .6, 3), (x + lean * h, 180 - h, 1)]), LEAF, near=200, thick=0, fix=INK if i % 3 == 0 else DEEP if i % 3 == 1 else SHADE)


# ---- the pictures -----------------------------------------------------------------------------------------------------------
def draw(hour='day'):
    f, rnd = Frame(W, H, DAYS[hour]), random.Random(4)
    night = hour == 'night'
    sky(f, AIR[hour], night)
    ridge(f, [(168, 96), (186, 74), (204, 92), (224, 70), (240, 84), (262, 62), (292, 88), (308, 72), (324, 92)], STEEL.at(.55), FAR + 10, 26)
    castle(f, 276, 78, night)
    f.put({(x, y) for x in range(168, W) for y in range(int(104 - 6 * math.sin((x - 180) * .03) - 1.5 * math.sin(x * .31)), 132)}, GRASS.at(.3), near=FAR + 40, fix=BASE)
    pines(f, rnd)
    yard(f)
    shed(f, night)
    roof(f, night)
    anvil(f, 139, 163)
    smith(f, 97, 161, 36)
    sparks(f, 145, 126)
    barrel(f, 191, 151, 24)
    rocks(f)
    slime(f, 296, 148, 46)
    knight(f, 236, 166, 45, broken=True)
    near_grass(f)
    if night:
        f.lamps.append(Lamp(145, 122, 60, (.9, .42, .14), 46, halo=0, free=14))
    return f


def palette(hour='day'):
    """the few colours that this light really makes in the picture; the picture and every sprite snap to them"""
    f, day = draw(hour), DAYS[hour]
    skin = [c for lamp in f.lamps[1:2] for m in (SKIN, BEARD, STEEL) for c in lamp.tones(day, m)[:3]]                  # what the lantern shows
    return palette_of([f.render()], keep=[day.tone(*a) for a in ACCENTS] + list(AIR[hour]) + skin + [rgb(m.color) for m in FIRE])


def sprites(hour='day'):
    """the same surfaces on empty ground: a style is only a style if its things hold on their own"""
    out, day = {}, DAYS[hour]
    for name, w, h, thing in (('knight', 80, 76, lambda f: knight(f, 36, 73, broken=True)), ('smith', 88, 90, lambda f: smith(f, 40, 87)),
                              ('slime', 44, 46, lambda f: slime(f, 20, 44)), ('anvil', 48, 42, lambda f: anvil(f, 18, 40)), ('barrel', 32, 56, lambda f: barrel(f, 15, 54, 20))):
        out[name] = Frame(w, h, day)
        thing(out[name])
    return out
