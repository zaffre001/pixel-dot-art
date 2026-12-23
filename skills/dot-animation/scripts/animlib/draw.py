"""From a motion to pictures: poses the 3D figure, takes the layers and puts them on the body's own dots."""
import json
import os

from costumelib import body as B, dress, scene

LIMBS = ['leg_l', 'leg_r', 'foot_l', 'foot_r']


def load_costume(path):
    folder = path if os.path.isdir(path) else os.path.dirname(path)
    with open(os.path.join(folder, 'costume.json') if os.path.isdir(path) else path, encoding='utf-8') as f:
        return json.load(f), folder


class Motion:
    def __init__(self, motion, costume_path, body=None, bodies=None):
        self.motion, (self.costume, self.folder) = motion, load_costume(costume_path)
        name = body or motion.get('body') or self.costume['body']
        self.body, self.figure = B.load(name, bodies), B.skeleton(name).get('figure')
        if not self.figure:
            raise ValueError(f"the body '{name}' has no 3D figure yet; see references/figure.md of the dot-costume skill")
        self.looks = scene.looks_of(self.costume)
        self.dresser = dress.Dresser(self.body, self.costume, self.looks)

    def pose(self, frame):
        """The 3D pose of a frame: feet are written by their sole, the figure wants the ankle."""
        p = json.loads(json.dumps(frame['pose']))
        for s, t in zip('lr', frame.get('tilt', (0, 0))):
            up = self.dresser.rise(s, t)
            if up or ('foot_' + s) in p:
                x = p.get('foot_' + s, [0, 0])
                p['foot_' + s] = [x[0], x[1] - up] + x[2:]
            if t:
                p['toe_' + s] = round(t * 45)
        return p

    def shoot(self, out, rough=False):
        hand, legs, snug = self.costume.get('hand', []), self.costume.get('legs', []), list(self.costume.get('snug') or {})
        jobs, self.drawings = [], []
        seen = {}
        for fr in self.motion['frames']:        # a pose that comes back is drawn once
            p = self.pose(fr)
            key = json.dumps(p, sort_keys=True)
            if key not in seen:
                k = seen[key] = len(seen)
                jobs.append(scene.job(f'rough{k}', p, only=[], doll='rough'))
                if not rough:
                    jobs += [scene.job(f'cloth{k}', p, omit=hand + legs, hide=LIMBS), scene.job(f'mask{k}', p, omit=hand + legs, hide=LIMBS, mask=True),
                             scene.job(f'held{k}', p, only=hand)]
                    if snug:
                        jobs += [scene.job(f'snug{k}', p, only=snug, hide=LIMBS), scene.job(f'loose{k}', p, omit=hand + legs + snug, hide=LIMBS)]
            self.drawings.append(seen[key])
        self.files, self.marks = scene.shoot(self.figure, self.looks, os.path.join(self.folder, self.costume['model']), jobs, out)
        self.notes = {i + 1: self.marks[f'rough{k}']['notes'] for i, k in enumerate(self.drawings) if self.marks[f'rough{k}']['notes']}     # by frame

    def rough(self):
        return [scene.read(self.files[f'rough{k}']) for k in self.drawings]

    def frames(self, look=None):
        """[({dot: color}, dots that are the body's own skin)] for every frame."""
        look, out = look or next(iter(self.looks)), []
        if look not in self.looks:
            raise ValueError(f"no look '{look}'; there are: {', '.join(self.looks)}")
        for fr, k in zip(self.motion['frames'], self.drawings):
            f, tilt = self.files, fr.get('tilt', (0, 0))
            cloth = scene.read(f[f'cloth{k}'])
            if f'snug{k}' in f:
                cloth = self.dresser.hug(look, cloth, scene.read(f[f'snug{k}']), scene.read(f[f'loose{k}']), self.marks[f'rough{k}'], tilt)
            out.append(self.dresser.wear(look, cloth, scene.read_mask(f[f'mask{k}']), scene.read(f[f'held{k}']),
                                         self.marks[f'rough{k}'], tilt, self.motion.get('order', 'rl'), fr.get('behind', ()), fr['pose'].get('look', 0)))
        return out

    # ------------------------------------------------------------ checks
    def _sole(self, i, side):
        dx, dy = dress._shift(self.marks[f'rough{self.drawings[i]}'], 'an' + side.upper())
        return dx, dy + self.dresser.rise(side, self.motion['frames'][i].get('tilt', (0, 0))['lr'.index(side)])

    def report(self, frames):
        """Numbers to read before looking: does the foot stand still, is the body still the body, is anything stray."""
        M, b = self.motion, self.body
        fs, speed = M['frames'], M.get('speed', 0)
        slips = []
        for i, fr in enumerate(fs):
            j = (i + 1) % len(fs)
            if j == 0 and not M.get('loop'):
                continue
            for s in set(fr.get('floor', ())) & set(fs[j].get('floor', ())):
                a, c = self._sole(i, s), self._sole(j, s)       # read from the drawing, not from the plan
                if (c[0] - a[0], c[1] - a[1]) != (-speed, 0):
                    slips.append([i + 1, j + 1, s, c[0] - a[0], c[1] - a[1]])
        own = {}
        for r in ('hand_l', 'hand_r'):
            n, P = [], b.of(r) - self.dresser.grip(r[-1])
            for (pic, skin), k, fr in zip(frames, self.drawings, fs):
                if r[-1] in fr.get('behind', ()):       # hidden on purpose
                    continue
                dx, dy = dress._shift(self.marks[f'rough{k}'], 'ha' + r[-1].upper())
                n.append(sum((x + dx, y + dy) in skin for x, y in P))
            own[r] = [min(n), max(n), len(P)] if n else None
        for (pic, skin), k, fr in zip(frames, self.drawings, fs):       # each drawing of the head for itself
            a, P = b.face_at(fr['pose'].get('look', 0))
            dx, dy = dress._shift(self.marks[f'rough{k}'], 'head')
            P = [p for p in P if a or b.region[p] == 'head']
            n = sum((x + dx, y + dy) in skin for x, y in P)
            was = own.get(name := f'head_look{a}' if a else 'head', [n, n, len(P)])
            own[name] = [min(was[0], n), max(was[1], n), len(P)]
        colors = {c for pic, _ in frames for c in pic.values()}
        return {'frames': len(fs), 'drawings': len(set(self.drawings)), 'ms': [f['ms'] for f in fs], 'loop_ms': sum(f['ms'] for f in fs),
                'speed_dots_per_frame': speed, 'foot_slips': slips, 'own_dots_seen_min_max_of': own,
                'stray_dots': [sum(p not in skin and self.dresser.lone(pic, p) for p in pic) for pic, skin in frames],
                'colors': len(colors), 'out_of_reach': self.notes}
