#!/usr/bin/env python3
"""Plan a game costume: model it in 3D around the character's body, then wear it as dots on the drawn body.

  costume.py bodies                            bodies the skill knows, which have a picture here and a 3D figure
  costume.py body NAME --from sheet.png        recover a body from an entry sheet of the contest
  costume.py body NAME --figure figure.json    draw a body of your own from the numbers of a 3D figure
  costume.py grid NAME --out grid.png          the body with coordinates and joints, to read places from
  costume.py fit NAME --yaw 40 --out fig.json  a first 3D figure, its thickness measured on the drawn body
  costume.py match NAME --out match.png        lay the 3D figure over the body, to correct its numbers
  costume.py draw DIR --out out/               wear the costume: pictures, looks, drawings, plan page, checks
"""
import argparse
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from costumelib import body as B, fit, own, plan, scene   # noqa: E402
from costumelib.dress import Dresser                 # noqa: E402
from dotlib import imageio as IO                     # noqa: E402


def cmd_bodies(args):
    for n in B.names():
        sk, p = B.skeleton(n), B.picture_of(n, args.bodies)
        print(f"{n:12} {sk['title']:10} {'3D figure' if sk.get('figure') else '-':10} {p or 'no picture yet: ' + sk.get('sheet_post', '')}")


def cmd_body(args):
    if args.figure:
        with open(args.figure, encoding='utf-8') as f:
            sk = own.make(args.name, json.load(f), args.out or B.HOME_BODIES)
        print(json.dumps({'body': args.name, 'dots': sk['dots'], 'folder': args.out or B.HOME_BODIES}, ensure_ascii=False))
        return
    sk = B.skeleton(args.name)
    dots, sure = B.extract(*IO.read_image(args.sheet))
    if len(dots) != sk['dots']:
        raise ValueError(f"this sheet gives a body of {len(dots)} dots, '{args.name}' has {sk['dots']}: "
                         "it is another character's sheet, a resized one, or its panels are covered; try another entry")
    path = os.path.join(args.out or B.HOME_BODIES, f'{args.name}.png')
    B.save_picture(dots, path)
    print(json.dumps({'body': args.name, 'title': sk['title'], 'dots': len(dots), 'sure': round(sure, 3), 'file': path}, ensure_ascii=False))


def cmd_grid(args):
    w, h, px = plan.grid(B.load(args.name, args.bodies))
    IO.write_png(args.out, w, h, px)
    print(f'wrote {args.out} ({w}x{h})')


def figure_of(name, need=True):
    f = B.skeleton(name).get('figure')
    if need and not f:
        raise ValueError(f"the body '{name}' has no 3D figure yet: write one (references/figure.md) and check it with costume.py match {name}")
    return f


def cmd_fit(args):
    f = fit.figure(B.load(args.name, args.bodies), args.yaw, args.pitch)
    with open(args.out, 'w', encoding='utf-8') as o:
        o.write(own.text({'figure': f}))
    print(f"wrote {args.out}: put its \"figure\" into bodies/{args.name}.json, then correct the depths with costume.py match {args.name}")


def cmd_match(args):
    f = figure_of(args.name, not args.figure)
    if args.figure:
        with open(args.figure, encoding='utf-8') as o:
            f = json.load(o)['figure']
    print(json.dumps({**plan.compare(B.load(args.name, args.bodies), f, args.out), 'file': args.out}))


def cmd_draw(args):
    os.makedirs(args.out, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='dot-costume-') as tmp:
        draw(args, tmp)


