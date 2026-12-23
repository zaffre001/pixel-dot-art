"""The base character of the house style: three heads tall, three-quarter view, facing left.

Order of work: what is behind first (scarf tail, back hair, far arm), then legs, clothes, near arm, head, front hair.
Clothes are flat shapes whose folds run diagonally; density comes from trims, straps and hems one or two dots wide.
A pose is a set of joints. Every pose puts the weight somewhere: one foot forward, elbows bent, shoulders and hips
tilted against each other. Straight, parallel limbs look like a doll.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from dotlib.figure import boot, brows, cuff, eyes, fist, sleeve, strand, trouser  # noqa: E402
from dotlib.paint import Canvas, Mat, Skin, blob, ellipse, limb, poly, rect  # noqa: E402

# far / near arm: shoulder, elbow, wrist. far / near leg: hip, knee, ankle (the sole is 12.5 dots under it).
# chest, hip, hem: how far each moves sideways. tilt: near shoulder lower (+). drop: the body sinks as knees bend.
# head: (x, y) on top of the chest.
POSES = {
    'stand': dict(chest=1, hip=-.5, hem=-.5, tilt=1.2, drop=0, head=(-1, 0),
                  farm=[(40, 59), (31.5, 67.5), (34, 77)], narm=[(57.5, 60), (65.5, 69.5), (61.5, 79)],
                  fleg=[(42.5, 84), (38, 95), (35.5, 107.4)], nleg=[(52, 84), (53, 96), (54.5, 110)]),
    'hip': dict(chest=1.5, hip=-1.5, hem=-1, tilt=-1, drop=0, head=(-1.5, 0),
                farm=[(40, 59), (31, 67.5), (27.5, 76)], narm=[(58, 58.5), (69, 67), (61, 74)],
                fleg=[(42, 84), (37, 95), (33.5, 107.4)], nleg=[(51.5, 84), (52.5, 96), (54, 110)]),
    'ready': dict(chest=-2.5, hip=1, hem=2, tilt=1.6, drop=3, head=(-1, 0),
                  farm=[(38, 62), (30, 70.5), (24, 76)], narm=[(55, 63), (64, 73), (55.5, 79.5)],
                  fleg=[(42, 86), (34.5, 95), (33, 107)], nleg=[(53, 86), (55.5, 97.5), (60.5, 110)]),
}


def draw(pose='hip', mood='firm', bg=None):
    c = Canvas(96, 128, bg=bg)
    P = POSES[pose]
    hair, skin = Mat('#ffae2b', gloss=.5), Skin()
    green, blue = Mat('#45d873', contrast=.9), Mat('#4f9dff', contrast=.9)
    cream, gold = Mat('#fffbee', contrast=.8), Mat('#ffd93b', contrast=1.4, gloss=.9)
    red = Mat('#ff4a5c', contrast=.9, gloss=.4, shift=.8)
    leather, dark, tan = Mat('#e08c42', contrast=.85, gloss=.6, shift=.75), Mat('#b5653a'), Mat('#ffc266', contrast=.9)

    def body(*pts):
        """neutral torso -> posed torso"""
        out = []
        for x, y, *r in pts:
            if y <= 71:
                k = (71 - y) / 17
                out.append((x + P['chest'] * k + P['hip'] * (1 - k), y + P['drop'] + P['tilt'] * k * (x - 47) / 9, *r))
            else:
                out.append((x + P['hip'] + P['hem'] * (y - 71) / 17, y + P['drop'], *r))
        return out

    hx, hy = round(P['chest'] + P['head'][0]), round(P['drop'] + P['head'][1])

    def head(*pts):
        return [(x + hx, y + hy, *r) for x, y, *r in pts]

    def lock(*pts, **tone):
        c.add(strand(head(*pts), **tone), hair, group=('h', pts[-1]), part='hair', cast=2)

    # scarf tail, blown back
    tail = blob(body((52, 54), (61, 51), (70, 55), (79, 51), (87, 53, 0), (83, 57), (87, 62, 0), (77, 62), (67, 64), (56, 60)))
    c.add(tail.flat().fold(body((56, 57), (66, 60.5), (78, 58), (84, 58)), .42, 4), red, group='tail')
    c.add(limb(body((77, 50, 1.6), (79, 57, 1.6), (77.5, 64, 1.6))) & tail, gold, group='tail', line=False, cast=0)

    # back of the hair, in the shade
    for p in ([(57, 28, 12), (62.5, 38, 10), (65, 45, 6), (68, 50, 1)], [(55, 30, 13), (60.5, 43, 9), (63, 52, 1)],
              [(54, 34, 12), (57, 46, 7), (58, 54, 1)]):
        c.add(strand(head(*p), root=.40, shine=.42, tip=.24, at=.3), hair, group=('b', p[0][0]), part='hair')
    c.add(ellipse(46.8 + hx, 28 + hy, 19.2, 17).flat(), hair, group=('h', 0), part='hair', light=-.05)

    # far arm
    c.add(sleeve(P['farm']), green, group='farm', light=-.05)
    c.add(cuff(P['farm'], 5.4), cream, group='fcuff', cast=2)
    fist(c, P['farm'], skin, 'fhand', .86)

    # legs
    for leg, g, light, toe in (('fleg', 'f', -.08, 12.5), ('nleg', 'n', 0, 11.5)):
        j = P[leg]
        c.add(trouser(j), blue, group=g + 'leg', light=light)
        boot(c, j[2], leather, dark, g + 'boot', toe, light + .04)
        x, y = j[2]
        c.add(blob([(x - 6.4, y - 3), (x, y - 1.2), (x + 6.4, y - 3), (x + 6.6, y + 1), (x, y + 3.2), (x - 6.8, y + 1)]).puff(),
              cream, group=g + 'cuff', light=light, cast=2)

    # tunic: narrow shoulders, waist, flared hem
    skirt = blob(body((40, 70, 0), (55, 70, 0), (60, 78), (64, 87, 0), (56, 89.5), (48, 87.5), (40, 89.5), (31, 86, 0), (36, 77)))
    c.add(skirt.flat().fold(body((43, 72), (39, 80), (37, 90)), .42, 4.5).fold(body((52, 72), (56, 80), (58, 90)), .45, 5)
          .fold(body((47.5, 73), (48, 81), (47, 89)), .32, 3.4), green, group='skirt', cast=4)
    hem = limb(body((31, 84.6, 2.8), (40, 87.6, 2.8), (48, 85.8, 2.8), (56, 87.6, 2.8), (64, 85.2, 2.8)))
    c.add((skirt & hem).flat(-.1, -.2), gold, group='skirt', line=False, cast=0)
    top = blob(body((41, 52), (38, 56), (39, 63), (40, 71, 0), (55, 71, 0), (56, 63), (57, 56), (54, 52)))
    c.add(top.flat().fold(body((51, 58), (48, 65), (46, 71)), .3, 3.4).fold(body((55, 60), (53, 66), (54, 71)), .35, 4),
          green, group='top')
    c.add(top & limb(body((43.5, 53, 2.2), (43, 62, 2.2), (44, 71, 2.2))), cream, group='top', line=False, cast=0)
    c.add(limb(body((39.5, 70.6, 4.6), (47, 72.2, 4.6), (55.5, 70.6, 4.6))).tube(), leather, group='belt', cast=2)
    c.add(poly(body((42, 70.2), (47.4, 70.6), (47, 75), (41.6, 74.6))).flat(-.2, -.2), gold, group='buckle', cast=0)
    c.dots(*body((44, 72))[0], ['kk'], {'k': '#8a4c24'})
    c.add(limb(body((56, 57, 3), (48, 64, 3), (39.5, 70.5, 3))).flat() & top, leather, group='strap', cast=2, light=.03)
    c.add(blob(body((36, 72), (43, 73.5), (44.5, 81), (39, 83), (34, 80))).puff(3), tan, group='pouch', cast=2, light=.06)
    c.add(limb(body((35, 75.6, 1.2), (39, 78.4, 1.4), (44, 76.2, 1.2))), dark, group='pouch', line=False, cast=0)
    c.dots(*body((39, 77))[0], ['yy', 'yy'], {'y': '#ffd968'})

    # near arm
    def near_arm():
        c.add(sleeve(P['narm']), green, group='narm', cast=4)
        if pose == 'hip':                                    # the hand is behind the cuff, on the belt
            fist(c, P['narm'], skin, 'nhand', .92)
        c.add(cuff(P['narm']), cream, group='ncuff', cast=2)
        if pose != 'hip':
            fist(c, P['narm'], skin, 'nhand')
    near_arm()

    # neck, face, scarf
    c.add(rect(43 + hx, 48 + hy, 9, 6).tube(), skin, group='neck', light=-.22)
    face = blob(head((33, 24), (31.6, 34), (32, 41), (35, 46.5), (41, 50), (47, 50), (53, 46.5), (57, 40), (58, 30), (54, 20), (42, 18)))
    c.add(face.flat(-.1, -.1).fold(head((59, 34), (56, 44), (47, 51)), .34, 6), skin, group='face', cast=2)
    c.add(blob(body((38, 52), (44, 53.4), (54, 50), (58, 53), (57.4, 57.6), (49, 60.5), (41, 59.5), (37, 56))).flat()
          .fold(body((39, 55), (47, 58.5), (58, 54)), .42, 4), red, group='scarf', cast=3)
    # colour zones of the face: cheeks are redder than forehead and chin
    for x, y, w in ((33.6, 44.4, 1.8), (50.6, 44.6, 3)):
        c.add(ellipse(x + hx, y + hy, w, 1.1) & face, skin, group='face', line=False, cast=0, light=-.24)
    eyes(c, 32 + hx, 36 + hy, '#2fa0f5')
    brows(c, 33 + hx, 33 + hy, '#ffae2b', mood)
    c.dots(39 + hx, 45 + hy, ['m..m', '.mm.'], {'m': '#c4706c'})

    # strand over strand: loose tuft, side, ear, then sideburn and fringe from near to far
    lock((50, 15, 3), (54, 9.6, 5), (60, 8.6, 3.6), (65, 11, 1), root=.46, shine=.78)
    lock((54, 18, 6), (61, 20, 8), (65.5, 26, 6), (68.5, 31, 1))
    lock((54, 19, 8), (61, 26, 9.5), (65, 34, 6), (68.5, 39, 1))
    lock((54, 20, 9), (60.5, 29, 9), (64.5, 38, 6), (67.5, 45, 1))
    c.add(blob(head((57, 36), (60, 33.5), (63.5, 35.5), (63.5, 40.5), (60, 45), (57, 43))).puff(), skin, group='ear', light=.24)
    c.add(limb(head((60.6, 36.6, 1.6), (61.4, 39.4, 1.6), (59.6, 42, 1.4))), skin, group='ear', line=False, light=-.06, cast=0)
    lock((53, 19, 8), (57.5, 27, 9), (58, 36, 5.5), (55.5, 46, 1))
    lock((52, 18, 8), (55.4, 23, 9), (57.4, 28, 5), (60, 34, 1))
    lock((49, 18, 8), (48.6, 22.6, 9), (50, 26.4, 5.4), (54, 31.6, 1))
    lock((46, 18, 8), (41.6, 22, 9), (41.6, 25.4, 5.6), (45.4, 31, 1))
    lock((44, 18, 8), (37, 21.5, 9), (33, 25.4, 5), (36, 31.4, 1))
    lock((42, 18, 6), (34, 20.5, 8), (28.8, 27.5, 7), (28, 37, 5.4), (32, 47, 1))
    # the crown: a small dark oval where all strands start
    c.add(ellipse(50 + hx, 15.6 + hy, 7, 2.5, -6).flat(), hair, group=('h', 0), part='hair', line=False, cast=0, light=-.26)
    return c


if __name__ == '__main__':
    print(draw().save('hero', sys.argv[1] if len(sys.argv) > 1 else 'out'))
