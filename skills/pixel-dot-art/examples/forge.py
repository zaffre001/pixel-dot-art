"""A workshop with a smith at work: the reference picture of the lit style (dotlib/lit.py), drawn from the reference model in forge.js.

Light in one sentence: an afternoon sun comes over our left shoulder, and the hearth lifts the tones around it.
The hours keep nearly the same tones and swap the ramps (references/coloring.md, rules 10 and 11): by day each material keeps its own hue,
before sunset all go from violet to yellow, at night from violet to pale blue, and the lamps bring the warm ramps back.
Planes, far to near: hills and sky in the window | the wall and its tools | hearth and bench | the smith at the anvil | water butt, lantern, beam.
The simple way also shows the doorway through which we look in (the view `front` of the model) and paints by plane (dotlib/depth.py).

  dot.py model forge.js              build the model again after a change of forge.js or things.js (needs Chrome)
  dot.py paint forge.py              afternoon, the hammer lifted
  dot.py paint forge.py draw golden  the hour before sunset;  draw night: hearth and lantern lit
  dot.py paint forge.py draw day blow     the same place at the moment of the blow
  dot.py paint forge.py draw day lift cel     in the simple way (dotlib/cel.py), the light in front of the smith
"""
import things
from dotlib import depth
from dotlib.cel import Cel
from dotlib.lit import BASE, BRIGHT, DAYS, DEEP, INK, LIGHT, SHADE, Frame, Lamp, Mat, palette_of, rgb
from dotlib.model import Reference

W, H = 320, 180
M = {**things.M, 'BRICK': Mat('#b25c4a'), 'KEYSTONE': Mat('#c49a78'), 'STONE': Mat('#a59cae'), 'SOIL': Mat('#6a5a68'), 'PLASTER': Mat('#e0c08c'), 'TIMBER': Mat('#8a5638'), 'CLAY': Mat('#c47a4a'),
     'COAL': Mat('#4c3440'), 'FIRE': Mat('#ff8a30', flat=True), 'FIRE2': Mat('#ffdc64', flat=True)}
# what shows other light and not its own surface: a colour for each hour
AIR = {'day': {'SKY': '#a6dcf4', 'HILL': '#94c86c', 'WATER': '#6cb4cc', 'GLASS': '#ffe8a0'}, 'golden': {'SKY': '#ffcf8a', 'HILL': '#c08a5c', 'WATER': '#d8a088', 'GLASS': '#ffe8a0'},
       'night': {'SKY': '#26386e', 'HILL': '#1c2c50', 'WATER': '#2c4a78', 'GLASS': '#ffd070'}}
LAMPS = {'day': (125, None), 'golden': (140, 90), 'night': (200, 120)}                # reach of the hearth and of the lantern
DEEP_THINGS = {'hood': 70, 'hoodrim': 70, 'bricks': 70, 'core': 70, 'arch': 60, 'chimney': 60, 'flue': 60, 'butt': 30, 'lintel': 12, 'bench': 8}      # how deep a shadow they throw
LINED = ('butt', 'jug', 'crate', 'bench', 'ingots', 'lantern', 'hood', 'hoodrim')
# the back wall and what hangs on it are farther off: the same tones without the light ones
WALL = {k: dict(top=BASE) for k in ('plaster', 'timbers', 'mortar', 'foot', 'rail', 'chimney', 'bricks', 'core', 'flue')}
LOOK = {**things.LOOK, **WALL, **{k: {**WALL.get(k, {}), 'thick': v, 'line': k in LINED} for k, v in DEEP_THINGS.items()}, 'jug': dict(line=True), 'crate': dict(line=True), 'ingots': dict(line=True), 'lantern': dict(line=True, thick=0), 'chain': dict(thick=0), 'glass': dict(thick=0)}
LOOK['butt'] = dict(thick=30, line=True, fold=.5, lines=8)
LOOK['bricks']['least'] = 24
# the doorway: near things have an outline and throw no shadow into the room
FRONT = {'*': dict(line=True, thick=0), **{'front ' + k: dict(line=True, thick=0, fold=.4, lines=6) for k in ('keg', 'beam', 'post')}}


def air(hour):
    return {n: Mat(c, flat=True) for n, c in AIR[hour].items()}


def light(hour, way):
    """in the simple way the light stands in front of the smith, and by day the colours follow the red curve and things.CEL"""
    if way != 'cel':
        return DAYS[hour]
    return things.simple(DAYS[hour], 1, {**air(hour), **M, 'LAMP': air(hour)['GLASS']}) if hour == 'day' else DAYS[hour].front(1)


def draw(hour='day', what='lift', way=''):
    v, mats = Reference(__file__)[what], {**M, **air(hour)}
    f = (Cel if way == 'cel' else Frame)(v.w, v.h, light(hour, way))
    # a joint in the floor is the front edge of the next stone: it stays dark, and all the rest lies flat
    front = {q for q, p in v.px['flags'].items() if p[0][2] > .45}
    # behind the bricks lies mortar in their own darkest tone, and only the open hearth is black with soot
    arch = {}
    for x, y in v.px['arch']:
        arch.setdefault(y, []).append(x)
    hole = {y: max(zip(sorted(row), sorted(row)[1:]), key=lambda g: g[1] - g[0]) for y, row in arch.items() if len(row) > 1}
    soot = {(x, y) for x, y in v.px['core'] if y in hole and hole[y][0] < x < hole[y][1] and hole[y][1] - hole[y][0] > 8}
    core = dict(fix=lambda x, y: INK if way == 'cel' and (x, y) in soot else DEEP, mat=lambda x, y: M['SOOT'] if (x, y) in soot else M['BRICK'])
    v.put(f, mats, {**LOOK, 'core': {**LOOK['core'], **core}, 'flags': dict(face=(0, -1, .02), flat=True, top=BASE, off=lambda x, y: -1 * ((x, y) in front))})
    things.hands(f, v, 'smith')
    things.smith_face(f, v)
    if way == 'cel':
        door = Reference(__file__)['front']
        door.put(f, mats, FRONT, base=v.base + v.marks['lamp'][2] - door.marks['lamp'][2])
        f.planes = depth.split(f, ('smith', 'anvil'))
    hearth, lantern = LAMPS[hour]
    x, y, z = v.marks['fire']
    f.lamps.append(Lamp(x, y, z + v.base + 8, hearth, halo=0, free=20))
    if lantern:
        x, y, z = v.marks['lamp']
        f.lamps.append(Lamp(x, y, z + v.base + 2, lantern, halo=10, free=12))
    return f


def palette(hour='day', what='lift', way=''):
    """the tones that this picture really uses; both poses and every hour have their own set"""
    day, level = light(hour, way), 0
    keep = [day.tone(m, BASE) for m in (*air(hour).values(), M['FIRE'], M['FIRE2'], M['HOT'])] + [day.tone(M[n], s, level) for n in ('SKIN', 'RED', 'BEARD', 'STEEL', 'HIDE', 'LINEN') for s in (BRIGHT, LIGHT, BASE, SHADE, DEEP)]
    return palette_of([draw(hour, what, way).render()], 0 if way == 'cel' else .04, keep + [day.tone(M['SKIN'], INK)])
