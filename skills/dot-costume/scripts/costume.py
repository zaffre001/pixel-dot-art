#!/usr/bin/env python3
"""Plan a game costume by drawing it, part by part, on the character's body.

  costume.py bodies                          bodies the skill knows, and which pictures are here
  costume.py body NAME --from sheet.png      recover a body from an entry sheet of the contest
  costume.py grid NAME --out grid.png        the body with coordinates and joints, to read places from
  costume.py draw costume.json --out out/    wear the costume: picture, parts, color variants, plan page, checks
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from costumelib import body as B            # noqa: E402
from costumelib import plan                 # noqa: E402
from costumelib.outfit import H, Outfit, W  # noqa: E402
from dotlib import imageio as IO            # noqa: E402


def cmd_bodies(args):
    for n in B.names():
        sk, p = B.skeleton(n), B.picture_of(n, args.bodies)
        print(f"{n:14} {sk['title']:12} {p or 'no picture yet: ' + sk.get('sheet_post', '')}")


def cmd_body(args):
    sk = B.skeleton(args.name)
    dots, sure = B.extract(*IO.read_image(args.sheet))
    if len(dots) != sk['dots']:
        raise ValueError(f"this sheet gives a body of {len(dots)} dots, '{args.name}' has {sk['dots']}: "
                         "it is another character's sheet, a resized one, or its panels are covered; try another entry")
    path = os.path.join(args.out or B.HOME_BODIES, f'{args.name}.png')
    B.save_picture(dots, path)
    print(json.dumps({'body': args.name, 'title': sk['title'], 'dots': len(dots), 'sure': round(sure, 3), 'file': path}, ensure_ascii=False))


def cmd_grid(args):
    cv = plan.grid(B.load(args.name, args.bodies))
    IO.write_png(args.out, cv.w, cv.h, cv.px)
    print(f'wrote {args.out} ({cv.w}x{cv.h})')


def cmd_draw(args):
    with open(args.costume, encoding='utf-8') as f:
        costume = json.load(f)
    name = args.name or costume.get('name') or os.path.splitext(os.path.basename(args.costume))[0]
    bname = args.body or costume.get('body')
    if not bname:
        raise ValueError('the costume needs a "body": one of ' + ', '.join(B.names()))
    body = B.load(bname, args.bodies)
    outfit = Outfit(costume, body)
    pics, dots, changed = plan.pictures(outfit)
    report = outfit.check(dots)
    report['tidied'] = changed
    os.makedirs(args.out, exist_ok=True)
    files = {}

    def save(key, suffix, w, h, px):
        files[key] = os.path.join(args.out, name + suffix)
        IO.write_png(files[key], w, h, px)

    save('worn', '.png', W, H, pics['worn'])
    x0, y0, x1, y1 = plan.bounds([pics['worn']])
    crop = [pics['worn'][y * W + x] for y in range(y0, y1) for x in range(x0, x1)]
    save('preview', '@5x.png', *IO.upscale(x1 - x0, y1 - y0, crop, 5))
    cv = plan.sheet(pics, outfit.pal)
    save('sheet', '_sheet.png', cv.w, cv.h, cv.px)
    for p in outfit.layers:     # each part alone, without the body: the layer to hand over
        own = {q: d for q, d in outfit.worn([p]).items() if d[0] == 'cloth'}
        save(f'part_{p}', f'_{p}.png', W, H, outfit.rgba(own))
    for c, px in pics['looks'].items():
        save(f'look_{c}', f'_{c}.png', W, H, px)
    files['page'] = os.path.join(args.out, name + '.html')
    with open(files['page'], 'w', encoding='utf-8') as f:
        f.write(plan.page(costume, body, pics, report, outfit.pal, args.lang))
    report['files'] = files
    files['report'] = os.path.join(args.out, name + '_report.json')
    with open(files['report'], 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in report.items() if k != 'files'}, indent=1, ensure_ascii=False))
    print(f"wrote {len(files)} files: {files['page']}, {files['sheet']}, ...")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for n, fn in (('bodies', cmd_bodies), ('body', cmd_body), ('grid', cmd_grid), ('draw', cmd_draw)):
        p = sub.add_parser(n)
        p.set_defaults(fn=fn)
        if n != 'body':
            p.add_argument('--bodies', help='folder with body pictures (default: ~/.dot-costume/bodies)')
        if n in ('body', 'grid'):
            p.add_argument('name')
        if n == 'body':
            p.add_argument('--from', dest='sheet', required=True, help='a 1280x975 entry sheet (PNG)')
            p.add_argument('--out', help='folder to save the body in (default: ~/.dot-costume/bodies)')
        if n == 'grid':
            p.add_argument('--out', default='grid.png')
        if n == 'draw':
            p.add_argument('costume')
            p.add_argument('--out', default='out')
            p.add_argument('--name')
            p.add_argument('--body', help='wear it on another body')
            p.add_argument('--lang', choices=('ko', 'en'), default='ko', help='language of the plan page')
    args = ap.parse_args()
    try:
        args.fn(args)
    except (ValueError, OSError) as e:
        sys.exit(f'error: {e}')


if __name__ == '__main__':
    main()
