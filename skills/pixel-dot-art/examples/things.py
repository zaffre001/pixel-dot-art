"""Single subjects in the lit style: people, a creature, items -- drawn from the reference models in things.js.

  dot.py model things.js                build the models again after a change of things.js (needs Chrome)
  dot.py paint things.py                draw all of them, sharing one small set of colours
  dot.py paint things.py draw knight    only one
  dot.py paint things.py draw knight cel    in the simple way (dotlib/cel.py); draw all cel: all of them

The model says which dots a thing covers, how it is turned and what lies in front. Here the materials are chosen, and everything smaller
than two dots is laid by hand at the marks of the model: eyes, brows, a mouth, rivets, reflections.
Each material is one middle colour; its other tones and where they go follow references/coloring.md. Faces have the same five tones as the clothes:
a face shaded finer looks as if it came from a photograph.
"""
from dotlib import ramps
from dotlib.cel import Cel
from dotlib.lit import BASE, BRIGHT, DAYS, DEEP, INK, LIGHT, SHADE, Frame, Mat, math
from dotlib.model import Reference

DAY = DAYS['day']
# the colours that materials have in the simple way instead of those in M; tools/color_editor.py writes this line
CEL = {'SKIN': '#f9c5a1', 'HAIR': '#9d663e', 'BEARD': '#c06232', 'LINEN': '#e5e3ec', 'RED': '#ba2a31', 'BLUE': '#3660af', 'WINE': '#9d304e', 'HIDE': '#ab7642', 'DARK': '#533527', 'STEEL': '#a8b4d2', 'IRON': '#535877', 'DENIM': '#415385', 'GOLD': '#ebbd57', 'WOOD': '#935d35', 'PALE': '#e3caa2', 'JELLY': '#e189c5', 'LEAF': '#5d9847', 'GLASS': '#bed5e1', 'SOOT': '#362a2f', 'BRICK': '#a95c48', 'KEYSTONE': '#decfba', 'STONE': '#868492', 'SOIL': '#544c5a', 'PLASTER': '#bdcec2', 'TIMBER': '#7e5e4d', 'CLAY': '#ca865f', 'SKY': '#b8e2f4', 'HILL': '#b6d29b', 'INK': '#181224'}
# one middle tone for each material, as it is seen; every cloth keeps a hue of its own (references/coloring.md, rule 11)
M = {'SKIN': Mat('#e3a373', 'skin'), 'HAIR': Mat('#b8602c', 'hair'), 'BEARD': Mat('#cc5f22', 'hair'), 'LINEN': Mat('#c9c2d8'), 'RED': Mat('#cc3440'), 'BLUE': Mat('#3e6fc4'), 'WINE': Mat('#b32a50'),
     'HIDE': Mat('#8f5532'), 'DARK': Mat('#6b3c26'), 'STEEL': Mat('#8f9fce', 'metal'), 'IRON': Mat('#5b6690', 'metal'), 'DENIM': Mat('#46558c'), 'GOLD': Mat('#dba136', 'metal'), 'WOOD': Mat('#b87a3e'), 'PALE': Mat('#e4b474'),
     'JELLY': Mat('#d264b4'), 'LEAF': Mat('#5a9a3c'), 'GLASS': Mat('#a6cfe0', 'metal'), 'GEM': Mat('#3e6fc4', 'metal'),
     'SOOT': Mat('#4c3440'), 'HOT': Mat('#ffd75a', flat=True), 'WHITE': Mat('#ffffff', flat=True)}
KEEP = [(M[n], s) for n in ('SKIN', 'HAIR', 'BEARD', 'STEEL', 'HIDE', 'RED', 'GOLD', 'LINEN') for s in (DEEP, SHADE, BASE, LIGHT, BRIGHT)] + [(M['WHITE'], BASE), (M['HOT'], BASE)]

