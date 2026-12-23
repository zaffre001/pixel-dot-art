"""A street by the sea: the reference picture of the lit style (dotlib/lit.py).

Light in one sentence: a warm afternoon sun stands on the left in front of the houses, and the blue sky fills the shade.
Planes, far to near: sky and clouds | sea and a pale hill town | wall, shop, stairs, people | broad leaves in the corner.
Story: a girl walks into the wind holding her hat, two oranges have jumped out of her basket, the cat has seen it.

  dot.py paint street.py                   the picture (320 x 180)
  dot.py paint street.py draw golden       the same picture before sunset: only the light is changed
  dot.py paint street.py draw night        the same street by lamplight: a weak moon, a bulb over the fruit, a lantern on the wall
  dot.py paint street.py sprites           its people and things on their own, transparent, in the same colours
"""
import math
import random

from dotlib.lit import (BASE, DAYS, DEEP, INK, LIGHT, SHADE, UP, Frame, Lamp, Mat, Shape, blob, boards, courses, curve, ellipse, flecks,
                        limb, noise, palette_of, poly, rect, rgb, streaks, unit)

W, H = 320, 180

# ---- light and materials ----------------------------------------------------------------------------------------------------
# Only two things are chosen: the light of the hour, and one local colour for each material (a mid-tone, as it looks without
# light). Every tone in the picture is made by the first falling on the second.
WALL, STONE, STONE2 = Mat('#d2c4aa'), Mat('#c0a888'), Mat('#b08e72')
OCHRE, ROOF, WOOD, IRON = Mat('#c9984f'), Mat('#b8654c'), Mat('#a06a45'), Mat('#4c5468')
BLUE, MINT, CLOUD = Mat('#40709f', .1), Mat('#76ab93', .25), Mat('#dcdad6', .2)
LINEN = Mat('#d6d2c8', .25)
LEAF, PINK, RED = Mat('#5f8a3c', .3), Mat('#c2557c', .3), Mat('#b9443c', .15)
ORANGE, STRAW = Mat('#d17c2a', .3), Mat('#ceac58', .2)
SKIN, HAIR, CAT = Mat('#cc9478', flesh=True), Mat('#8c4a30', .2), Mat('#454a68')

# sky and sea show the light itself, so they belong to the hour: sky from the top down, sea from the horizon to the glints
AIR = {'day': (('#4a8fcb', '#66a7d8', '#86bfe2', '#abd4e6', '#d3e6e4'), ('#3e7fb4', '#4a93bf', '#62abc6', '#7fbecb', '#cfe6e0')),
       'night': (('#101a40', '#162350', '#1f2f62', '#2b3f74', '#3c5488'), ('#132650', '#18305e', '#1f3b6c', '#294a7c', '#8fa8d8')),
       'golden': (('#6f7fb4', '#9a8fb8', '#cb9fae', '#eeb596', '#fbd29a'), ('#77789f', '#8f84a4', '#ad92a3', '#cda49d', '#ffdc9f'))}
ACCENTS = ((STRAW, BASE), (STRAW, LIGHT), (RED, BASE), (RED, SHADE), (SKIN, BASE), (SKIN, SHADE), (SKIN, DEEP),
           (ORANGE, BASE), (ORANGE, SHADE), (PINK, BASE), (HAIR, BASE), (HAIR, SHADE), (HAIR, INK), (LINEN, BASE), (LINEN, SHADE),
           (WALL, LIGHT), (WALL, BASE))

# ---- textures: each follows what the thing is built of
PLASTER, OLD_PLASTER, STEP_WALL = courses(15, 6, .12, .16, 1), courses(14, 6, .30, .26, 4), courses(16, 6, .14, .14, 8)
PLANKS, DOOR, CLAY, WORN = boards(4, 22, 'x', .3, 2), boards(4, 90, 'y', .35, 5), streaks(5, .3, 'x', 3), flecks(.04, 6)
FLAME, PANE, STAR = (Mat(c, flat=True) for c in ('#fff0b8', '#ffc868', '#c9d8f4'))      # they shine, so they are what they are

SKYLINE, GROUND = 84, 132                       # the horizon; the row where the ground meets the walls
FAR = -400


def ground(x, y):
    """how near the ground is at this row"""
    return (y - GROUND) * 1.25


def area(x0, y0, x1, y1, face=(0, 0, 1)):
    return {(x, y): face for x in range(x0, x1) for y in range(y0, y1)}


# ---- far planes ----------------------------------------------------------------------------------------------------------
def sky(f, colors, night=False):
    bands = [Mat(c, flat=True) for c in colors]

    def tone(x, y):
        e = y + 2.2 * math.sin(x * .045 + 1) + 1.4 * math.sin(x * .11)
        return bands[0 if e < 16 else 1 if e < 36 else 2 if e < 56 else 3 if e < 74 else 4]
    f.put(area(0, 0, W, 92), tone, near=FAR * 3, fix=BASE)
    if night:
        for x, y in ((124, 6), (141, 13), (158, 5), (171, 19), (186, 9), (201, 4), (224, 5), (131, 39), (226, 40), (163, 28)):
            f.dots(x, y, ['s'], {'s': (STAR, BASE)})
    cloud(f, [(150, 66, 9), (163, 58, 14), (180, 46, 19), (200, 53, 16), (216, 61, 12), (229, 67, 8), (190, 62, 14), (172, 66, 10)], 74)
    cloud(f, [(118, 24, 6), (127, 20, 8), (137, 23, 6)], 27)


