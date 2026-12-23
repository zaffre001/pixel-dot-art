"""Single subjects in the lit style: people, a creature, items -- drawn from the reference models in things.js.

  dot.py model things.js                build the models again after a change of things.js (needs Chrome)
  dot.py paint things.py                draw all of them, sharing one small set of colours
  dot.py paint things.py draw knight    only one

The model says which dots a thing covers, how it is turned and what lies in front. Here the materials are chosen, and everything smaller
than two dots is laid by hand at the marks of the model: eyes, brows, a mouth, rivets, reflections.
Faces keep to the same two or three tones as the clothes: a face shaded finer looks as if it came from a photograph.
"""
from dotlib.lit import BASE, DAYS, DEEP, INK, LIGHT, SHADE, Frame, Mat, math
from dotlib.model import Reference

DAY = DAYS['day']
M = {'SKIN': Mat('#d39c7e', flesh=True), 'HAIR': Mat('#9a5a34', .2), 'BEARD': Mat('#c0702c', .2), 'EYE': Mat('#39455f'), 'WHITE': Mat('#ffffff', flat=True),
     'LINEN': Mat('#d6d2c8', .25), 'RED': Mat('#b9443c', .15), 'BLUE': Mat('#40709f', .1), 'WINE': Mat('#a93350', .5), 'HIDE': Mat('#7a4d38'), 'DARK': Mat('#553629'),
     'STEEL': Mat('#9aa3b4'), 'IRON': Mat('#4c5468'), 'GOLD': Mat('#cda045', .1), 'WOOD': Mat('#a06a45'), 'PALE': Mat('#cf9c68'), 'HOT': Mat('#ffd75a', flat=True),
     'JELLY': Mat('#b4609c', .45), 'LEAF': Mat('#5f8a3c', .3), 'GLASS': Mat('#a9ccd2', .4), 'GEM': Mat('#40709f', .5), 'SOOT': Mat('#5a3a38')}
KEEP = [(M[n], s) for n in ('SKIN', 'HAIR', 'BEARD', 'STEEL', 'IRON', 'HIDE', 'RED', 'GOLD', 'LINEN') for s in (LIGHT, BASE, SHADE)] + [(M['EYE'], INK), (M['WHITE'], BASE), (M['SKIN'], DEEP), (M['HOT'], BASE)]

# how each part is handled: small things worn on the body get no outline of their own, cloth is calmed, hands get their lines by hand
QUIET = dict(line=False, thick=1)
LOOK = {'apron': dict(soft=6, fold=.3, least=14, thick=4), 'shirt': dict(soft=1, fold=.4, least=9), 'trousers': dict(soft=1, fold=.4, least=9), 'head': dict(soft=1, fold=0), 'neck': dict(fold=0, line=False),
        'handR': dict(fold=0), 'handL': dict(fold=0), 'armR': dict(fold=.3), 'armL': dict(fold=.3), 'beard': dict(fold=.2), 'tash': dict(fold=0, off=1, join='beard', **QUIET), 'brows': dict(fold=0, line=False, thick=0),
        'cap': dict(soft=1, fold=.5), 'rim': dict(fold=0, off=-1, **QUIET), 'log': dict(soft=1, fold=.4), 'body': dict(fold=.5), 'hammer': dict(thick=3), 'haft': dict(thick=3), 'tongs': dict(thick=2), 'iron': dict(thick=1), 'bootR': dict(fold=0), 'bootL': dict(fold=0),
        **{k: QUIET for k in ('rollR', 'rollL', 'cuffR', 'cuffL', 'strapR', 'strapL', 'braceR', 'braceL', 'tie', 'hoop', 'rings')},
        'cape': dict(soft=2, fold=.3, least=12, thick=3), 'skirt': dict(soft=1, fold=.3, least=8), 'hair': dict(fold=.3, least=5), 'knight/rim': dict(fold=0, thick=1), 'shield': dict(fold=0, thick=3), 'boss': dict(thick=1),
        'blade': dict(fold=0, soft=1, thick=2), 'plate': dict(fold=.3, soft=1), 'belt': QUIET, 'hoop1': dict(line=False, thick=2), 'hoop2': dict(line=False, thick=2)}


