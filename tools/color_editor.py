#!/usr/bin/env python3
"""The color editor: one page on which the maintainer moves the numbers of ramps.RED and the materials' colors and sees the pictures change.

  python3 tools/color_editor.py [out.html]        write the page (default: out/color_editor.html)
  python3 tools/color_editor.py apply FILE        put settings from the page into the skill (- = read them from the input)

The page holds each picture as a map of dots, each dot a material and a tone, and computes the colors itself with the same formulas as
scripts/dotlib/ramps.py (tools/color_editor.html; keep the two alike). It gives its settings as text; opened as an artifact it also sends them to Claude
and shows settings that Claude sends back. `apply` finds the settings in such a text, writes the line `RED = ...` in ramps.py and the line `CEL = ...`
in examples/things.py, and leaves the default way alone. The simple way merges no look-alike colors, so a painted picture has exactly the colors of the page.
"""
import json
import math
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'pixel-dot-art')
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(SKILL, 'scripts'), os.path.join(SKILL, 'examples')]

import forge                                     # noqa: E402
import things                                    # noqa: E402
from dotlib import ramps                         # noqa: E402
from dotlib.lit import N8, rgb                   # noqa: E402
from dotlib.color import rgb_to_hex              # noqa: E402

ORDER, GAP = ('smith', 'potion', 'mushroom', 'knight', 'slime', 'apple', 'chest'), 10
SCENES = (('forge', '대장간'), ('blow', '내려치기'), ('things', '인물과 소품'))
NAMES = {'SKIN': '피부', 'HAIR': '갈색 머리', 'BEARD': '붉은 수염', 'LINEN': '흰 셔츠', 'RED': '붉은 천', 'BLUE': '푸른 천, 보석', 'WINE': '자주 (방패, 물약)', 'HIDE': '가죽 앞치마', 'DARK': '짙은 가죽',
         'STEEL': '강철', 'IRON': '무쇠', 'DENIM': '청바지', 'GOLD': '금', 'WOOD': '나무', 'PALE': '나무 단면', 'JELLY': '슬라임', 'LEAF': '잎', 'GLASS': '유리', 'SOOT': '그을음, 숯',
         'HOT': '달군 쇠', 'WHITE': '눈과 반짝임', 'BRICK': '벽돌', 'KEYSTONE': '아궁이 아치', 'STONE': '돌', 'SOIL': '흙', 'PLASTER': '회벽', 'TIMBER': '기둥과 들보', 'CLAY': '항아리',
         'FIRE': '불꽃 바깥', 'FIRE2': '불꽃 안쪽', 'SKY': '하늘', 'HILL': '언덕', 'WATER': '물', 'LAMP': '등불', 'INK': '눈동자와 틈'}


def everything():
    air = forge.air('day')
    return {**forge.M, **{'LAMP' if n == 'GLASS' else n: m for n, m in air.items()}}


def dots(f):
    """{(x, y): (name, tone)} of a painted frame; tone 0 = a color that no light changes, 1-5 = dark to light, .5 = the darkest of outlines"""
    names = {m.color: n for n, m in reversed(list(everything().items()))}                                # two materials of one color count as one
    seen, tone = [], f.day.tone

    def watch(m, step, level=0):
        c = tone(m, step, level)
        if m.flat:
            code = (names[m.color], 0)
        elif step <= 0:
            code = ('INK', 0)
        else:                                                                # by day a lamp lifts the dark tones by one (Day.tone)
            code = (names[m.color], step + (level > 2 and step in (2, 3)))
        seen.append((rgb(c), code))
        return c
    f.day.tone = watch
    pic = f.render()
    first = dict(zip(f.tones, seen))
    out = {}
    for (x, y), c in pic.items():
        was, code = first[x, y]
        if was != c:                                                         # render() gave a lone dot the color of its neighbors
            code = next(k for w, k in (first[q] for q in ((x + a, y + b) for a, b in N8) if q in first) if w == c)
        out[x, y] = code
    return out


