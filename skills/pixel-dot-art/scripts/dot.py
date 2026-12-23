#!/usr/bin/env python3
"""Pixel 'dot' art generator -- fixed grid, five tones for each material placed by its form, clean dots.

Commands
  model    MODEL.js            build a three.js reference model in Chrome: clay picture + MODEL.ref for the drawing script
  paint    SCRIPT.py           run a drawing script (dotlib/lit.py) -- the house style
  render   SCENE.json          draw a scene description with a fixed 16-color palette (classic, retro, pico8)
  pixelize IMAGE               convert any image (e.g. from an image model) to the grid/palette
  ramps                        show how the palette is grouped into light/shadow ramps
  lint     IMAGE.png           check a finished sprite for orphan/stuck dots and L-corners
  dither-demo                  compare dithering modes on one ramp
  sheet    A.png B.png ...     contact sheet to compare variants
  dump     IMAGE.png           text map of the dots with coordinates

Pure Python 3 standard library; `model` also needs Chrome, Chromium or Edge (three.js is
bundled). Pillow is used only if installed (to read non-PNG inputs). Run `python3 dot.py <command> -h` for options.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotlib.palette import load_palette, SKILL_ROOT          # noqa: E402
from dotlib.render import SceneRenderer, merge_style          # noqa: E402
from dotlib import imageio as IO                              # noqa: E402
from dotlib.cleanup import lint                               # noqa: E402

STYLE_DIR = os.path.join(SKILL_ROOT, 'styles')
HOUSE_STYLE = 'classic'    # for scene json and pixelize, when neither the command nor the scene names a style


def load_style(spec=None):
    if spec in (None, 'default'):
        spec = os.path.join(STYLE_DIR, f'{HOUSE_STYLE}.json')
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


class _Colors:
    """what imageio.preview wants to know about a palette"""

    def __init__(self, colors):
        self.rgb = colors

    def __len__(self):
        return len(self.rgb)


def cmd_paint(args):
    """SCRIPT defines draw() -> Frame, or {name: Frame} for sprites that share their colors.
    Colors: palette(*args) if the script has it, else PALETTE, else the tones that the picture really uses
    (KEEP = ((mat, step), ...) names small accents that must not be merged away; the simple way merges nothing)."""
    import importlib.util
    from dotlib import depth, lit
    stem = os.path.splitext(os.path.basename(args.script))[0]
    if not os.path.exists(args.script):
        raise SystemExit(f'{args.script} not found')
    sys.path.insert(0, os.path.dirname(os.path.abspath(args.script)))
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location('drawing_' + stem, args.script)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, args.function, None)):
        raise SystemExit(f'{args.script} has no function {args.function}()')
    made = getattr(mod, args.function)(*args.args)
    frames = made if isinstance(made, dict) else {args.name or (stem if args.function == 'draw' else args.function): made}
    if callable(getattr(mod, 'palette', None)):
        colors = mod.palette(*args.args)
    elif getattr(mod, 'PALETTE', None):
        colors = mod.PALETTE
    else:
        days = {id(f.day): f.day for f in frames.values()}.values()
        colors = lit.palette_of([f.render() for f in frames.values()], 0 if all(f.simple for f in frames.values()) else .05, keep=[d.tone(*k) for d in days for k in getattr(mod, 'KEEP', ())])
    os.makedirs(args.out, exist_ok=True)
    bg = lit.rgb(args.bg) if args.bg else None
    for key, f in frames.items():
        pic = f.render(colors)
        W, H, name = f.w, f.h, '_'.join([key, *(a for a in args.args if a != key)])
        unit = args.unit or max(1, (args.base or (1280 if W >= 160 else 512)) // max(W, H if W < 160 else 0))
        used = _Colors(sorted(set(pic.values()), key=lambda c: sum(c)))
        no = {c: i for i, c in enumerate(used.rgb)}
        img = [no[pic[x, y]] if (x, y) in pic else None for y in range(H) for x in range(W)]
        rgba = [(0, 0, 0, 0) if v is None and not bg else (*(bg if v is None else used.rgb[v]), 255) for v in img]
        files = {k: os.path.join(args.out, name + end) for k, end in
                 (('sprite_1x', '.png'), ('upscaled', f'@{unit}x.png'), ('preview', '_preview.png'), ('report', '_report.json'))}
        IO.write_png(files['sprite_1x'], W, H, rgba)
        UW, UH, up = IO.upscale(W, H, rgba, unit)
        IO.write_png(files['upscaled'], UW, UH, up)
        IO.write_png(files['preview'], *IO.preview(W, H, img, used, unit, set(range(len(used)))))
        lone = [p for p in lit.lone_dots(pic) if p not in f.meant]
        report = {'name': name, 'grid': [W, H], 'unit': unit, 'output_resolution': [UW, UH], 'colors': len(used),
                  'orphan_dots': len(lone), 'orphan_examples': lone[:12],
                  'lone_share': round(100 * len(lit.lone_dots(pic, 0)) / max(1, len(pic)), 1), 'palette': ['#%02x%02x%02x' % c for c in used.rgb], 'files': files}
        with open(files['report'], 'w', encoding='utf-8') as fp:
            json.dump(report, fp, indent=1, ensure_ascii=False)
        shown = {k: v for k, v in report.items() if k not in ('palette', 'files')}
        if f.simple:                                                         # an object that shows more colours than it may
            shown['too_many_colors'] = sorted(f'{n}: {a} of {b}, outline {c}' for (n, _), (a, b, c) in f.objects().items() if a > b or c > 3)
        print(json.dumps(shown, ensure_ascii=False), '->', files['upscaled'])
        if args.planes:
            planes = getattr(f, 'planes', None) or depth.split(f)
            table, meet = depth.measure(f, pic, planes)
            for plane, row in table.items():
                print(f"  {plane:5}{row['share']:5.1f} %   lightness {' '.join('%.2f' % v for v in row['lightness'])}   chroma {row['chroma']:.3f}   "
                      + ', '.join(sorted(str(n) for n, p in planes.of.items() if p is not None and depth.NAMES[p] == plane)))
            print('  ground: ' + (', '.join(sorted(str(n) for n, p in planes.of.items() if p is None)) or '-') + ''.join(f'   {k} {v:.2f}' for k, v in meet.items()))
            w, h, two = depth.picture(f, pic, planes)
            IO.write_png(os.path.join(args.out, name + '_planes.png'), *IO.upscale(w, h, two, max(1, unit // 2)))


def cmd_model(args):
    from dotlib import model
    model.main(args)


def cmd_render(args):
    with open(args.scene) as f:
        scene = json.load(f)
    style = load_style(args.style or scene.get('style'))
    if scene.get('style_overrides'):
        style = merge_style({**style, **scene['style_overrides']})
    pal = load_palette(args.palette or scene.get('palette') or style['palette'])
    W, H, unit = grid_size(args, style, scene.get('size'))
    img, report = SceneRenderer(scene, style, pal, W, H).run()
    name = args.name or scene.get('name') or os.path.splitext(os.path.basename(args.scene))[0]
    report = save_outputs(args.out, name, img, W, H, pal, unit, report)
    print(json.dumps(report, indent=1, ensure_ascii=False))


def cmd_pixelize(args):
    from dotlib.pixelize import pixelize
    style = load_style(args.style)
    pal = load_palette(args.palette or style['palette'])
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
    dither = args.dither or ('none' if style['dither']['mode'] == 'none' else 'bayer4')
    img, report = pixelize(SW, SH, src, W, H, pal, style, dither=dither, bg=args.bg,
                           outline=args.outline, stipple=not args.no_stipple,
                           keep_contrast=args.keep_contrast)
    name = args.name or os.path.splitext(os.path.basename(args.image))[0] + '_dot'
    report = save_outputs(args.out, name, img, W, H, pal, unit, report)
    print(json.dumps(report, indent=1, ensure_ascii=False))


def cmd_ramps(args):
    pal = load_palette(args.palette or load_style()['palette'])
    print(pal.describe())
    if args.out:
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


def cmd_lint(args):
    pal = load_palette(args.palette or load_style()['palette'])
    W, H, px = IO.read_image(args.image)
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
    pal = load_palette(args.palette or load_style()['palette'])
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
    """Print a sprite as text: one hex digit per palette index, '.' = clear,
    with column/row numbers -- for reading exact dot coordinates."""
    pal = load_palette(args.palette or load_style()['palette'])
    from dotlib.color import rgb_to_oklab
    W, H, px = IO.read_image(args.image)
    idx = {c: i for i, c in enumerate(pal.rgb)}
    x0, y0, x1, y1 = 0, 0, W, H
    if args.region:
        x0, y0, x1, y1 = (int(v) for v in args.region.split(','))
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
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
        p.add_argument('--style', help=f'classic | pico8 | retro, or a json path (default: {HOUSE_STYLE})')
        p.add_argument('--palette', help="palette id (db16, pico8, sweetie16, endesga16) or json/.hex path (default: the style's)")
        p.add_argument('--base', type=int, help='output resolution (px) the grid is measured against')
        p.add_argument('--unit', type=int, help='screen px per dot (base / unit = grid size)')
        p.add_argument('--size', help='logical grid, e.g. 64 or 64x48 (overrides base/unit grid)')
        p.add_argument('--name', help='output file stem')

    p = sub.add_parser('paint', help='run a drawing script (dotlib/lit.py): the house style')
    p.add_argument('script')
    p.add_argument('function', nargs='?', default='draw', help='function of the script that returns a Frame or {name: Frame} (default: draw)')
    p.add_argument('args', nargs='*', help='text arguments for that function, e.g. golden')
    p.add_argument('--out', default='out', help='output directory (default: out)')
    p.add_argument('--name', help='output file stem (default: the script\'s name)')
    p.add_argument('--base', type=int, help='output resolution in px of the longer side (default: 512; pictures from 160 dots: width 1280)')
    p.add_argument('--unit', type=int, help='screen px per dot')
    p.add_argument('--bg', help='fill empty dots with this #hex color (default: transparent)')
    p.add_argument('--planes', action='store_true', help='measure what lies near, in the middle and far off, and save a picture of these planes')
    p.set_defaults(fn=cmd_paint)

    p = sub.add_parser('model', help='build a 3D reference model (MODEL.js) and save what each dot of it shows as MODEL.ref; needs Chrome')
    p.add_argument('model')
    p.add_argument('--out', default='out', help='where the pictures of the model go (clay and black figure)')
    p.add_argument('--view', help='only look at this view; the .ref is not written')
    p.add_argument('--viewer', action='store_true', help='also write a page in which the model can be turned')
    p.set_defaults(fn=cmd_model)

    p = sub.add_parser('render', help='render a scene json (fixed 16-color palette)')
    p.add_argument('scene')
    common(p)
    p.set_defaults(fn=cmd_render)

    p = sub.add_parser('pixelize', help='convert an image to the dot grid + palette')
    p.add_argument('image')
    common(p)
    p.add_argument('--src-unit', type=int, help='source px per dot, if the input already is upscaled pixel art')
    p.add_argument('--dither', help='none|checker|bayer2|bayer4|bayer8|floyd|atkinson '
                                    '(default: none if the style has no dither, else bayer4)')
    p.add_argument('--bg', default='auto', help='auto: make a uniform border color transparent | none')
    p.add_argument('--outline', action='store_true', help='add a 1-dot selective outline around the sprite')
    p.add_argument('--no-stipple', action='store_true', help='do not stipple large flat areas')
    p.add_argument('--keep-contrast', type=float, default=0.18,
                   help='isolated dots this different (OKLab) from their surroundings are kept as details')
    p.set_defaults(fn=cmd_pixelize)

    p = sub.add_parser('ramps', help='print / draw the palette ramps')
    p.add_argument('--palette')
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