def ink(hair):
    """letters for a face, all from the materials the figure already has"""
    return {'e': (M['EYE'], INK), 'w': (M['WHITE'], BASE), 'b': (hair, DEEP), 'L': (M['SKIN'], LIGHT), 'n': (M['SKIN'], BASE), 's': (M['SKIN'], SHADE), 'd': (M['SKIN'], DEEP), 'm': (hair, INK)}


def hands(f, v, who, mat, dx=0, dy=0):
    for k in 'RL':
        v.fingers(f, f'{who}/fingers{k}', f'{who}/hand{k}', mat, dx=dx, dy=dy)


def smith_face(f, v, dx=0, dy=0):
    """a frown over two dark eyes; the beard leaves only the cheeks and the nose"""
    k = ink(M['BEARD'])
    (x1, y1), (x2, y2), (xn, yn), (x, y) = ((a + dx, b + dy) for a, b in (*v.at('smith/eyes'), v.at('smith/nose'), v.at('smith/mouth')))
    f.dots(x1 - 1, y1, ['we', 'we'], k)
    f.dots(x2, y2, ['e', 'e'], k)
    f.dots(x1 - 3, y1 - 3, ['bb...', '.bbbb', '...bb'], k)
    f.dots(x2 - 1, y2 - 2, ['.bb', 'bb.'], k)
    f.dots(xn - 1, yn - 2, ['.L', 'nLs', 'nns'], k)
    f.dots(x - 1, y, ['mmm'], k)


def smith(f, v):
    v.put(f, M, LOOK)
    hands(f, v, 'smith', M['SKIN'])
    smith_face(f, v)


def knight(f, v):
    v.put(f, M, LOOK)
    hands(f, v, 'knight', M['HIDE'])
    k = ink(M['HAIR'])
    (x1, y1), (x2, y2), (xn, yn), (x, y) = *v.at('knight/eyes'), v.at('knight/nose'), v.at('knight/mouth')
    f.dots(x1, y1 - 1, ['e', 'e'], k)
    f.dots(x2, y2 - 1, ['ew', 'ew'], k)
    f.dots(x2 - 1, y2 - 3, ['.bbb'], k)
    f.dots(xn, yn, ['ns'], k)
    f.dots(x, y, ['dd'], k)
    v.line(f, v.marks['knight/ridge'], 'knight/blade', M['STEEL'], LIGHT)
    for part in ('pauldronAR', 'pauldronAL', 'plate', 'kneeR', 'kneeL', 'rim', 'boss'):
        v.glint(f, 'knight/' + part, M['WHITE'])
    for a, b in v.at('knight/studs'):
        f.dots(a, b, ['g'], {'g': (M['GOLD'], BASE)})


def slime(f, v):
    """light goes through it: the side toward the light is the deeper one, the far lower side glows"""
    face, (lx, ly, lz) = v.facing('slime/body', 5), DAY.key

    def tone(a, b):
        n = face.get((a, b))
        t = n[0] * lx + n[1] * ly + n[2] * lz if n else 0
        return SHADE if t > .74 else BASE if t > .22 else LIGHT
    v.put(f, M, {'body': dict(fold=0, tone=tone)})
    k = {'w': (M['WHITE'], BASE), 'e': (M['EYE'], INK)}
    x, y = v.at('slime/shine')
    f.dots(x - 3, y - 1, ['.www', 'www.', 'ww..', '....', 'w...'], k)
    for a, b in v.at('slime/eyes'):
        f.dots(a - 1, b - 1, ['ee.', 'ewe', 'eee', '.e.'], k)
    a, b = v.at('slime/mouth')
    f.dots(a - 1, b, ['e.e', '.e.'], k)


