"""Runs the 3D side: makes the color ramps, finds three.js and lets shoot.mjs render the layers."""
import json
import os
import subprocess
import tempfile

from . import SKILL
from dotlib import imageio as IO
from dotlib.materials import scene_palette

HOME = os.path.join(os.path.expanduser('~'), '.dot-costume', 'node')
THREE = '0.188.0'
SHOOT = os.path.join(SKILL, 'scripts', 'shoot.mjs')
KEY, NONE = (0, 255, 0), (0, 0, 255)


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def looks_of(costume):
    """{look: {material: five hex tones}}: one middle color per material, the rest by the skill's coloring rules."""
    out = {}
    for name, extra in (costume.get('looks') or {'': {}}).items():
        ramps = scene_palette('open', {'materials': {**costume['materials'], **extra}}).ramps
        out[name] = {k: list(v) for k, v in ramps.items()}
    return out


def _npm_root():
    try:
        return subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True, timeout=30).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ''


def find_three():
    """Folder of three.js' module build; installs it into ~/.dot-costume/node the first time."""
    for d in (os.environ.get('DOT_THREE'), os.path.join(HOME, 'node_modules', 'three'), os.path.join(_npm_root(), 'three')):
        if d and os.path.exists(os.path.join(d, 'build', 'three.module.js')):
            return os.path.join(d, 'build')
    os.makedirs(HOME, exist_ok=True)
    r = subprocess.run(['npm', 'install', '--prefix', HOME, '--no-audit', '--no-fund', f'three@{THREE}'], capture_output=True, text=True)
    if r.returncode:
        raise ValueError('three.js could not be installed: ' + r.stderr.strip()[-400:])
    return os.path.join(HOME, 'node_modules', 'three', 'build')


def shoot(spec, looks, model, jobs, out=None, workers=4):
    """Render jobs [{name, w, h, pose, only, doll, ...}]; returns ({name: path}, {name: joints on the picture}).
    Jobs of one pose stay together, and up to `workers` browsers share the poses."""
    out = out or tempfile.mkdtemp(prefix='dot3d-')
    os.makedirs(out, exist_ok=True)
    poses = {}
    for j in jobs:
        poses.setdefault(json.dumps(j.get('pose') or {}, sort_keys=True), []).append(j)
    n = max(1, min(workers, len(poses), os.cpu_count() or 1))
    share = [[j for group in list(poses.values())[k::n] for j in group] for k in range(n)]
    base = {'root': os.path.join(SKILL, 'three'), 'three': find_three(), 'modules': [_npm_root(), os.path.join(HOME, 'node_modules')],
            'spec': spec, 'looks': looks, 'costume': model and os.path.abspath(model), 'out': out}
    runs = []
    for k, part in enumerate(share):
        path = os.path.join(out, f'jobs{k}.json')
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({**base, 'marks': f'marks{k}.json', 'jobs': part}, f, ensure_ascii=False)
        try:
            runs.append(subprocess.Popen(['node', SHOOT, path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True))
        except OSError:
            raise ValueError('this step needs Node.js 18 or newer')
    marks, wrong = {}, []
    for k, r in enumerate(runs):
        so, se = r.communicate()
        if r.returncode:
            wrong.append((se or so).strip()[-1500:].replace('error: ', '', 1))
            continue
        with open(os.path.join(out, f'marks{k}.json'), encoding='utf-8') as f:
            marks.update(json.load(f))
    if wrong:
        raise ValueError(wrong[0])
    return {j['name']: os.path.join(out, j['name'] + '.png') for j in jobs}, marks


W, H, CX, CY = 200, 180, 57, 92         # one layer: 200x180 dots around dot (57, 92) of the body picture


def job(name, pose=None, **o):
    return {'name': name, 'w': W, 'h': H, 'pose': pose or {}, 'view': {'x': CX, 'y': CY, 'height': 124}, **o}


def read(path):
    """{(x, y): color or 'doll'} in dots of the body picture."""
    w, h, px = IO.read_image(path)
    out = {}
    for i, c in enumerate(px):
        c = tuple(c[:3])
        if c != NONE:
            out[i % w - w // 2 + CX, i // w - h // 2 + CY] = 'doll' if c == KEY else c
    return out


def read_mask(path):
    """Dots where cloth turns its inner side to the viewer: they hang behind the legs."""
    w, h, px = IO.read_image(path)
    return {(i % w - w // 2 + CX, i // w - h // 2 + CY) for i, c in enumerate(px) if c[1] > 127 and c[0] < 128}