def cloud(f, balls, base):
    """a heap of unequal balls on a flat base; its form comes from their common height"""
    h = {}
    for cx, cy, r in balls:
        for x in range(int(cx - r), int(cx + r) + 1):
            for y in range(int(cy - r), min(base, int(cy + r) + 1)):
                q = r * r - (x + .5 - cx) ** 2 - (y + .5 - cy) ** 2
                if q > 0:
                    h[x, y] = max(h.get((x, y), 0), math.sqrt(q))
    f.put({(x, y): unit(((h.get((x - 1, y), v) - h.get((x + 1, y), v)) / 2, (h.get((x, y - 1), v) - h.get((x, y + 1), v)) / 2, 1))
           for (x, y), v in h.items()}, CLOUD, near=FAR * 2, shaded=False)


def sea(f, colors):
    bands = [Mat(c, flat=True) for c in colors]

    def tone(x, y):
        d = y - SKYLINE
        k = 1 if d < 3 else 2 if d < 11 else 3
        w = max(3, d)
        glint = (x * .9 + 7 * math.sin(y * 2.3)) % (w * 3.1) < w * .9 and y % 3 == 1
        return bands[min(4, k + glint)]
    f.put(area(118, SKYLINE, 240, 134), tone, near=FAR, fix=BASE)
    for x, y, s, hull in ((130, 95, 1.0, RED), (147, 87.4, .55, BLUE)):
        f.put(poly([(x, y), (x, y - 9 * s), (x - 6 * s, y - s)]), WALL, near=FAR + 1, fix=BASE)
        f.put(poly([(x + 1.2, y), (x + 1.2, y - 7 * s), (x + 5 * s, y - s)]), WALL, near=FAR + 1, fix=SHADE)
        f.put(poly([(x - 5 * s, y + .4), (x + 5 * s, y + .4), (x + 3 * s, y + 2.6 * s), (x - 3 * s, y + 2.6 * s)]), hull, near=FAR + 1, fix=BASE)


def town(f, rnd, night=False):
    leaf, wall, roof, dark = LEAF.at(.34), WALL.at(.26), ROOF.at(.28), IRON.at(.42)

    def hill(x):
        return 101 - 40 * max(0, min(1, (x - 168) / 62)) ** .8 - 1.6 * math.sin(x * .5) - 1.2 * math.sin(x * .23)
    f.put({(x, y) for x in range(166, 240) for y in range(int(hill(x)), 118)}, leaf, near=FAR + 20,
          fix=lambda x, y: BASE if y - hill(x) < 3 + 2 * math.sin(x * .7) else SHADE)
    homes = []
    for row in range(5):
        y, x = 74 + row * 8.6, 238 - rnd.random() * 6
        while x > 176 - row * 3 + (4 - row) * 9:
            w, h = rnd.choice((8, 9, 11, 13)), rnd.choice((8, 9, 11))
            if hill(x - w) < y - 1:
                homes.append((round(x - w), round(y), w, h))
            x -= w + rnd.choice((0, 1, 2, 5))
    for x, y, w, h in homes:                    # front, side in shade, two slopes of roof, two-dot windows
        f.put(rect(x, y - h, w - 3, h + 4), wall, near=FAR + 22, fix=BASE)
        f.put(rect(x + w - 3, y - h, 3, h + 4), wall, near=FAR + 22, fix=SHADE)
        f.put(poly([(x - 1, y - h + 1), (x + 1.5, y - h - 3), (x + w - 2, y - h - 3), (x + w - 1.6, y - h + 1)]), roof, near=FAR + 23, fix=BASE)
        f.put(poly([(x + w - 2.4, y - h + 1), (x + w - 2, y - h - 3), (x + w + .6, y - h + 1)]), roof, near=FAR + 23, fix=SHADE)
        for k in range(x + 1, x + w - 4, 3):
            f.put(rect(k, y - h + 3, 1, 2), PANE if night and noise(k, y) < .45 else dark, near=FAR + 23, fix=SHADE)
    f.put(rect(214, 47, 6, 26), wall, near=FAR + 22, fix=BASE)
    f.put(rect(220, 47, 2, 26), wall, near=FAR + 22, fix=SHADE)
    f.put(rect(213, 52, 10, 1), wall, near=FAR + 22, fix=SHADE)
    f.put(rect(216, 48, 2, 3), PANE if night else dark, near=FAR + 22, fix=SHADE)
    f.put(blob([(213, 47, 0), (214, 42), (218, 39), (222, 42), (223, 47, 0)]), BLUE.at(.26), near=FAR + 23,
          fix=lambda x, y: BASE if x < 219 else SHADE)


# ---- play plane ----------------------------------------------------------------------------------------------------------
def paving(f):
    rows = (GROUND, 135, 139, 144, 150.4, 158, 167, 178, 192)     # courses open toward the viewer

    def slab(x, y):
        j = next(k for k in range(8) if y < rows[k + 1])
        size = 9 + j * 3.4
        u = (x - 160) / size + (j % 2) * .5 + .13 * math.sin(j * 5)
        return j, math.floor(u), y < rows[j] + 1 or (u % 1) * size < 1
    f.put(area(0, GROUND, W, H, UP), lambda x, y: STONE2 if slab(x, y)[2] is False and noise(slab(x, y)[1], slab(x, y)[0]) < .3 else STONE,
          near=ground, part='floor', off=lambda x, y: -1 if slab(x, y)[2] else 0, texture=lambda x, y: (WORN(x, y)[0], slab(x, y)[:2]))
    f.floors.add('floor')


