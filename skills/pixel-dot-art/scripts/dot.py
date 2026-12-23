#!/usr/bin/env python3
"""Pixel 'dot' art generator -- fixed grid, five tones per material, clean dots.

Commands
  render   SCENE.json          draw a scene description in the house style
  pixelize IMAGE               convert any image (e.g. from an image model) to the grid/palette
  ramps                        show the named middle tones and their five-tone ramps,
                               or build the ramp of any color (--from)
  lint     IMAGE.png           check a finished sprite for orphan/stuck dots and L-corners
  dither-demo                  compare dithering modes on one ramp
  sheet    A.png B.png ...     contact sheet to compare variants
  dump     IMAGE.png           text map of the dots with coordinates

Pure Python 3 standard library. Pillow is used only if installed (to read
non-PNG inputs). Run `python3 dot.py <command> -h` for options.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotlib.palette import Palette, load_palette, SKILL_ROOT  # noqa: E402
from dotlib.materials import five_tones, scene_palette        # noqa: E402
from dotlib.render import SceneRenderer, merge_style          # noqa: E402
from dotlib import imageio as IO                              # noqa: E402
from dotlib.cleanup import lint                               # noqa: E402
from dotlib.color import hex_to_rgb                           # noqa: E402

STYLE_DIR = os.path.join(SKILL_ROOT, 'styles')


def load_style(spec):
    path = spec if os.path.exists(spec) else os.path.join(STYLE_DIR, f'{spec}.json')
    if not os.path.exists(path):
        avail = sorted(f[:-5] for f in os.listdir(STYLE_DIR) if f.endswith('.json'))
        raise SystemExit(f"style '{spec}' not found. available: {', '.join(avail)}")
    with open(path) as f:
        return merge_style(json.load(f))


def parse_size(s):
    if s is None:
        return None
    if 'x' in str(s).lower():
        w, h = str(s).lower().split('x')
        return int(w), int(h)
    return int(s), int(s)


def grid_size(args, style, scene_size=None):
    """Decide logical grid (W, H) and dot unit from base resolution / unit.

    base = output resolution in screen pixels, unit = screen pixels per dot.
    Logical grid = base / unit, so the dot size never changes inside a picture.
    """
    unit = args.unit or style.get('unit', 8)
    if scene_size or args.size:
        W, H = parse_size(args.size) if args.size else tuple(scene_size)
        if not args.unit:
            # keep the output at the base resolution: the largest whole number
            # of screen px per dot that fits (32 dots -> 16, 64 -> 8, 48 -> 10)
            base = args.base or style.get('base', 512)
            unit = max(1, base // W)
            if base % W:
                print(f'note: base {base} / {W} dots is not whole; using unit {unit} '
                      f'-> {W * unit}px', file=sys.stderr)
    else:
        base = args.base or style.get('base', 512)
        if base % unit:
            raise SystemExit(f'base {base} must be a multiple of unit {unit}')
        W = H = base // unit
    return W, H, unit


def save_outputs(out_dir, name, img, W, H, pal, unit, report):
    os.makedirs(out_dir, exist_ok=True)
    rgba = IO.to_rgba(img, pal)
    p1 = os.path.join(out_dir, f'{name}.png')
    IO.write_png(p1, W, H, rgba)
    UW, UH, up = IO.upscale(W, H, rgba, unit)
    p2 = os.path.join(out_dir, f'{name}@{unit}x.png')
    IO.write_png(p2, UW, UH, up)
    used = sorted({v for v in img if v is not None})
    PW, PH, pv = IO.preview(W, H, img, pal, unit, set(used))
    p3 = os.path.join(out_dir, f'{name}_preview.png')
    IO.write_png(p3, PW, PH, pv)
    report.update({
        'grid': [W, H], 'unit': unit, 'output_resolution': [UW, UH],
        'palette': pal.id, 'colors_used': [pal.names[i] for i in used],
        'files': {'sprite_1x': p1, 'upscaled': p2, 'preview': p3},
    })
    p4 = os.path.join(out_dir, f'{name}_report.json')
    report['files']['report'] = p4
    with open(p4, 'w') as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    return report


def cmd_render(args):
    with open(args.scene) as f:
        scene = json.load(f)
    style = load_style(args.style or scene.get('style', 'default'))
    if scene.get('style_overrides'):
        style = merge_style({**style, **scene['style_overrides']})
    pal = scene_palette(args.palette or scene.get('palette') or style['palette'], scene)
    W, H, unit = grid_size(args, style, scene.get('size'))
    img, report = SceneRenderer(scene, style, pal, W, H).run()
    name = args.name or scene.get('name') or os.path.splitext(os.path.basename(args.scene))[0]
    report = save_outputs(args.out, name, img, W, H, pal, unit, report)
    if hasattr(pal, 'slots'):       # materials with their own ramps
        save_colorings(args.out, name, img, W, H, pal, unit, report)
    elif scene.get('colorings'):
        print('note: a fixed palette has no ramps to swap; colorings are left out', file=sys.stderr)
    print(json.dumps(report, indent=1, ensure_ascii=False))


def save_colorings(out_dir, name, img, W, H, pal, unit, report):
    """One rendering, several ramps: every coloring reuses the same tone per dot."""
    report['materials'], report['moved_trims'] = pal.ramps, pal.moved
    looks = [pal] + [pal.recolored(c) for c in pal.colorings]
    if len(looks) > 1:
        report['colorings'] = {}
        for c, look in zip(pal.colorings, looks[1:]):
            r = save_outputs(out_dir, f'{name}_{c}', img, W, H, look, unit, {})
            report['colorings'][c] = {'files': r['files'], 'materials': look.ramps, 'moved_trims': look.moved}
        p = os.path.join(out_dir, f'{name}_colorings.png')
        IO.write_png(p, *IO.sheet([IO.upscale(W, H, IO.to_rgba(img, look), max(1, unit // 2)) for look in looks]))
        report['files']['colorings'] = p
    p = os.path.join(out_dir, f'{name}_palette.json')
    report['files']['palette'] = p
    for path, data in ((p, pal.as_json()), (report['files']['report'], report)):
        with open(path, 'w') as f:
            json.dump(data, f, indent=1, ensure_ascii=False)


def cmd_pixelize(args):
    from dotlib.pixelize import find_materials, pixelize
    style = load_style(args.style or 'default')
    pal = load_palette(args.palette or style['palette'])
    dither = args.dither or ('none' if style['dither']['mode'] == 'none' else 'bayer4')
    SW, SH, src = IO.read_image(args.image)
    if args.size:
        W, H = parse_size(args.size)
        if 'x' not in args.size.lower():
            H = max(1, round(SH * W / SW))
        unit = args.unit or style.get('unit', 8)
        if args.base:
            unit = max(1, args.base // W)
    else:
        unit_src = args.src_unit or max(1, SW // ((args.base or style.get('base', 512)) // (args.unit or style.get('unit', 8))))
        W, H = SW // unit_src, SH // unit_src
        unit = args.unit or style.get('unit', 8)
    if hasattr(pal, 'scene'):       # no fixed palette: take the middle tones from the image
        pal = pal.scene(find_materials(SW, SH, src))
    img, report = pixelize(SW, SH, src, W, H, pal, style, dither=dither, bg=args.bg,
                           outline=args.outline, stipple=not args.no_stipple,
                           keep_contrast=args.keep_contrast)
    name = args.name or os.path.splitext(os.path.basename(args.image))[0] + '_dot'
    report = save_outputs(args.out, name, img, W, H, pal, unit, report)
    if hasattr(pal, 'slots'):
        save_colorings(args.out, name, img, W, H, pal, unit, report)
    print(json.dumps(report, indent=1, ensure_ascii=False))


def cmd_ramps(args):
    if args.base_colors:
        rows = [five_tones(c) for c in args.base_colors]
        for r in rows:
            print(json.dumps(r))
        if args.out:
            px = [hex_to_rgb(c) + (255,) for r in rows for c in r]
            IO.write_png(args.out, *IO.upscale(5, len(rows), px, 24))
            print(f'wrote {args.out}  (dark -> light, the given color in the middle)')
        return
    pal = load_palette(args.palette or 'open')
    print(pal.describe())
    if args.out and hasattr(pal, 'named'):
        rows = [five_tones(c) for c in pal.named.values()]
        IO.write_png(args.out, *IO.upscale(5, len(rows), [hex_to_rgb(c) + (255,) for r in rows for c in r], 24))
        print(f'\nwrote {args.out}  (one row per name, dark -> light)')
    elif args.out:
        rows = []
        order = sorted(range(len(pal)), key=lambda k: pal.lab[k][0])
        maxlen = max(len(pal.ramp(i)[0]) for i in order)
        W, H = maxlen + 2, len(order)
        img = [None] * (W * H)
        for y, i in enumerate(order):
            img[y * W] = i
            r, b = pal.ramp(i)
            for k, c in enumerate(r):
                img[y * W + 2 + k] = c
        rgba = IO.to_rgba(img, pal)
        UW, UH, up = IO.upscale(W, H, rgba, 24)
        IO.write_png(args.out, UW, UH, up)
        print(f'\nwrote {args.out}  (col 1 = base color, then its ramp dark -> light)')


def image_palette(image, px, spec=None):
    """Palette to read a finished sprite with: the one asked for, the one saved
    next to it by render (name_palette.json), or simply the colors it has."""
    if spec:
        return load_palette(spec)
    saved = os.path.splitext(image)[0] + '_palette.json'
    if os.path.exists(saved):
        return load_palette(saved)
    return Palette({'id': 'image', 'colors': ['#%02x%02x%02x' % c for c in
                                              sorted({tuple(c[:3]) for c in px if c[3] >= 128})]})


def cmd_lint(args):
    W, H, px = IO.read_image(args.image)
    pal = image_palette(args.image, px, args.palette)
    idx = {c: i for i, c in enumerate(pal.rgb)}
    img, off = [], 0
    for c in px:
        if c[3] < 128:
            img.append(None)
        elif tuple(c[:3]) in idx:
            img.append(idx[tuple(c[:3])])
        else:
            off += 1
            img.append(pal.nearest(__import__('dotlib.color', fromlist=['x']).rgb_to_oklab(c)))
    # without the render mask, treat the darkest quarter of the palette as line
    # colors (outlines step diagonally on purpose) unless told otherwise
    if args.line_colors:
        outline_vals = {pal.index(c) for c in args.line_colors.split(',')}
    else:
        Ls = sorted(l[0] for l in pal.lab)
        outline_vals = {i for i in range(len(pal)) if pal.lab[i][0] <= Ls[len(Ls) // 4]}
    rep = lint(img, W, H, line_values=frozenset(outline_vals))
    rep['off_palette_pixels'] = off
    rep['colors_used'] = sorted({pal.names[v] for v in img if v is not None})
    rep['note'] = ('standalone check (no render mask): stipple/dither dots count as orphans and '
                   'line junctions of two different line colors can count as l_corners. '
                   'Judge those by eye; the render report is authoritative for rendered sprites.')
    print(json.dumps(rep, indent=1, ensure_ascii=False))


def cmd_dither_demo(args):
    from dotlib import dither as D
    pal = load_palette(args.palette or 'db16')
    ramp, _ = pal.ramp(args.color or 'blue')
    modes = ['none', 'checker', 'bayer2', 'bayer4', 'bayer8', 'floyd', 'atkinson']
    W, band = 96, 12
    H = band * len(modes)
    img = [None] * (W * H)
    labs = [pal.lab[c] for c in ramp]
    for m, mode in enumerate(modes):
        err = [[0.0] * (W + 3) for _ in range(band + 3)]
        for yy in range(band):
            y = m * band + yy
            for x in range(W):
                v = x / (W - 1) * (len(ramp) - 1)        # continuous ramp position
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
                    f = v - lo
                    img[y * W + x] = ramp[lo + 1] if D.pick_upper(mode, f, x, y) else ramp[lo]
    rgba = IO.to_rgba(img, pal)
    UW, UH, up = IO.upscale(W, H, rgba, args.unit)
    IO.write_png(args.out, UW, UH, up)
    print(f'wrote {args.out}\nrows (top -> bottom): ' + ', '.join(modes))


def cmd_dump(args):
    """Print a sprite as text: one character per palette index, '.' = clear,
    with column/row numbers -- for reading exact dot coordinates."""
    from dotlib.color import rgb_to_oklab
    W, H, px = IO.read_image(args.image)
    pal = image_palette(args.image, px, args.palette)
    idx = {c: i for i, c in enumerate(pal.rgb)}
    x0, y0, x1, y1 = 0, 0, W, H
    if args.region:
        x0, y0, x1, y1 = (int(v) for v in args.region.split(','))
    digits = '0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ' + '?' * len(pal)
    print('    ' + ''.join(str((x // 10) % 10) if x % 10 == 0 else ' ' for x in range(x0, x1)))
    print('    ' + ''.join(str(x % 10) for x in range(x0, x1)))
    used = set()
    for y in range(y0, y1):
        row = []
        for x in range(x0, x1):
            c = px[y * W + x]
            if c[3] < 128:
                row.append('.')
                continue
            i = idx.get(tuple(c[:3]))
            if i is None:
                i = pal.nearest(rgb_to_oklab(c))
            used.add(i)
            row.append(digits[i])
        print(f'{y:3d} ' + ''.join(row))
    print('legend: ' + ', '.join(f'{digits[i]}={pal.names[i]}' for i in sorted(used)))


def cmd_sheet(args):
    """Put several PNGs side by side (e.g. variants of one sprite) to compare."""
    ims = []
    for f in args.images:
        w, h, px = IO.read_image(f)
        if args.scale > 1:
            w, h, px = IO.upscale(w, h, px, args.scale)
        ims.append((w, h, px))
    W, H, out = IO.sheet(ims)
    IO.write_png(args.out, W, H, out)
    print(f'wrote {args.out} ({W}x{H}): ' + ', '.join(os.path.basename(f) for f in args.images))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def common(p):
        p.add_argument('--out', default='out', help='output directory (default: out)')
        p.add_argument('--style', help='style name in styles/ or a json path (default: default)')
        p.add_argument('--palette', help='fixed palette, only when asked for: db16, pico8, sweetie16, endesga16 or a json/.hex path')
        p.add_argument('--base', type=int, help='output resolution (px) the grid is measured against')
        p.add_argument('--unit', type=int, help='screen px per dot (base / unit = grid size)')
        p.add_argument('--size', help='logical grid, e.g. 64 or 64x48 (overrides base/unit grid)')
        p.add_argument('--name', help='output file stem')

    p = sub.add_parser('render', help='render a scene json')
    p.add_argument('scene')
    common(p)
    p.set_defaults(fn=cmd_render)

    p = sub.add_parser('pixelize', help='convert an image to the dot grid + palette')
    p.add_argument('image')
    common(p)
    p.add_argument('--src-unit', type=int, help='source px per dot, if the input already is upscaled pixel art')
    p.add_argument('--dither', help='none|checker|bayer2|bayer4|bayer8|floyd|atkinson '
                                    '(default: none; bayer4 in styles that dither)')
    p.add_argument('--bg', default='auto', help='auto: make a uniform border color transparent | none')
    p.add_argument('--outline', action='store_true', help='add a 1-dot selective outline around the sprite')
    p.add_argument('--no-stipple', action='store_true', help='do not stipple large flat areas')
    p.add_argument('--keep-contrast', type=float, default=0.18,
                   help='isolated dots this different (OKLab) from their surroundings are kept as details')
    p.set_defaults(fn=cmd_pixelize)

    p = sub.add_parser('ramps', help='print / draw the palette ramps')
    p.add_argument('--palette')
    p.add_argument('--from', dest='base_colors', nargs='+', metavar='HEX',
                   help="middle color(s) of a material, e.g. '#8f2433': print the five tones built from each")
    p.add_argument('--out', help='optional png swatch')
    p.set_defaults(fn=cmd_ramps)

    p = sub.add_parser('lint', help='check a sprite png for stray dots')
    p.add_argument('image')
    p.add_argument('--palette')
    p.add_argument('--line-colors', help='comma list of palette colors used for lines/outlines')
    p.set_defaults(fn=cmd_lint)

    p = sub.add_parser('dither-demo', help='compare dithering modes on a ramp')
    p.add_argument('--palette')
    p.add_argument('--color', help='base color whose ramp is used (default blue)')
    p.add_argument('--unit', type=int, default=6)
    p.add_argument('--out', default='dither_demo.png')
    p.set_defaults(fn=cmd_dither_demo)

    p = sub.add_parser('dump', help='print a sprite as a text map with coordinates')
    p.add_argument('image')
    p.add_argument('--palette')
    p.add_argument('--region', help='x0,y0,x1,y1 crop')
    p.set_defaults(fn=cmd_dump)

    p = sub.add_parser('sheet', help='contact sheet of several pngs, left to right')
    p.add_argument('images', nargs='+')
    p.add_argument('--scale', type=int, default=1, help='integer upscale for 1x sprites')
    p.add_argument('--out', default='sheet.png')
    p.set_defaults(fn=cmd_sheet)

    args = ap.parse_args()
    args.fn(args)


if __name__ == '__main__':
    main()