# how each part is handled. The left side of both figures is turned away or toward us: what lies on the far side gets the three dark tones only
CALM, FAR = dict(soft=1, fold=.4), dict(far=2)
LOOK = {'apron': dict(soft=5, fold=.3, least=12, wide=True, thick=4), 'shirt': CALM, 'trousersR': CALM, 'trousersL': {**CALM, **FAR}, 'cuffL': FAR, 'bootL': FAR, 'head': dict(soft=1, fold=0, calm=True), 'neck': dict(fold=0),
        'handR': dict(fold=0), 'handL': dict(fold=0), 'armR': dict(fold=.3), 'smith/armL': dict(fold=.3, **FAR), 'smith/sleeveL': FAR, 'rollL': FAR, 'beard': dict(fold=.2), 'tash': dict(fold=0, off=1, join='beard', line=False),
        'brows': dict(fold=0, line=False, thick=0), 'cap': dict(soft=1, fold=.5), 'rim': dict(fold=0), 'log': dict(soft=1, fold=.4, lines=7), 'body': dict(fold=.5), 'hammer': dict(thick=3), 'haft': dict(thick=3),
        'tongs': dict(thick=2), 'iron': dict(thick=1, line=False), 'tie': dict(line=False),
        'cape': dict(soft=3, fold=.45, least=12, far=1, thick=3), 'skirt': dict(soft=1, fold=.3, least=6), 'hair': dict(fold=.3, least=4, sheen=True), 'knight/rim': dict(fold=0), 'shield': dict(fold=0, thick=3),
        **{'knight/' + k + 'R': FAR for k in ('sleeve', 'fore', 'elbow', 'cuff', 'hose', 'thigh', 'knee', 'shin', 'foot')}}


def ink(hair):
    """letters for a face, all from the materials the figure already has"""
    return {'e': (hair, INK), 'w': (M['WHITE'], BASE), 'b': (hair, DEEP), 'L': (M['SKIN'], BRIGHT), 'n': (M['SKIN'], LIGHT), 's': (M['SKIN'], SHADE), 'd': (M['SKIN'], DEEP), 'm': (hair, DEEP)}


def hands(f, v, who, dx=0, dy=0):
    for k in 'RL':
        v.fingers(f, f'{who}/fingers{k}', f'{who}/hand{k}', dx=dx, dy=dy)


def smith_face(f, v, dx=0, dy=0):
    """a frown over two dark eyes; the beard leaves only the cheeks and the nose"""
    k = ink(M['BEARD'])
    (x1, y1), (x2, y2), (xn, yn), (x, y) = ((a + dx, b + dy) for a, b in (*v.at('smith/eyes'), v.at('smith/nose'), v.at('smith/mouth')))
    f.dots(x1 - 1, y1, ['we', 'we'], k)
    f.dots(x2, y2, ['e', 'e'], k)
    f.dots(x1 - 3, y1 - 3, ['bb...', '.bbbb', '...bb'], k)
    f.dots(x2 - 1, y2 - 2, ['.bb', 'bb.'], k)
    f.dots(xn - 1, yn - 2, ['', '..s', '.ss'] if f.simple else ['.L', 'nLs', 'nns'], k)
    f.dots(x - 1, y, ['mmm'], k)


def smith(f, v):
    v.put(f, M, LOOK)
    hands(f, v, 'smith')
    smith_face(f, v)


def knight(f, v):
    off = v.side('knight/ridge', f.day)                                    # the blade is split along its ridge; brightest right inside the lit edge
    v.put(f, M, {**LOOK, 'blade': dict(thick=2, tone=lambda x, y: BRIGHT if off(x, y) > 1.1 else LIGHT if off(x, y) > 0 else SHADE if off(x, y) > -1.6 else DEEP)})
    hands(f, v, 'knight')
    k = ink(M['HAIR'])
    (x1, y1), (x2, y2), (xn, yn), (x, y) = *v.at('knight/eyes'), v.at('knight/nose'), v.at('knight/mouth')
    f.dots(x1, y1 - 1, ['e', 'e'], k)
    f.dots(x2, y2 - 1, ['ew', 'ew'], k)
    f.dots(x2 - 1, y2 - 3, ['.bbb'], k)
    f.dots(xn, yn, ['.s' if f.simple else 'ns'], k)
    f.dots(x, y, ['dd'], k)
    for a, b in v.at('knight/studs'):
        f.dots(a, b, ['g'], {'g': (M['GOLD'], BASE)})


def slime(f, v):
    v.put(f, M, {'body': dict(soft=4, fold=0, wide=True)})
    k = {'w': (M['WHITE'], BASE), 'e': (M['WINE'], INK)}
    x, y = v.at('slime/shine')
    f.dots(x - 3, y - 1, ['.www', 'www.', 'ww..', '....', 'w...'], k)          # wet: the window of the light itself is reflected
    for a, b in v.at('slime/eyes'):
        f.dots(a - 1, b - 1, ['ee.', 'ewe', 'eee', '.e.'], k)
    a, b = v.at('slime/mouth')
    f.dots(a - 1, b, ['e.e', '.e.'], k)