def parapet(f):
    f.put(rect(118, 112, 118, 22), WALL, near=5, thick=9, off=-1, part='parapet')
    for y, widths in ((113, (13, 20, 14, 22, 16, 21, 14)), (120, (21, 15, 20, 13, 23, 15, 12)), (127, (11, 19, 22, 14, 20, 17, 17))):
        x = 118
        for w in widths:
            f.put(rect(x, y, w - 1, 7 if y == 127 else 6), STONE if noise(x, y + 6) < .3 else WALL, near=5, thick=9, part='parapet', texture=WORN)
            x += w
    f.put(rect(116, 109, 122, 4), STONE, near=8, thick=9, face=lambda x, y: UP if y < 112 else (0, 0, 1))


def bare_stones(f, spots, near=-.5, part=None):
    """plaster is lost stone by stone, never as a round stain"""
    for x, y, w in spots:
        f.put(rect(x, y, w, 4), STONE, near=near, thick=1, part=part)


def left_house(f, night=False):
    f.put(rect(0, 0, 108, 133), WALL, thick=30, texture=PLASTER)
    f.put(poly([(108, 0), (120, 0), (120, 134), (108, 134)]), WALL, near=lambda x, y: -(x - 108) * 1.5, face=(.8, 0, .6), thick=30, texture=PLASTER)
    bare_stones(f, ((2, 96, 9), (2, 101, 6), (98, 116, 9), (94, 121, 7), (99, 126, 9), (101, 70, 7), (98, 75, 6)))
    f.put(rect(0, 126, 108, 7), BLUE, near=1.5, thick=2, off=lambda x, y: -1 if y == 126 else 0)
    for x, y, w, h in ((30, 2, 15, 22), (78, 2, 15, 22)):
        f.put(rect(x - 1, y - 1, w + 2, h + 2), WALL, near=2.5, thick=3)
        f.put(rect(x, y, w, h), PANE if night and x < 60 else IRON, near=-6, thick=2, fix=lambda a, b, y=y, h=h: DEEP if b - y < h * .5 else SHADE)
        if night and x < 60:                                                # someone is at home: light leaves by the window
            f.lamps.append(Lamp(x + w / 2, y + h * .6, 9, (1.0, .56, .22), 30, halo=0, free=12))
        f.put(rect(x + w // 2, y, 1, h), BLUE, near=-1, thick=1)
        f.put(rect(x, y + h // 2, w, 1), BLUE, near=-1, thick=1)
        for a in (x - w * .62 - 1, x + w + 1):
            f.put(rect(round(a), y - 1, round(w * .62), h + 2), BLUE, near=5, thick=3, off=lambda p, q, y=y: -1 if (q - y) % 3 == 2 else 0)
        f.put(rect(x - 3, y + h + 1, w + 6, 2), STONE, near=6, thick=4)


def shop(f, rnd, night=False):
    f.put(rect(10, 58, 76, 75), IRON, near=-26, thick=4, fix=lambda x, y: DEEP if y < 84 else SHADE)
    f.put(rect(8, 56, 3, 77), WOOD, near=2, thick=3)
    f.put(rect(85, 56, 3, 77), WOOD, near=2, thick=3)
    for y in (82, 97):
        f.put(rect(13, y, 70, 2), WOOD, near=-18, fix=SHADE)
        x = 15
        while x < 78:
            w, h, m = rnd.choice((4, 5, 6)), rnd.choice((6, 8, 10)), rnd.choice((ORANGE, MINT, RED, STRAW, BLUE, PINK))
            f.put(blob([(x, y, 0), (x - .3, y - h + 2), (x + w / 2, y - h), (x + w + .3, y - h + 2), (x + w, y, 0)]), m, near=-16, thick=3,
                  fix=lambda a, b, x=x, w=w: SHADE if a < x + w * .55 else DEEP)
            x += w + rnd.choice((1, 2, 3))
    keeper(f, 49, 125)
    f.put(rect(64, 58, 1, 11), IRON, near=22, thick=1, fix=DEEP)              # a bulb under a tin shade, over the fruit
    f.put(poly([(60, 72), (62, 68), (67, 68), (69, 72)]), ROOF, near=23, thick=1, fix=SHADE)
    f.put(rect(63, 72, 3, 2), FLAME if night else LINEN, near=22, thick=1, fix=SHADE)
    if night:
        f.lamps.append(Lamp(64.5, 74, 52, (1.4, .98, .58), 185, halo=7, free=10, hood=.08))
    awning(f, 8, 88, 38, 56, 1.35)
    f.put(rect(6, 36, 84, 2), WOOD, near=4, thick=3)
    crate(f, rnd, 13, 134, 24, 13, (ORANGE,), 3.2)
    crate(f, rnd, 38, 134, 22, 13, (STRAW,), 3.)
    crate(f, rnd, 61, 134, 23, 13, (RED, RED, LEAF), 3.)
    crate(f, rnd, 24, 150, 27, 12, (LEAF,), 3.8)


def awning(f, x0, x1, y0, y1, slope):
    """a sloping sheet in eleven stripes that widen downward, and a scalloped edge"""
    lean, mid = .22, (x0 + x1) / 2

    def stripe(x, y):
        u = (x + .5 - mid) / ((x1 - x0) / 2 + (y - y0) * lean)
        return MINT if int((u + 1) * 5.5) % 2 == 0 else LINEN
    top = unit((0, -.62, .79))
    f.put({(x, y): top for y in range(y0, y1) for x in range(x0 - 6, x1 + 7) if x0 - (y - y0) * lean <= x < x1 + (y - y0) * lean},
          stripe, near=lambda x, y: (y - y0) * slope + 5, thick=3, part='awning')
    a = x0 - (y1 - y0) * lean
    w = (x1 + (y1 - y0) * lean - a) / 11
    for i in range(11):
        cx = a + w * (i + .5)
        f.put({(x, y): (0, 0, 1) for x in range(int(a), int(a + w * 11) + 1) for y in range(y1, y1 + 6) if a + w * i <= x + .5 < a + w * (i + 1)
               and (y - y1 < 3 or ((x + .5 - cx) / (w / 2)) ** 2 + ((y - y1 - 2.5) / 3) ** 2 < 1)},
              LINEN if i % 2 else MINT, near=(y1 - y0) * slope + 5, thick=3, part='awning')


def crate(f, rnd, x, y, w, h, fruit, r, near=26):
    """boards in front, fruit heaped behind the edge, no two alike"""
    f.put(rect(x, y - h, w, h), WOOD, near=near, thick=20, off=lambda a, b: -1 if (y - b) % 4 == 0 or a in (x, x + w - 1) else 0,
          texture=lambda a, b: (max(-1, PLANKS(a - x, b - y)[0]) if (y - b) % 4 else 0, (x, (y - b) // 4)))
    top = y - h
    f.put(poly([(x, top), (x + 2, top - 7), (x + w - 2, top - 7), (x + w, top)]), WOOD, near=lambda a, b: near - (top - b) * 1.2, thick=6, fix=DEEP)
    n = int((w - 2) / (r * 1.9))
    for j in range(2):
        for i in range(n - j):                                # each fruit lies on its own shade, or the heap turns to stripes
            cx = x + w / 2 + (i - (n - j - 1) / 2) * (w - 2 * r - 1) / (n - 1) + rnd.random() * .6
            cy = top - 5.4 + (1 - j) * -2.2 + j * 2.4 - (1.6 if j == 0 and 0 < i < n - 1 else 0) + rnd.random() * .8
            m, z = rnd.choice(fruit), near - 2 + j * 2.4
            f.put(ellipse(cx + .3, cy + .3, r + .9, r + .8), m, near=z - 1, thick=1, fix=DEEP)
            f.put(ellipse(cx, cy, r, r), m, near=z, thick=2, bulge=r)
            if fruit[0] is not LEAF and rnd.random() < .4:
                f.put(rect(round(cx) - 1, round(cy - r), 2, 1), LEAF, near=near + 4, thick=1, fix=SHADE)
    f.put(rect(x + w // 2 - 3, y - 7, 6, 4), WALL, near=near + 1.5, thick=1)
    f.put(rect(x + w // 2 - 2, y - 6, 4, 1), IRON, near=near + 2, thick=1, fix=SHADE)


def right_house(f, night=False):
    f.put(poly([(228, 0), (236, 0), (236, 133), (228, 129)]), OCHRE, near=lambda x, y: -(236 - x) * 1.4, face=(-.8, 0, .6), thick=30, texture=OLD_PLASTER)
    f.put(rect(236, 0, 84, 133), OCHRE, thick=30, texture=OLD_PLASTER)
    bare_stones(f, ((237, 104, 10), (237, 109, 7), (238, 60, 8), (238, 65, 11), (309, 74, 11), (312, 79, 8), (237, 22, 7)))
    for i in range(15):
        f.put(ellipse(226 + i * 7, 3.4, 3.8, 3.6), ROOF, near=10, thick=9, bulge=2)
    f.put(rect(228, 0, 92, 3), ROOF, near=8)
    f.put(blob([(270, 96, 0), (270, 62), (281, 51), (292, 62), (292, 96, 0)]), STONE, near=2.5, thick=3)
    f.put(blob([(273, 96, 0), (273, 63), (281, 55), (289, 63), (289, 96, 0)]), BLUE, near=-5, thick=2,
          off=lambda x, y: -1 if (x - 273) % 4 == 3 or y in (72, 73) else 0, texture=lambda x, y: (max(-1, DOOR(x - 274, y)[0]), None))
    f.put(rect(285, 80, 2, 2), STRAW, near=-3, thick=1)
    f.put(rect(251, 41, 2, 12), IRON, near=2, thick=2)                                      # lantern
    f.put(limb([(252, 42, 1.6), (259, 40, 1.6), (262, 44, 1.6)]), IRON, near=8, thick=2)
    f.put(poly([(258, 48), (260, 44), (264, 44), (266, 48)]), IRON, near=12, thick=4)
    f.put(poly([(258.6, 48), (265.4, 48), (264, 57), (260, 57)]), FLAME if night else STRAW, near=11, thick=4)
    f.put(rect(260, 57, 4, 2), IRON, near=12, thick=4)
    f.put(rect(261, 48, 1, 9), IRON, near=12, thick=1)
    if night:
        f.lamps.append(Lamp(262, 53, 22, reach=130, halo=12, free=10))


def stairs(f, rnd):
    n = 8
    steps = [(236 + i * 7, round(132 - i * 4.7)) for i in range(n + 1)]
    flank = {(x, y) for i, (sx, sy) in enumerate(steps) for x in range(sx, sx + 7 if i < n else W) for y in range(sy, 151)}
    f.put(flank, WALL, near=26, thick=28, part='flank', texture=STEP_WALL)
    for i, (x, y) in enumerate(steps):                       # treads jut out, so each throws its own short shade
        f.put(rect(x - 1, y - 1, 8 if i < n else W - x, 3), STONE, near=32, face=lambda a, b, y=y: UP if b < y + 1 else (0, 0, 1), part=('tread', i))
    bare_stones(f, ((243, 139, 12), (256, 139, 9), (249, 134, 10), (300, 112, 11), (306, 117, 14), (296, 117, 9), (283, 132, 10)), 25.6, 'flank')
    f.put(rect(236, 144, 84, 7), BLUE, near=26.5, thick=2, off=lambda x, y: -1 if y == 144 else 0)
    f.put(blob([(299, 151, 0), (299, 134), (307, 126), (315, 134), (315, 151, 0)]), IRON, near=10, thick=2, fix=lambda x, y: DEEP if y < 140 else SHADE)
    f.put(rect(302, 143, 9, 8), WOOD, near=22, thick=6, off=lambda x, y: -1 if y in (145, 149) else 0, texture=CLAY)
    for i in range(9):
        x, y = round(240 + i * 6.5), round(131 - i * 4.5)
        f.put(rect(x, y - 17, 1, 17), IRON, near=28, thick=2)
    f.put(limb([(239, 114, 2), (292, 78, 2)], smooth=False), IRON, near=29, thick=2)
    f.put(rect(292, 78, 28, 2), IRON, near=29, thick=2)
    for x in range(296, 320, 5):
        f.put(rect(x, 78, 1, 17), IRON, near=28, thick=2)
    pot(f, rnd, 255, 121, 4, PINK, 24)
    pot(f, rnd, 276, 106, 4, STRAW, 24)
    pot(f, rnd, 231, 150, 6, PINK, 22, 1.4)
    pot(f, rnd, 101, 141, 6, RED, 12, 1.3)


def pot(f, rnd, x, y, r, flower, near, full=1.):
    """a clay pot; leaves as a dark mass, clumps over their own shade, lit crowns, flowers last"""
    f.put(blob([(x - r, y - r * 1.5, 0), (x + r, y - r * 1.5, 0), (x + r * .72, y, 0), (x - r * .72, y, 0)]).tube(), ROOF, near=near, thick=r * 2, bulge=r, texture=CLAY)
    f.put(rect(round(x - r - 1), round(y - r * 1.5 - 1), round(2 * r + 2), 2), ROOF, near=near + r + 1, thick=3)
    cy = y - r * 2.6
    f.put(ellipse(x, cy, r * 1.7, r * 1.45), LEAF, near=near, thick=r * 2, fix=DEEP)

    def around(k):
        a, d = rnd.random() * 6.283, math.sqrt(rnd.random()) * k * r
        return x + d * math.cos(a), cy - r * .3 + d * .8 * math.sin(a)
    for i in range(int(15 * full)):
        px, py = around(1.5)
        f.put(limb([(px, py, 2.6), (px + (px - x) * .25, py + 1.8, 1)]), LEAF, near=near + 4 + i * .2, thick=2,
              fix=SHADE if py > cy + r * .35 or px > x + r * .8 else LIGHT if py < cy - r * .7 else BASE)
    for _ in range(int(6 * full)):
        px, py = map(round, around(1.4))
        f.put(rect(px, py, 2, 2), flower, near=near + 9, thick=1, fix=BASE if px < x + r * .5 else SHADE)


def laundry(f):
    line = curve([(108, 24), (140, 33), (175, 36), (206, 33), (236, 22)], closed=False)
    f.put(limb([(x, y, 1) for x, y in line[::4]]), IRON, near=10, thick=1, fix=SHADE)

    def rope(x):
        return min(line, key=lambda p: abs(p[0] - x))[1]
    for x, w, h, mat, sway, shirt in ((117, 17, 24, LINEN, 5, 0), (138, 17, 17, BLUE, 4, 1), (160, 9, 13, STRAW, 3, 0), (174, 13, 19, PINK, 5, 0),
                                      (192, 17, 16, MINT, 4, 1), (214, 10, 15, LINEN, 3, 0)):
        px = {}
        for a in range(w):
            for b in range(h):
                if shirt and b > 7 and (a < 4 or a >= w - 4):
                    continue
                t = b / h
                sx, sy = x + a + sway * t * t + 1.5 * math.sin(b * .22 + a * .15), rope(x + a) + b + 1.2 * math.sin(a * .55) * t
                n = unit((math.cos((a + b * .45) * 6.283 / 8.5) * .9 - .1, -.15, .8))        # broad folds that run with the wind
                for q in (int(sx), int(sx + .5)):
                    px[q, int(sy)] = n
        f.put(px, mat, near=12, thick=2)
        for q in (x + 1, x + w - 2):
            f.put(rect(q, round(rope(q)) - 2, 1, 4), WOOD, near=14, thick=1)


def vine(f, rnd, balls, near, flower):
    mass = Shape()
    for x, y, r in balls:
        mass = mass | ellipse(x, y, r, r * .9)
    f.put(mass, LEAF, near=near, thick=6, fix=DEEP)
    items = []
    for x, y, r in balls:
        for _ in range(int(r * r * .42)):
            a, d = rnd.random() * 6.283, math.sqrt(rnd.random()) * r * 1.02
            items.append((y + d * .9 * math.sin(a), x + d * math.cos(a), (d * math.sin(a) + .6 * d * math.cos(a)) / r))
    for py, px, side in sorted(items, key=lambda t: -t[0]):
        k = LIGHT if side < -.45 else BASE if side < .25 else SHADE
        if noise(int(px / 7), int(py / 6), 3) < .5:                                          # flowers keep together
            f.put(blob([(px - 1.8, py - .6), (px, py - 1.6), (px + 1.8, py - .4), (px + .4, py + 1.4)]), flower, near=near + 3, thick=1, fix=k)
        else:
            f.put(limb([(px, py, 2.6), (px + .8, py + 3, 1)]), LEAF, near=near + 2, thick=1, fix=k)


# ---- actors: a body doing something; far limbs first -----------------------------------------------------------------------
def body(f, X, Y, near, name, thick=9, actor=True):
    """-> (P, put): points given from the feet (X, Y), and surfaces placed relative to the body"""
    def P(*pts):
        return [(X + q[0], Y + q[1], *q[2:]) for q in pts]

    def put(shape, mat, z, part, bulge=2.5, **k):
        k.setdefault('thick', thick)
        return f.put(shape, mat, near=near + z, bulge=bulge, part=(name, part), actor=actor, **k)
    return P, put


def girl(f, X, Y, near=46):
    """80 dots high. Walks into the wind, one hand on her hat, a basket of oranges on the other arm."""
    P, put = body(f, X, Y, near, 'girl')
    put(limb(P((4, -64, 8), (12, -60, 7), (19, -62, 6), (27, -57, 4), (33, -59, 1))), HAIR, -4, 'tail')
    put(limb(P((4, -61, 5), (11, -55, 5), (18, -55, 3.4), (23, -50, 1))), HAIR, -5, 'tail2')
    put(limb(P((8, -61.5, 5.4), (10, -58, 5.4))), RED, -2, 'tie', 1)
    # the far leg reaches forward, the near leg pushes off
    put(limb(P((-2, -30, 7), (-8, -18, 6), (-12, -5, 4.4))), SKIN, -6, 'far leg')
    put(blob(P((-10.6, -7, 0), (-14.6, -6.4), (-21, -2.8), (-21, 0, 0), (-10, 0, 0), (-9.4, -3))), WOOD, -5, 'far shoe')
    put(limb(P((3, -30, 7.4), (6, -18, 6.4), (13, -8, 4.6))), SKIN, 0, 'leg')
    put(blob(P((11, -9.6, 0), (15.6, -10), (16.6, -6), (11, -1.6), (7, 0, 0), (4.4, 0, 0), (6, -3))), WOOD, 1, 'shoe')

    def folds(x, y):
        """folds fan out from the waist: a broad lit face, then a narrow one that turns away"""
        t = (2.05 - math.atan2(y + .5 - (Y - 58), x + .5 - X)) / 1.75
        return unit(((-.8 if t * 5.2 % 1 < .66 else 1.2) + .5 * t, -.2, .8))
    skirt = blob(P((-5, -43, 0), (-9.4, -34), (-14, -21), (-13, -16.6, 0), (-6, -14.4), (2, -15.6), (9, -15), (16, -19), (27, -27, 0), (21, -35),
                   (11, -41), (5, -43.4, 0)))
    put(skirt, RED, 3, 'skirt', 3, face=folds, least=14)
    put(skirt - blob(P((-5, -45, 0), (-9, -34), (-13, -21), (-12, -19, 0), (-6, -17), (2, -18.2), (9, -17.8), (15, -21.4), (24, -28, 0), (20, -36),
                       (11, -44), (5, -46, 0))), LINEN, 3.4, 'skirt', 3, face=folds)
    put(blob(P((-7, -57), (-7.6, -50), (-5.4, -43, 0), (5.4, -43, 0), (5.6, -50), (4.6, -57), (-1, -58.6))).tube(), BLUE, 1, 'body', 4)
    put(limb(P((-5.4, -43.4, 3), (0, -42.4, 3), (5.4, -43.6, 3))), LINEN, 6, 'sash', 1)
    put(poly(P((4, -44), (9, -47), (13, -44), (8, -42))), LINEN, 6, 'bow', 1)
    put(poly(P((4, -43), (13, -40), (11, -36.6), (4, -41))), LINEN, 6, 'bow', 1)
    put(limb(P((-2, -56, 5), (-2.6, -61, 5))), SKIN, 0, 'neck', 1)
    put(ellipse(X + .4, Y - 66.4, 7.6, 8), HAIR, 0, 'hair', 3)
    put(blob(P((-10.6, -72), (-11, -67), (-11.4, -64.6), (-10, -61), (-6, -58.4), (-2, -59.4), (1.4, -63), (2, -72))), SKIN, 5, 'face', 1,
        face=lambda x, y: (0, -.1, .98) if x < X - .5 else (.6, .3, .7))
    put(limb(P((1.6, -72, 4), (2.6, -66, 4), (1, -61, 1))), HAIR, 7, 'lock', 1)
    put(limb(P((-6, -55, 6), (-11, -48, 5.4))), BLUE, -2, 'far sleeve')
    for i, (a, b) in enumerate(((-20, -49), (-15.6, -51), (-11, -50), (-17.8, -47.6), (-13, -47.4), (-8.8, -47.6))):
        put(ellipse(X + a + .3, Y + b + .3, 3.7, 3.6), ORANGE, 6.8 + i * .5, ('shade', i), 0, thick=1, fix=DEEP)
        put(ellipse(X + a, Y + b, 2.9, 2.8), ORANGE, 7 + i * .5, ('orange', i), .5, thick=1)
    put(blob(P((-23.4, -46, 0), (-22, -39.6), (-18, -36.6), (-11, -36.6), (-7, -39.4), (-5.4, -46, 0))).tube(), WOOD, 9, 'basket', 3, thick=3,
        off=lambda x, y: -1 if (x + (y // 2) * 2) % 4 < 1 or y % 3 == 0 else 0)
    put(limb(P((-24, -46.4, 2.6), (-14.6, -45, 2.6), (-5, -46.4, 2.6))), WOOD, 13, 'rim', 1, thick=2)
    put(blob(P((-13.4, -38.6), (-9.4, -40), (-7, -38), (-8, -35), (-12.6, -34.8))), SKIN, 14, 'far hand', 1, thick=3)
    # the hat shades the upper half of the face
    put(ellipse(X - 3, Y - 72, 15.6, 3.9, -9), STRAW, 8.4, 'brim', 1,
        face=lambda x, y: unit((-.1, -.7, .7)) if y < Y - 70.4 - (x - X + 3) * .16 else (0, .75, .65))
    put(blob(P((-10.6, -73.4, 0), (-10, -79), (-5, -82.4), (1.4, -81.6), (5, -77), (5.2, -75, 0), (-2, -72.4))), STRAW, 9, 'crown', 4)
    put(limb(P((-10.4, -74.6, 3), (-3, -73.4, 3), (5, -76.2, 3))), RED, 13, 'band', 1)
    put(limb(P((3, -55, 7), (9.6, -58.6, 6.6))), BLUE, 14, 'sleeve')
    put(limb(P((9.8, -59, 5), (13, -64.6, 4.6), (9.4, -72, 4.2))), SKIN, 16, 'arm', 2)
    put(blob(P((6, -75.4), (9.6, -76), (12, -73), (10.4, -70.4), (6.6, -71.4))), SKIN, 18, 'hand', 1)
    f.dots(X - 10, Y - 67, ['k....kk', 'k....kk', 'k....kk'], {'k': (HAIR, INK)})
    f.dots(X - 8, Y - 62, ['..m', 'mm.'], {'m': (SKIN, DEEP)})


def keeper(f, X, Y, near=6):
    """the greengrocer waves from behind his crates"""
    P, put = body(f, X, Y, near, 'keeper', thick=6)
    put(blob(P((-9, 0, 0), (-9.4, -12), (-5, -18), (5, -18), (9.4, -12), (9, 0, 0))), LINEN, 0, 'body', 3)
    put(blob(P((-5, 0, 0), (-5, -13, 0), (5, -13, 0), (5.6, 0, 0))), MINT, 3, 'apron', 1)
    put(limb(P((8, -14, 6), (14, -20, 5.4), (14, -26, 5))), LINEN, 2, 'sleeve')
    put(ellipse(X + 14, Y - 31, 3.2, 3.6), SKIN, 3, 'hand')
    put(ellipse(X, Y - 25, 7, 7.6), SKIN, 3, 'head', 2)
    put(blob(P((-7.6, -26), (-7, -32), (0, -34.4), (7, -32), (7.6, -25, 0), (5.4, -29), (-5, -29.6))), HAIR, 5, 'hair', 1, off=-1)
    f.dots(X - 4, Y - 27, ['kk...kk', 'kk...kk'], {'k': (HAIR, INK)})
    f.dots(X - 4, Y - 24, ['k..k..k', 'kkkkkkk', '..mmm..'], {'k': (HAIR, INK), 'm': (SKIN, DEEP)})


def cat(f, X, Y, near=14):
    P, put = body(f, X, Y, near, 'cat', thick=6, actor=False)
    put(limb(P((7, -2, 3.6), (12, 0, 3.4), (13.4, 6, 3), (11.6, 12, 2.8), (14, 16, 2))), CAT, 1, 'tail', 2)
    put(blob(P((-5.6, 0, 0), (-5.4, -6), (-4, -13), (1, -15), (7, -9), (10.4, -3), (9.6, 0, 0))), CAT, 0, 'body', 4)
    put(limb(P((-3.4, -9, 4.6), (-4.6, -1.6, 3.6))), CAT, 3, 'leg', 2)
    put(blob(P((-11.6, -17), (-11.4, -24.6, 0), (-8.2, -21.6), (-4, -21.6), (-.8, -24.8, 0), (-.4, -17), (-3, -12.8), (-9.4, -12.8))), CAT, 4, 'head', 3,
        face=lambda x, y: (0, 0, 1) if x < X - 3 else (.8, .2, .5))
    f.dots(X - 10, Y - 18, ['yy..yy', 'yk..yk'], {'y': (STRAW, BASE), 'k': (CAT, INK)})
    f.dots(X - 8, Y - 15, ['pp'], {'p': (RED, BASE)})


def orange(f, x, y, up=0, r=3.9, near=None):
    """up: how high it has jumped; its shade stays on the ground"""
    f.overhead.append(ellipse(x + 3 + up * .8, y, r * 1.2, 1.4))
    f.put(ellipse(x, y - r - up, r, r), ORANGE, near=ground(x, y) + 2 if near is None else near, thick=6, bulge=r)
    f.dots(x - 1, y - r * 2 - up, ['ll'], {'l': (LEAF, SHADE)})


def gull(f, x, y, s=1.):
    f.put(limb([(x - 6 * s, y - 2 * s, 1.2), (x - 2 * s, y - 2.4 * s, 2), (x, y, 2.4), (x + 3 * s, y - 3 * s, 2), (x + 8 * s, y - 3 * s, 1.2)]),
          CLOUD, near=-300, fix=BASE)
    f.put(rect(round(x - 1), round(y + 1), 3, 1), CLOUD, near=-300, fix=SHADE)


# ---- near plane, and things outside the picture ------------------------------------------------------------------------------
def near_leaves(f):
    """broad leaves close to the eye: three quiet tones, in a corner, out of the action"""
    for x, y, a, size, w, k in ((-4, 176, -1.25, 34, 6, INK), (0, 184, -.75, 46, 7, INK), (10, 190, -.35, 44, 6, INK), (-6, 186, -1.0, 40, 6.5, DEEP),
                                (2, 192, -.55, 38, 6, DEEP)):
        ca, sa = math.cos(a), math.sin(a)
        tip = (x + size * ca, y + size * sa, 0)
        mx, my = x + size * .45 * math.cos(a - .12), y + size * .45 * math.sin(a - .12)
        leaf = blob([(x, y, 0), (mx - sa * w, my + ca * w), tip, (mx + sa * w, my - ca * w)])
        f.put(leaf, LEAF, near=200, thick=0, fix=k)
        f.put(leaf & blob([(x, y, 0), (mx, my), tip, (mx + sa * w, my - ca * w)]), LEAF, near=200, thick=0, fix=k + 1)


def bunting_shade(f):
    """flags hang above the street, outside the picture; only their shade is seen"""
    (ax, ay), (bx, by) = (206, 184), (334, 154)
    f.overhead.append(limb([(ax, ay, 1.4), (bx, by, 1.4)], smooth=False))
    for i in range(8):
        t = (i + .2) / 8
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        f.overhead.append(poly([(x, y), (x + 12, y - 2.7), (x + 11, y + 10)]))


# ---- the pictures -----------------------------------------------------------------------------------------------------------
def draw(hour='day'):
    f, rnd = Frame(W, H, DAYS[hour]), random.Random(7)
    night = hour == 'night'
    sky(f, AIR[hour][0], night)
    sea(f, AIR[hour][1])
    town(f, rnd, night)
    paving(f)
    parapet(f)
    left_house(f, night)
    shop(f, rnd, night)
    right_house(f, night)
    stairs(f, rnd)
    laundry(f)
    vine(f, rnd, [(318, 12, 15), (303, 9, 11), (312, 27, 10), (319, 40, 8), (292, 8, 8), (315, 52, 5), (283, 7, 5)], 14, PINK)
    if not night:
        gull(f, 216, 14)
        gull(f, 199, 22, .7)
    cat(f, 222, 110)
    girl(f, 163, 172)
    orange(f, 197, 169, 7)
    orange(f, 217, 164)
    near_leaves(f)
    bunting_shade(f)
    return f


def palette(hour='day'):
    """the few colours that this light really makes in the picture; the picture and every sprite snap to them"""
    f, day = draw(hour), DAYS[hour]
    skin = [c for lamp in f.lamps if lamp.halo for c in lamp.tones(day, SKIN)]
    return palette_of([f.render()], keep=[day.tone(*a) for a in ACCENTS] + [c for band in AIR[hour] for c in band] + skin
                      + [rgb(m.color) for m in (FLAME, PANE)])


def sprites(hour='day'):
    """the same surfaces on empty ground: a style is only a style if its things hold on their own"""
    out, day = {}, DAYS[hour]
    out['girl'] = Frame(64, 88, day)
    girl(out['girl'], 27, 86)
    out['cat'] = Frame(32, 48, day)
    cat(out['cat'], 14, 28)
    for name, fruit, r in (('oranges', (ORANGE,), 3.2), ('apples', (RED, RED, LEAF), 3.), ('greens', (LEAF,), 3.8)):
        out[name] = Frame(32, 32, day)
        crate(out[name], random.Random(3), 3, 28, 26, 13, fruit, r)
    for name, flower in (('pot', PINK), ('pot2', STRAW)):
        out[name] = Frame(32, 32, day)
        pot(out[name], random.Random(5), 16, 30, 6, flower, 22, 1.4)
    return out