def draw(args, tmp):
    with open(os.path.join(args.costume, 'costume.json'), encoding='utf-8') as f:
        costume = json.load(f)
    name, bname = args.name or costume['name'], args.body or costume['body']
    body, figure, looks = B.load(bname, args.bodies), figure_of(bname), scene.looks_of(costume)
    model, hand = os.path.join(args.costume, costume['model']), costume.get('hand', [])
    under, snug = hand + costume.get('legs', []), costume.get('snug') or {}
    eye = plan.eye(body)
    jobs = []
    for i, look in enumerate(looks):
        jobs += [scene.job(f'cloth{i}', look=look, omit=under), scene.job(f'held{i}', look=look, only=hand)]
        if snug:
            jobs += [scene.job(f'snug{i}', look=look, only=list(snug)), scene.job(f'loose{i}', look=look, omit=under + list(snug))]
    for k, t in plan.VIEWS.items():
        jobs.append({'name': 'view_' + k, 'w': 840, 'h': 980, 'dot': 0, 'ground': '#ece9f2', 'doll': 'grey', 'view': {**eye, 'theta': t, 'phi': plan.TILT}})
    jobs.append(scene.job('area', dot=1))
    files, marks = scene.shoot(figure, looks, model, jobs, tmp)
    parts = marks['area']['parts']
    odd = [r for r in costume.get('show', []) if r not in ('arm_l', 'arm_r', 'collar')]
    if odd:
        raise ValueError(f"'show' can only name arm_l, arm_r and collar, not {', '.join(odd)}")
    unknown = [p for p in under + list(snug) + list(costume.get('parts') or {}) if p not in parts]
    if unknown:
        raise ValueError(f"costume.json names parts the model does not make: {', '.join(unknown)}; it makes {', '.join(parts)}")
    alone, _ = scene.shoot(figure, looks, model, [scene.job('part_' + p, only=[p], doll='none') for p in parts], tmp)
    dresser, at = Dresser(body, costume, looks), lambda s: os.path.join(args.out, name + s)
    out = {'look': {}}
    for k in plan.VIEWS:                        # the structure drawings
        out['view_' + k] = shutil.copyfile(files['view_' + k], at(f'_{k}.png'))
    for i, look in enumerate(looks):
        cloth = scene.read(files[f'cloth{i}'])
        if snug:
            cloth = dresser.hug(look, cloth, scene.read(files[f'snug{i}']), scene.read(files[f'loose{i}']))
        worn = dresser.wear(look, cloth, set(), scene.read(files[f'held{i}']))
        w, h, px = plan.crop(worn[0])
        tag = f'_look{i + 1}' if i else ''
        IO.write_png(at(tag + '.png'), w, h, px)
        IO.write_png(at(tag + '@8x.png'), *IO.upscale(w, h, px, 8))
        out['look'][look] = (at(tag + '.png'), at(tag + '@8x.png'))
        if not i:
            out['worn'], out['big'] = out['look'][look]
            report = plan.check(dresser, worn, {p: len(scene.read(f)) for p, f in zip(parts, alone.values())})
    for p, f in zip(parts, alone.values()):     # each part by itself: the layer to hand over
        IO.write_png(at(f'_{p}.png'), *plan.crop(scene.read(f)))
    plan.page(costume, model, figure, looks, out, args.lang, at('.html'), eye)
    with open(at('_report.json'), 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=1, ensure_ascii=False)
    print(json.dumps(report, ensure_ascii=False))
    print(f"wrote {at('.png')}, its looks and parts, {', '.join(f'_{k}.png' for k in plan.VIEWS)}, and the plan page {at('.html')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for n, fn in (('bodies', cmd_bodies), ('body', cmd_body), ('grid', cmd_grid), ('fit', cmd_fit), ('match', cmd_match), ('draw', cmd_draw)):
        p = sub.add_parser(n)
        p.set_defaults(fn=fn)
        if n != 'body':
            p.add_argument('--bodies', help='folder with body pictures (default: ~/.dot-costume/bodies)')
        if n in ('body', 'grid', 'fit', 'match'):
            p.add_argument('name')
        if n == 'body':
            g = p.add_mutually_exclusive_group(required=True)
            g.add_argument('--from', dest='sheet', help='a 1280x975 entry sheet (PNG)')
            g.add_argument('--figure', help='a JSON file with the numbers of a 3D figure')
            p.add_argument('--out', help='folder to save the body in (default: ~/.dot-costume/bodies)')
        if n in ('grid', 'match'):
            p.add_argument('--out', default=n + '.png')
        if n == 'match':
            p.add_argument('--figure', help='try the figure of this JSON file instead of the one of the body')
        if n == 'fit':
            p.add_argument('--out', default='figure.json')
            p.add_argument('--yaw', type=float, default=40, help='degrees the body is turned to the right of the picture')
            p.add_argument('--pitch', type=float, default=18, help='degrees the camera looks down')
        if n == 'draw':
            p.add_argument('costume', help='folder with costume.json and its model')
            p.add_argument('--out', default='out')
            p.add_argument('--name')
            p.add_argument('--body', help='wear it on another body')
            p.add_argument('--lang', choices=('ko', 'en'), default='ko', help='language of the plan page')
    args = ap.parse_args()
    try:
        args.fn(args)
    except KeyError as e:
        sys.exit(f'error: {e} is missing from the costume or the body')
    except (ValueError, OSError) as e:
        sys.exit(f'error: {e}')


if __name__ == '__main__':
    main()
