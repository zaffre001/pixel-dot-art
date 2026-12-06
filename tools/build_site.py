#!/usr/bin/env python3
"""Rebuild the GitHub Pages assets in docs/ from the skill's examples.

  python3 tools/build_site.py

Renders every example to docs/assets/sprites/<name>.png (1x), the dither
comparison, a pixelize before/after pair, and rewrites the generated blocks
of docs/index.html and docs/en/index.html (between <!-- GEN:xxx --> ... <!-- /GEN:xxx --> markers).
"""
import html
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'pixel-dot-art')
sys.path.insert(0, os.path.join(SKILL, 'scripts'))

from dot import load_style                      # noqa: E402
from dotlib.palette import load_palette         # noqa: E402
from dotlib.render import SceneRenderer, merge_style  # noqa: E402
from dotlib.pixelize import pixelize            # noqa: E402
from dotlib import imageio as IO                # noqa: E402
from dotlib import dither as D                  # noqa: E402

DOCS = os.path.join(ROOT, 'docs')
ASSETS = os.path.join(DOCS, 'assets')
SPRITES = os.path.join(ASSETS, 'sprites')

# the request each example answers (shown as the card caption): name, ko, en, scale
EXAMPLES = [
    ('knight', '기사 캐릭터 도트 그려줘. 파란 갑옷에 빨간 망토, 칼 들고 서 있는 모습으로.',
     'Draw a pixel-art knight in blue armor with a red cape, standing with a sword.', 6),
    ('apple', 'RPG 인벤토리에 넣을 빨간 사과 아이콘을 32×32 도트로. 잎사귀 하나 달린 걸로.',
     'A 32×32 red apple icon for an RPG inventory, with one leaf.', 10),
    ('slime', '귀여운 초록 슬라임 몬스터', 'A cute green slime monster', 7),
    ('chest', '금테 두른 나무 보물상자', 'A wooden treasure chest with gold trim', 7),
    ('potion', '빨간 물약이 든 유리병 아이템', 'A glass bottle item with red potion inside', 10),
    ('mushroom', '빨간 독버섯 캐릭터', 'A red toadstool character', 10),
    ('hills', '해 뜬 언덕 풍경 — 하늘은 디더 그라데이션, 풀밭은 점묘',
     'Hills at sunrise — dithered sky gradient, stippled grass', 8),
]

# docs pages that carry the generated blocks: (path, language, prefix to docs/)
PAGES = [('index.html', 'ko', ''), (os.path.join('en', 'index.html'), 'en', '../')]

TEXT = {
    'ko': {'alt': '{} 도트 그림', 'dots': '도트', 'colors': '색', 'dither': '디더', 'stipple': '점묘',
           'clean': '잡픽셀 0', 'dirty': '검사 실패', 'src': '장면 JSON 보기', 'base': '기본'},
    'en': {'alt': 'pixel art: {}', 'dots': 'dots', 'colors': ' colors', 'dither': 'dither', 'stipple': 'stipple',
           'clean': '0 stray pixels', 'dirty': 'lint failed', 'src': 'View scene JSON', 'base': 'base'},
}


def render_example(name):
    with open(os.path.join(SKILL, 'examples', f'{name}.json')) as f:
        scene = json.load(f)
    style = load_style(scene.get('style', 'default'))
    if scene.get('style_overrides'):
        style = merge_style({**style, **scene['style_overrides']})
    pal = load_palette(scene.get('palette') or style['palette'])
    W, H = scene['size']
    img, rep = SceneRenderer(scene, style, pal, W, H).run()
    IO.write_png(os.path.join(SPRITES, f'{name}.png'), W, H, IO.to_rgba(img, pal))
    used = sorted({v for v in img if v is not None})
    return {'w': W, 'h': H, 'colors': len(used), 'orphan': rep['orphan_dots'],
            'stuck': rep['stuck_dots'], 'lcorner': rep['l_corners'],
            'dither': rep['dither_dots'], 'stipple': rep['stipple_dots']}


def gallery_html(stats, lang='ko', prefix=''):
    t = TEXT[lang]
    out = []
    for name, ko, en, scale in EXAMPLES:
        prompt = ko if lang == 'ko' else en
        s = stats[name]
        clean = s['orphan'] == 0 and s['stuck'] == 0 and s['lcorner'] == 0
        extra = []
        if s['dither']:
            extra.append(f"{t['dither']} {s['dither']}")
        if s['stipple']:
            extra.append(f"{t['stipple']} {s['stipple']}")
        wide = ' wide' if s['w'] > s['h'] else ''
        src = f'{prefix}assets/sprites/{name}.png'
        out.append(f'''      <figure class="card{wide}" style="--w:{s['w']};--h:{s['h']};--s:{scale}">
        <div class="stage"><img class="sprite" src="{src}" alt="{html.escape(t['alt'].format(name))}" width="{s['w'] * scale}" height="{s['h'] * scale}" loading="lazy"><span class="grid" aria-hidden="true"></span></div>
        <figcaption>
          <q>{html.escape(prompt)}</q>
          <div class="meta"><img class="one" src="{src}" alt="" width="{s['w']}" height="{s['h']}"><span>{s['w']}×{s['h']} {t['dots']} · {s['colors']}{t['colors']}{(' · ' + ' · '.join(extra)) if extra else ''}</span><span class="badge {'ok' if clean else 'bad'}">{t['clean'] if clean else t['dirty']}</span></div>
          <a class="src" href="https://github.com/zaffre001/pixel-dot-art/blob/main/skills/pixel-dot-art/examples/{name}.json">{t['src']}</a>
        </figcaption>
      </figure>''')
    return '\n'.join(out)