def scene(name):
    if name != 'things':
        f = forge.draw('day', 'lift' if name == 'forge' else 'blow', 'cel')
        return f.w, f.h, dots(f)
    frames = things.draw('all', 'cel')
    out, x0, high = {}, GAP, max(f.h for f in frames.values()) + 2 * GAP
    for n in ORDER:
        d = dots(frames[n])
        left, right, low = min(x for x, _ in d), max(x for x, _ in d), max(y for _, y in d)
        out.update({(x - left + x0, y + high - GAP - 1 - low): code for (x, y), code in d.items()})
        x0 += right - left + 1 + GAP
    return x0, high, out


FULL = (.75, .6, .42, .08, .04)                  # the pull of the five tones at 100 %, as in the page


def number(v):
    return re.sub(r'^(-?)0\.', r'\1.', f'{math.floor(v * 1000 + .5) / 1000:g}')


def apply(text):
    """Write settings into the skill. text: what the page's copy button gives, or JSON with the settings (also under "settings")."""
    s = json.loads(text[text.index('{'):text.rindex('}') + 1])
    s = s.get('settings', s)
    n = {k: float(s[k]) for k in ('red', 'reds', 'hue', 'green', 'light', 'contrast', 'white', 'top', 'cool', 'sat')}
    known = everything()
    for name, color in s['mats'].items():
        if not re.fullmatch('#[0-9a-f]{6}', color) or name not in known and name != 'INK':
            raise SystemExit(f'not a material and its color: {name} {color}')
    bits = [f"{number(n['hue'] % 360)}, ({', '.join(number(p * n['red'] / 100) for p in FULL)})", f"dim=({number(.5 + n['light'] / 100 - n['contrast'] / 200)}, {number(n['contrast'] / 100)})"]
    bits += [f'{k}={number(n[k] / 100)}' for k, usual in (('sat', 100), ('reds', 100), ('cool', 0), ('green', 0), ('white', 0), ('top', 95)) if n[k] != usual]
    cel = ', '.join(f"'{k}': '{s['mats'][k]}'" for k in NAMES if k in s['mats'])
    for path, start, line in ((os.path.join(SKILL, 'scripts', 'dotlib', 'ramps.py'), 'RED = ', f"RED = Curve({', '.join(bits)})"),
                              (os.path.join(SKILL, 'examples', 'things.py'), 'CEL = ', f'CEL = {{{cel}}}')):
        old = open(path, encoding='utf-8').read()
        new, found = re.subn(f'(?m)^{start}.*$', lambda _: line, old)
        if found != 1:
            raise SystemExit(f'{path}: {found} lines begin with {start!r}')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(new)
        print(line)


def main():
    if sys.argv[1:2] == ['apply']:
        return apply(sys.stdin.read() if sys.argv[2] == '-' else open(sys.argv[2], encoding='utf-8').read())
    with ProcessPoolExecutor(3) as pool:
        got = list(pool.map(scene, [n for n, _ in SCENES]))
    codes = sorted({c for _, _, d in got for c in d.values()})
    at, pics = {c: i for i, c in enumerate(codes)}, []
    for (name, label), (w, h, d) in zip(SCENES, got):
        runs, last = [], None                                                # runs of equal dots: [code, length, code, length ...]; -1 = empty
        for y in range(h):
            for x in range(w):
                c = at[d[x, y]] if (x, y) in d else -1
                if c == last:
                    runs[-1] += 1
                else:
                    runs += [c, 1]
                    last = c
        pics.append({'id': name, 'name': label, 'w': w, 'h': h, 'runs': runs})
    mats, known = {}, everything()
    for n in sorted({n for n, _ in codes}, key=list(NAMES).index):
        m = known.get(n)
        mats[n] = {'name': NAMES[n], 'hex': rgb_to_hex(m.color if m else forge.DAYS['day'].ink), 'kind': m.kind if m and not m.flat else 'flat'}
    c = ramps.RED
    data = {'codes': codes, 'pics': pics, 'mats': mats, 'spacing': ramps.SPACING, 'shift': ramps.SHIFT, 'now': things.CEL,
            'red': {k: getattr(c, k) for k in ('hue', 'pull', 'tint', 'dim', 'sat', 'reds', 'cool', 'green', 'white', 'top')}}
    page = open(os.path.join(ROOT, 'tools', 'color_editor.html'), encoding='utf-8').read()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'color_editor.html')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(page.replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':'))))
    print(out, os.path.getsize(out), 'bytes', len(codes), 'colors')


if __name__ == '__main__':
    main()
