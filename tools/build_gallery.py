#!/usr/bin/env python3
"""Rebuild the pictures in assets/ that the READMEs show, from the skill's examples.

  python3 tools/build_gallery.py            # draw them from the saved models (examples/*.ref)
  python3 tools/build_gallery.py --models   # build the models again first (needs Chrome)
"""
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'pixel-dot-art')
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(SKILL, 'scripts'), os.path.join(SKILL, 'examples')]

import forge                                     # noqa: E402
import things                                    # noqa: E402
from dotlib import imageio as IO                 # noqa: E402
from dotlib.lit import palette_of, rgb           # noqa: E402

ASSETS = os.path.join(ROOT, 'assets')
ORDER, GAP = ('smith', 'potion', 'mushroom', 'knight', 'slime', 'apple', 'chest'), 14     # things.png: side by side on one line of ground


def save(name, w, h, pic, unit, bg='#d6e2e8'):
    px = [(*pic.get((x, y), rgb(bg)), 255) for y in range(h) for x in range(w)]
    IO.write_png(os.path.join(ASSETS, name), *IO.upscale(w, h, px, unit))
    print(name, w * unit, h * unit, len(set(pic.values())), 'colors')


def models():
    """build both models at the same time; the clay and the black figure of the smith are kept for model.png"""
    with tempfile.TemporaryDirectory() as out:
        runs = [subprocess.Popen([sys.executable, os.path.join(SKILL, 'scripts', 'dot.py'), 'model', os.path.join(SKILL, 'examples', n + '.js'), '--out', out]) for n in ('things', 'forge')]
        if any([p.wait() for p in runs]):
            raise SystemExit('a model could not be built')
        return IO.read_image(os.path.join(out, 'things_smith_model.png'))


def steps(clay, w, h, pic):
    """model.png: the model in clay, its black figure, and the dots drawn from it, side by side"""
    W, H, px = clay
    unit, bg = H // h, (*rgb('#d6e2e8'), 255)
    dots = [(*pic[x, y], 255) if (x, y) in pic else bg for y in range(h) for x in range(w)]
    dw, dh, dots = IO.upscale(w, h, dots, unit)
    rows = [[*px[y * W:(y + 1) * W], *[(255, 255, 255, 255)] * 8, *dots[y * dw:(y + 1) * dw]] for y in range(min(H, dh))]
    IO.write_png(os.path.join(ASSETS, 'model.png'), len(rows[0]), len(rows), [q for r in rows for q in r])
    print('model.png', len(rows[0]), len(rows))


def hour_picture(hour):
    save('forge.png' if hour == 'day' else f'forge_{hour}.png', forge.W, forge.H, forge.draw(hour).render(forge.palette(hour)), 4)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    clay = models() if '--models' in sys.argv[1:] else None
    with ProcessPoolExecutor() as pool:                                  # the three hours at the same time
        list(pool.map(hour_picture, ('day', 'golden', 'night')))
    frames = things.draw()
    colors = palette_of([f.render() for f in frames.values()], keep=[things.DAY.tone(*k) for k in things.KEEP])
    pics = {n: f.render(colors) for n, f in frames.items()}
    if clay:
        steps(clay, frames['smith'].w, frames['smith'].h, pics['smith'])
    ground, x0, sheet = max(max(y for _, y in p) - min(y for _, y in p) for p in pics.values()) + 6, GAP // 2, {}
    for n in ORDER:
        left, right, foot = min(x for x, _ in pics[n]), max(x for x, _ in pics[n]), max(y for _, y in pics[n])
        sheet.update({(x - left + x0, y - foot + ground): c for (x, y), c in pics[n].items()})
        x0 += right - left + 1 + GAP
    save('things.png', x0 - GAP // 2, ground + 6, sheet, 3)


if __name__ == '__main__':
    main()