def apple(f, v):
    v.put(f, M, {'fruit': dict(soft=2, fold=0, least=8), 'leaf': dict(soft=1, fold=0), 'stem': dict(thick=2)})
    x, y = v.at('apple/shine')
    f.dots(x - 1, y - 1, ['.ww', 'ww.', 'w..', '...', 'w..'], {'w': (M['WHITE'], BASE)})
    v.line(f, v.marks['apple/vein'], 'apple/leaf', M['LEAF'], SHADE)


def potion(f, v):
    """the glass is empty above the level; below it the far side of the wine glows"""
    (x, y), level = v.at('potion/middle'), v.at('potion/level')[1]

    def tone(a, b):
        if b < level:
            return BASE if a < x + 5 else SHADE
        d = math.hypot(a + .5 - x, b + .5 - y)
        return SHADE if d > 11 else LIGHT if b == level or (a - x) + (b - y) > 8 else DEEP if (a - x) + (b - y) < -7 else BASE if (a - x) + (b - y) > 0 else SHADE
    v.put(f, M, {'flask': dict(fold=0, mat=lambda a, b: M['WINE'] if b >= level and math.hypot(a + .5 - x, b + .5 - y) < 11 else M['GLASS'], tone=tone), 'lip': dict(fold=0), 'cork': dict(fold=0), 'string': QUIET})
    x, y = v.at('potion/shine')
    f.dots(x - 1, y - 2, ['..ww', '.ww.', 'ww..', 'w...', '....', 'w...'], {'w': (M['WHITE'], BASE)})


def mushroom(f, v):
    calm = dict(soft=2, fold=0, least=8)
    v.put(f, M, {'cap': calm, 'cap2': calm, 'stem': dict(soft=1, fold=0), 'stem2': dict(fold=0), 'gills': dict(fold=.2, line=False), 'gills2': dict(fold=.2, line=False), 'ruff': QUIET, 'ruff2': QUIET,
                 'spots': dict(mat=M['LINEN'], fold=0, **QUIET), 'spots2': dict(mat=M['LINEN'], fold=0, **QUIET)})


def chest(f, v):
    v.put(f, M, {'*': dict(fold=0), 'inside': dict(line=False, fold=.25), 'planks': dict(thick=20), 'coins': dict(fold=.3, line=False, thick=2, off=-1), 'heap': dict(line=False, off=-1), 'gem': dict(thick=2), 'lock': dict(thick=2), 'bands': dict(thick=20), 'lidbands': dict(thick=3)})
    x, y = v.at('chest/key')
    f.dots(x, y - 1, ['kk', 'kk', 'k.'], {'k': (M['IRON'], INK)})
    for a, b in v.at('chest/nails'):
        f.dots(a, b, ['w'], {'w': (M['STEEL'], LIGHT)})
    for a, b in v.at('chest/coins'):                                       # the topmost coins, each with its own edge
        if f.part[b * f.w + a] in ('chest/coins', 'chest/heap'):
            f.dots(a - 2, b - 1, ['.gg.', 'gwgd', '.dd.'], {'g': (M['GOLD'], LIGHT), 'd': (M['GOLD'], SHADE), 'w': (M['WHITE'], BASE)})
    x, y = v.at('chest/gem')
    f.dots(x - 1, y - 1, ['w'], {'w': (M['WHITE'], BASE)})


THINGS = {'smith': smith, 'knight': knight, 'slime': slime, 'apple': apple, 'potion': potion, 'mushroom': mushroom, 'chest': chest}


def draw(only=None):
    ref, out = Reference(__file__), {}
    for name, thing in THINGS.items():
        if only in (None, name):
            v = ref[name]
            out[name] = f = Frame(v.w, v.h, DAY)
            thing(f, v)
    return out
