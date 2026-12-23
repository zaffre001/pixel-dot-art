#!/usr/bin/env python3
"""Make animation sheets of a dressed figure: the cloth moves in 3D, the body keeps the dots the game drew.

  anim.py new walk --costume DIR --out walk.json     a ready-made motion (walk, idle) to start from, in whole dots
  anim.py draw walk.json --costume DIR --out out/    rough frames, dressed frames, sheet, numbers, GIF and checks
"""
import argparse
import inspect
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
from animlib import cycle, sheet                # noqa: E402
from animlib.draw import Motion, load_costume   # noqa: E402
from costumelib import body as B                # noqa: E402


def cmd_new(args):
    costume, _ = load_costume(args.costume)
    body = B.load(args.body or costume['body'], args.bodies)
    make = cycle.MOTIONS[args.motion]
    known = inspect.signature(make).parameters
    more = {}
    for kv in args.set or ():
        k, _, v = kv.partition('=')
        if k not in known or k == 'body':
            raise ValueError(f"'{args.motion}' has no setting '{k}'; it has: {', '.join(p for p in known if p != 'body')}")
        more[k] = json.loads(v)
    m = make(body, **more)
    lines = ',\n'.join('  ' + json.dumps(f, ensure_ascii=False) for f in m.pop('frames'))
    with open(args.out, 'w', encoding='utf-8') as f:
        f.write(json.dumps(m, ensure_ascii=False)[:-1] + ', "frames": [\n' + lines + '\n]}\n')
    print(f'wrote {args.out}')


def cmd_draw(args):
    with open(args.file, encoding='utf-8') as f:
        motion = json.load(f)
    m = Motion(motion, args.costume, args.body, args.bodies)
    name = args.name or f"{m.costume['name']}_{motion['name']}"
    os.makedirs(args.out, exist_ok=True)
    at = lambda s: os.path.join(args.out, name + s)
    with tempfile.TemporaryDirectory(prefix='dot-animation-') as tmp:
        draw(args, motion, m, at, tmp)


def draw(args, motion, m, at, tmp):
    m.shoot(tmp, rough=args.rough)
    floor = sorted({cycle.sole(m.body, s) + next((f['pose']['foot_' + s][1] for f in motion['frames'] if s in f.get('floor', ()) and not f['tilt']['lr'.index(s)]), 0) for s in 'lr'}) if motion.get('speed') else None
    rough = m.rough()
    sheet.movie(rough, motion, at('_rough.gif'), args.scale, floor)
    if args.rough:
        sheet.contact([rough], motion, at('_rough.png'), args.scale, floor=floor)
        print(json.dumps({'drawings': len(set(m.drawings)), 'out_of_reach': m.notes}, ensure_ascii=False))
        return
    looks = list(m.looks) if args.look == 'all' else [args.look or next(iter(m.looks))]
    for i, look in enumerate(looks):
        frames = m.frames(look)
        pics = [p for p, _ in frames]
        tag = f'_look{i + 1}' if len(looks) > 1 else ''
        J = m.body.joints
        info = sheet.atlas(pics, motion, (J['neck'][0], max(floor) if floor else max(y for _, y in m.body.dots)), at(tag + '.png'))
        info['look'] = look
        with open(at(tag + '.json'), 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=1)
        sheet.movie(pics, motion, at(tag + '.gif'), args.scale, floor)
        if i == 0:
            sheet.contact([rough, pics], motion, at('_frames.png'), args.scale, floor=floor)
            rep = m.report(frames)
            rep['cell'] = info['cell']
            with open(at('_report.json'), 'w', encoding='utf-8') as f:
                json.dump(rep, f, ensure_ascii=False, indent=1)
            print(json.dumps(rep, ensure_ascii=False))
    print(f"wrote {at('_look1.png' if len(looks) > 1 else '.png')}, .json, .gif{' and the other looks' if len(looks) > 1 else ''}, _frames.png, _rough.gif")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('new')
    p.set_defaults(fn=cmd_new)
    p.add_argument('motion', choices=sorted(cycle.MOTIONS))
    p.add_argument('--out', default='motion.json')
    p.add_argument('--set', action='append', metavar='NAME=VALUE', help='a setting of the motion, e.g. speed=5 or held=[-13,-13]')
    q = sub.add_parser('draw')
    q.set_defaults(fn=cmd_draw)
    q.add_argument('file')
    q.add_argument('--out', default='out')
    q.add_argument('--name')
    q.add_argument('--look', help="a color look of the costume, or 'all'")
    q.add_argument('--rough', action='store_true', help='only the rough frames: check the motion before the cloth')
    q.add_argument('--scale', type=int, default=4)
    for x in (p, q):
        x.add_argument('--costume', required=True, help='folder of a dot-costume costume')
        x.add_argument('--body', help='another body than the one of the costume')
        x.add_argument('--bodies', help='folder with body pictures (default: ~/.dot-costume/bodies)')
    args = ap.parse_args()
    try:
        args.fn(args)
    except KeyError as e:
        sys.exit(f'error: {e} is missing from the motion, the costume or the body')
    except (ValueError, OSError) as e:
        sys.exit(f'error: {e}')


if __name__ == '__main__':
    main()