def apple(f, v):
    off = v.side('apple/vein', f.day)                                      # a leaf is split along its vein
    v.put(f, M, {'fruit': dict(soft=2, fold=0, least=8), 'leaf': dict(tone=lambda x, y: BRIGHT if off(x, y) > 1.4 else LIGHT if off(x, y) > 0 else SHADE), 'stem': dict(thick=2)})


def potion(f, v):
    """the glass is empty above the level; wine and glass take the light from the same side"""
    (x, y), level = v.at('potion/middle'), v.at('potion/level')[1]
    v.put(f, M, {'flask': dict(fold=0, mat=lambda a, b: M['WINE'] if b >= level and math.hypot(a + .5 - x, b + .5 - y) < 11 else M['GLASS']), 'lip': dict(fold=0), 'cork': dict(fold=0)})
    f.dots(x - 9, level, ['L' * 19], {'L': (M['WINE'], BRIGHT)})
    x, y = v.at('potion/shine')
    f.dots(x - 1, y - 2, ['..ww', '.ww.', 'ww..', 'w...', '....', 'w...'], {'w': (M['WHITE'], BASE)})


def mushroom(f, v):
    calm = dict(soft=2, fold=0, least=8)
    v.put(f, M, {'cap': calm, 'cap2': calm, 'stem': dict(soft=1, fold=0), 'stem2': dict(fold=0), 'gills': dict(fold=.2), 'gills2': dict(fold=.2),
                 'spots': dict(mat=M['LINEN'], fold=0, line=False), 'spots2': dict(mat=M['LINEN'], fold=0, line=False)})


def chest(f, v):
    box, coin = dict(fold=0, flat=True), Mat(M['GOLD'].color)                # coins lie in a heap: the heap has the tones, not each coin
    v.put(f, M, {'*': dict(fold=0), 'inside': dict(mat=M['DARK'], fold=.25, far=2), 'planks': {**box, 'thick': 20}, 'bands': {**box, 'thick': 20}, 'lidbands': dict(thick=3), 'lid': dict(fold=.3),
                 'coins': dict(mat=coin, soft=3, thick=2, join='heap'), 'heap': dict(mat=coin, soft=3), 'gem': dict(thick=2), 'lock': {**box, 'thick': 2}})
    x, y = v.at('chest/key')
    f.dots(x, y - 1, ['kk', 'kk', 'k.'], {'k': (M['IRON'], INK)})
    for a, b in v.at('chest/nails'):
        f.dots(a, b, ['w'], {'w': (M['STEEL'], LIGHT)})
    for a, b in v.at('chest/coins'):                                       # the topmost coins, each with its own edge
        if f.part[b * f.w + a] in ('chest/coins', 'chest/heap'):
            f.dots(a - 2, b - 1, ['.gg.', 'gwgd', '.dd.'], {'g': (M['GOLD'], LIGHT), 'd': (M['GOLD'], SHADE), 'w': (M['GOLD'], BRIGHT)})
    x, y = v.at('chest/gem')
    f.dots(x - 1, y - 1, ['w'], {'w': (M['WHITE'], BASE)})


THINGS = {'smith': smith, 'knight': knight, 'slime': slime, 'apple': apple, 'potion': potion, 'mushroom': mushroom, 'chest': chest}


LOOKS = {'smith': 1, 'knight': -1}                                         # which way a figure looks: in the simple way the light comes from there


def simple(day, side, mats):
    """the light and the colours of the simple way: from the side a figure looks to, on the red curve, with the changes in CEL"""
    names = {**{n: m.color for n, m in mats.items()}, 'INK': day.ink}
    return day.front(side, ramps.RED, {names[n]: c for n, c in CEL.items() if n in names})


def draw(only='all', way=''):
    ref, out = Reference(__file__), {}
    for name, thing in THINGS.items():
        if only in ('all', name):
            v = ref[name]
            out[name] = f = Cel(v.w, v.h, simple(DAY, LOOKS.get(name, -1), M)) if way == 'cel' else Frame(v.w, v.h, DAY)
            thing(f, v)
    return out
