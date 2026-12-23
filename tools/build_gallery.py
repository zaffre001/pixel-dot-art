#!/usr/bin/env python3
"""Rebuild the pictures in assets/ that the READMEs show, from the skill's examples.

  python3 tools/build_gallery.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'pixel-dot-art')
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(SKILL, 'scripts'), os.path.join(SKILL, 'examples')]

import forge                                     # noqa: E402
import things                                    # noqa: E402
from dotlib import imageio as IO                 # noqa: E402
from dotlib.lit import palette_of, rgb           # noqa: E402

ASSETS = os.path.join(ROOT, 'assets')
PLACES = {'knight': (4, 16), 'smith': (76, 6), 'potion': (170, 4), 'mushroom': (202, 12), 'apple': (240, 12), 'slime': (172, 50), 'chest': (222, 54)}


def save(name, w, h, pic, unit, bg='#d6e2e8'):
    px = [(*pic.get((x, y), rgb(bg)), 255) for y in range(h) for x in range(w)]
    IO.write_png(os.path.join(ASSETS, name), *IO.upscale(w, h, px, unit))
    print(name, w * unit, h * unit, len(set(pic.values())), 'colors')


def main():
    os.makedirs(ASSETS, exist_ok=True)
    for hour, name in (('day', 'forge.png'), ('golden', 'forge_golden.png'), ('night', 'forge_night.png')):
        save(name, forge.W, forge.H, forge.draw(hour).render(forge.palette(hour)), 4)
    frames = things.draw()
    colors = palette_of([f.render() for f in frames.values()], keep=[things.DAY.tone(*k) for k in things.KEEP])
    sheet = {(x + PLACES[n][0], y + PLACES[n][1]): c for n, f in frames.items() for (x, y), c in f.render(colors).items()}
    save('things.png', 274, 102, sheet, 5)


if __name__ == '__main__':
    main()
