"""A workshop with a smith at work: the reference picture of the lit style (dotlib/lit.py), drawn from the reference model in forge.js.

Light in one sentence: a warm afternoon sun comes over our left shoulder, cool daylight fills the shade, and the hearth adds its own orange light.
Planes, far to near: hills and sky in the window | the wall and its tools | hearth and bench | the smith at the anvil | water butt, lantern, beam.

  dot.py model forge.js              build the model again after a change of forge.js or things.js (needs Chrome)
  dot.py paint forge.py              afternoon, the hammer lifted
  dot.py paint forge.py draw golden  the hour before sunset;  draw night: hearth and lantern only
  dot.py paint forge.py draw day blow     the same place at the moment of the blow
"""
import things
from dotlib.lit import BASE, DAYS, INK, LIGHT, SHADE, Frame, Lamp, Mat, palette_of, rgb
from dotlib.model import Reference

W, H = 320, 180
M = {**things.M, 'BRICK': Mat('#b0604a'), 'KEYSTONE': Mat('#c39c7c'), 'STONE': Mat('#a09a9c'), 'SOIL': Mat('#5f5058'), 'PLASTER': Mat('#d6b88c'), 'TIMBER': Mat('#7c523c'), 'CLAY': Mat('#b87a50'),
     'COAL': Mat('#40343c'), 'FIRE': Mat('#ff8a30', flat=True), 'FIRE2': Mat('#ffdc64', flat=True)}
# what shows other light and not its own surface: a colour for each hour
AIR = {'day': {'SKY': '#a6dcf4', 'HILL': '#94c86c', 'WATER': '#6cb4cc', 'GLASS': '#ffe8a0'}, 'golden': {'SKY': '#ffcf8a', 'HILL': '#b88a5c', 'WATER': '#6cb4cc', 'GLASS': '#ffe8a0'},
       'night': {'SKY': '#26386e', 'HILL': '#1c2c50', 'WATER': '#2c4a78', 'GLASS': '#ffd070'}}
# colour, reach of the hearth and of the lantern
LAMPS = {'day': (((1.15, .46, .12), 135), None), 'golden': (((1.3, .52, .14), 150), ((.4, .26, .1), 120)), 'night': (((1.9, .84, .24), 200), ((.9, .60, .26), 120))}
DEEP_THINGS = {'hood': 70, 'hoodrim': 70, 'bricks': 70, 'core': 70, 'arch': 60, 'chimney': 60, 'flue': 60, 'butt': 30, 'lintel': 12, 'bench': 8}      # how deep a shadow they throw
LINED = ('butt', 'jug', 'crate', 'bench', 'ingots', 'lantern', 'hood', 'hoodrim')
LOOK = {**things.LOOK, **{k: dict(thick=v, line=k in LINED) for k, v in DEEP_THINGS.items()}, 'jug': dict(line=True), 'crate': dict(line=True), 'ingots': dict(line=True), 'lantern': dict(line=True)}
LOOK['butt'] = dict(thick=30, line=True, fold=.5)


def draw(hour='day', what='lift'):
    v, mats = Reference(__file__)[what], {**M, **{n: Mat(c, flat=True) for n, c in AIR[hour].items()}}
    f = Frame(v.w, v.h, DAYS[hour])
    # a joint in the floor is the front edge of the next stone: it stays dark, and all the rest lies flat
    front = {q for q, p in v.px['flags'].items() if p[0][2] > .45}
    v.put(f, mats, {**LOOK, 'flags': dict(face=(0, -1, .02), off=lambda x, y: -2 * ((x, y) in front))})
    things.hands(f, v, 'smith', M['SKIN'])
    things.smith_face(f, v)
    fire, lantern = LAMPS[hour]
    x, y, z = v.marks['fire']
    f.lamps.append(Lamp(x, y, z + v.base + 8, *fire, halo=0, free=20))
    if lantern:
        x, y, z = v.marks['lamp']
        f.lamps.append(Lamp(x, y, z + v.base + 2, *lantern, halo=10, free=12))
    return f


def palette(hour='day', what='lift'):
    """the few colours that this light really makes; both poses and every hour have their own set"""
    keep = [rgb(c) for c in AIR[hour].values()] + [rgb(M[n].color) for n in ('FIRE', 'FIRE2', 'HOT')] + [DAYS[hour].tone(M[n], s) for n in ('SKIN', 'RED', 'BEARD', 'STEEL', 'IRON', 'HIDE') for s in (LIGHT, BASE, SHADE)]
    return palette_of([draw(hour, what).render()], .048, keep + [DAYS[hour].tone(M['EYE'], INK)])