def ramps_html(pal, lang='ko'):
    rows = []
    # pad on the left so every base color sits in the same column
    lead = max(pal.ramp(i)[1] for i in range(len(pal)))
    for i in sorted(range(len(pal)), key=lambda k: pal.lab[k][0]):
        r, b = pal.ramp(i)
        cells = ['<span class="sw gap"></span>'] * (lead - b)
        for n, c in enumerate(r):
            off = n - b
            label = TEXT[lang]['base'] if off == 0 else f'{off:+d}'
            cells.append(f'<span class="sw{" base" if off == 0 else ""}" style="background:{pal.hex[c]}" '
                         f'title="{pal.names[c]} {pal.hex[c]} ({label})"></span>')
        rows.append(f'        <div class="ramp"><code>{pal.names[i]}</code><div class="sws">{"".join(cells)}</div></div>')
    return '\n'.join(rows)


def palette_strip(pal):
    return '\n'.join(f'        <span class="chip" style="background:{h}" title="{n} {h}"><i>{n}</i></span>'
                     for n, h in zip(pal.names, pal.hex))


def dither_demo(pal):
    ramp, _ = pal.ramp('blue')
    modes = ['none', 'checker', 'bayer2', 'bayer4', 'bayer8', 'floyd', 'atkinson']
    W, band = 120, 10
    H = band * len(modes)
    img = [None] * (W * H)
    for m, mode in enumerate(modes):
        err = [[0.0] * (W + 3) for _ in range(band + 3)]
        for yy in range(band):
            y = m * band + yy
            for x in range(W):
                v = x / (W - 1) * (len(ramp) - 1)
                if mode in D.ERROR_MODES:
                    v2 = v + err[yy][x]
                    k = max(0, min(len(ramp) - 1, int(round(v2))))
                    e = v2 - k
                    for (dx, dy), w in D.KERNELS[mode]:
                        if 0 <= x + dx < W and yy + dy < band + 2:
                            err[yy + dy][x + dx] += e * w
                    img[y * W + x] = ramp[k]
                else:
                    lo = min(int(v), len(ramp) - 2)
                    img[y * W + x] = ramp[lo + 1] if D.pick_upper(mode, v - lo, x, y) else ramp[lo]
    IO.write_png(os.path.join(ASSETS, 'dither.png'), W, H, IO.to_rgba(img, pal))


def pixelize_demo(pal, style):
    """A smooth 'painted' source (shaded ball + flat block) -> 64x64 dots."""
    S = 384
    px = []
    for y in range(S):
        for x in range(S):
            c = (250, 250, 248)
            if 30 <= x < 172 and 225 <= y < 360:
                c = (70, 110, 200)
            dx, dy = (x - 248) / 105, (y - 165) / 105
            r2 = dx * dx + dy * dy
            if r2 <= 1:
                nz = math.sqrt(1 - r2)
                v = 0.42 + 0.58 * max(0.0, dx * -0.5 + dy * -0.6 + nz * 0.62)
                c = (int(220 * v + 20), int(60 * v + 10), int(60 * v + 15))
            # eyes: 1x2 dots each once the 384px source is sampled down to 64 (6px cells)
            if 144 <= y < 156 and (222 <= x < 228 or 270 <= x < 276):
                c = (15, 10, 25)
            px.append(c + (255,))
    IO.write_png(os.path.join(ASSETS, 'pixelize_source.png'), S, S, px)
    img, rep = pixelize(S, S, px, 64, 64, pal, style, dither='bayer4', bg='auto', outline=True)
    IO.write_png(os.path.join(ASSETS, 'pixelize_result.png'), 64, 64, IO.to_rgba(img, pal))
    return rep


def inject(page, key, body):
    start, end = f'<!-- GEN:{key} -->', f'<!-- /GEN:{key} -->'
    a, b = page.index(start) + len(start), page.index(end)
    return page[:a] + '\n' + body + '\n      ' + page[b:]


def main():
    os.makedirs(SPRITES, exist_ok=True)
    style = load_style('default')
    pal = load_palette('db16')
    stats = {name: render_example(name) for name, *_ in EXAMPLES}
    dither_demo(pal)
    prep = pixelize_demo(pal, style)
    # pre-upscaled gallery for the README (GitHub would blur a scaled 1x image)
    bg = (20, 12, 28, 255)  # DB16 black
    ims = []
    for name, scale in (('knight', 6), ('slime', 8), ('chest', 8), ('apple', 12)):
        w, h, px = IO.read_image(os.path.join(SPRITES, f'{name}.png'))
        px = [c if c[3] >= 128 else bg for c in px]
        ims.append(IO.upscale(w, h, px, scale))
    IO.write_png(os.path.join(ASSETS, 'readme_gallery.png'), *IO.sheet(ims, gap=24, bg=bg))
    for rel, lang, prefix in PAGES:
        idx = os.path.join(DOCS, rel)
        with open(idx, encoding='utf-8') as f:
            page = f.read()
        page = inject(page, 'gallery', gallery_html(stats, lang, prefix))
        page = inject(page, 'ramps', ramps_html(pal, lang))
        page = inject(page, 'palette', palette_strip(pal))
        with open(idx, 'w', encoding='utf-8') as f:
            f.write(page)
    for k, v in stats.items():
        print(f'{k:9} {v}')
    print('pixelize', {k: prep[k] for k in ('orphan_dots', 'stuck_dots', 'l_corners')})


if __name__ == '__main__':
    main()
