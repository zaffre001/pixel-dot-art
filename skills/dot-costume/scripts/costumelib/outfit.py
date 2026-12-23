"""A costume (JSON) worn by a body.

Every part is drawn by the pixel-dot-art renderer on its own layer, then the
layers and the body are stacked from the back to the front:

  back shapes, the arm behind the trunk and what it wears, the body,
  shoes, pants, coat, belt, neck, the arm in front and what it wears,
  face, hair, cap, then shapes marked "front"

A layer that covers another one drops a narrow shadow on it."""
import copy
import json
import math
import os
from collections import Counter

from . import RENDERER, body as B, wear
from dotlib.cleanup import lint, neighbours, N8
from dotlib.materials import scene_palette
from dotlib.raster import Shape
from dotlib.render import SceneRenderer, merge_style

PARTS = B.PARTS + ('weapon',)
PAD_L, PAD_T, W, H = 51, 30, 220, 230       # canvas around the 118x187 panel: capes and weapons need room
ORDER = ['shoes', 'pants', 'coat', 'belt', 'neck']
ON_TOP = ['face', 'hair', 'cap']
Z = {'back': 0, 'behind_arm': 10, 'body': 20, 'front_arm': 60, 'hand': 58, 'front': 90}
SHADOW = 2                  # dots of shadow a layer drops on the one below


def fail(part, i, msg):
    raise ValueError(f"part '{part}', shape {i}: {msg}")


def _moved(s, dx, dy):
    """The same shape, moved."""
    s = dict(s)
    move = lambda p: [p[0] + dx, p[1] + dy]
    for k in ('points', 'hang'):
        if k in s:
            s[k] = move(s[k]) if k == 'hang' else [move(p) for p in s[k]]
    if 'holes' in s:
        s['holes'] = [[move(p) for p in h] for h in s['holes']]
    for kx, ky in (('cx', 'cy'), ('x', 'y'), ('x1', 'y1'), ('x2', 'y2')):
        if kx in s and ky in s:
            s[kx], s[ky] = s[kx] + dx, s[ky] + dy
    return s


class Outfit:
    def __init__(self, costume, body, style=None):
        self.costume, self.body = costume, body
        with open(os.path.join(os.path.dirname(RENDERER), 'styles', 'default.json'), encoding='utf-8') as f:
            self.style = merge_style({**json.load(f), **(style or {}), **costume.get('style_overrides', {})})
        self.pal = scene_palette(costume.get('palette') or self.style['palette'], costume)
        parts = costume.get('parts') or {}
        unknown = [p for p in parts if p not in PARTS]
        if unknown:
            raise ValueError(f"unknown part '{unknown[0]}': use {', '.join(PARTS)}")
        order = costume.get('order', ORDER)
        if sorted(order) != sorted(ORDER):
            raise ValueError(f"'order' lists {', '.join(ORDER)} from the inside out, each once")
        self.z = {p: 30 + 4 * i for i, p in enumerate(order)}
        self.z.update({p: 70 + 4 * i for i, p in enumerate(ON_TOP)}, weapon=Z['hand'])
        self.layers = {p: self._layers(p, parts[p]) for p in PARTS if p in parts}

    # ------------------------------------------------------------ shapes
    def _point(self, p, at=(0, 0)):
        """[x, y], or ["joint", dx, dy] -- to canvas coordinates."""
        if isinstance(p[0], str):
            if p[0] not in self.body.joints:
                raise ValueError(f"no joint '{p[0]}'; there are: {', '.join(self.body.joints)}")
            j = self.body.joints[p[0]]
            x, y = j[0] + (p[1] if len(p) > 1 else 0), j[1] + (p[2] if len(p) > 2 else 0)
        else:
            x, y = p[0] + at[0], p[1] + at[1]
        return [x + PAD_L, y + PAD_T]

    def _placed(self, s):
        """A shape in canvas coordinates; 'at' moves its numbers to a joint or a point."""
        s = copy.deepcopy(s)
        at = s.pop('at', None)
        o = (0, 0)
        if at is not None:
            x, y = self._point(at if isinstance(at, list) else [at])
            o = (x - PAD_L, y - PAD_T)
        for k in ('points',):
            if k in s:
                s[k] = [self._point(p, o) for p in s[k]]
        if 'holes' in s:
            s['holes'] = [[self._point(p, o) for p in h] for h in s['holes']]
        if 'hang' in s:
            s['hang'] = self._point(s['hang'], o)
        for kx, ky in (('cx', 'cy'), ('x', 'y'), ('x1', 'y1'), ('x2', 'y2')):
            if kx in s and ky in s:
                s[kx], s[ky] = self._point([s[kx], s[ky]], o)
        return s

    def _layers(self, part, spec):
        shapes = spec.get('shapes', []) if isinstance(spec, dict) else spec
        by_z, hidden, dyed = {}, set(), []
        for i, s in enumerate(shapes):
            z = s.get('z')
            if z is not None and z not in ('back', 'front', 'hand', 'behind_arm', 'front_arm') and not isinstance(z, (int, float)):
                fail(part, i, "'z' is \"back\", \"behind_arm\", \"hand\", \"front_arm\", \"front\" or a number")
            z = Z.get(z, z)
            clean = {k: v for k, v in s.items() if k not in ('z', 'tight', 'note')}
            try:
                if 'wear' not in s:
                    c = self._placed(clean)
                    c.setdefault('group', f'{part}{i}')
                    by_z.setdefault(self.z[part] if z is None else z, []).append(c)
                    continue
                if s.get('tight'):
                    for r in s['wear'] if isinstance(s['wear'], list) else [s['wear']]:
                        dots = self.body.of(r, float(s.get('from', 0)), float(s.get('to', 1)))
                        dyed.append((self._arm_z(r, part, True) if z is None else z, dots, s))
                    continue
                made, under = wear.shapes_of(clean, self.body)
                hidden |= under
                for region, c in made:
                    by_z.setdefault(self._arm_z(region, part) if z is None else z, []).append(self._placed(c))
            except (KeyError, TypeError) as e:
                fail(part, i, f"{'missing ' if isinstance(e, KeyError) else ''}{e}")
            except ValueError as e:
                fail(part, i, e)
        out = []
        for z, dots, s in dyed:
            ramp, base = self.pal.ramp(s['material'])
            lv = self.body.tone_levels()
            img = {}
            for x, y in dots:
                t = max(0, min(len(ramp) - 1, base + lv[self.body.dots[x, y]]))
                img[(y + PAD_T) * W + x + PAD_L] = ramp[t]
            out.append({'z': z, 'part': part, 'img': img, 'details': set(img), 'lines': set()})
        for z in by_z:
            try:
                out.append(self._draw(part, z, by_z[z]))
            except KeyError as e:
                raise ValueError(f"part '{part}': a shape lacks {e}")
            except (TypeError, ValueError) as e:
                raise ValueError(f"part '{part}': {e}")
        self.hidden = getattr(self, 'hidden', {})
        self.hidden[part] = {(y + PAD_T) * W + x + PAD_L for x, y in hidden}
        return sorted(out, key=lambda l: l['z'])

    def _arm_z(self, region, part, tight=False):
        """What an arm wears goes with the arm: behind the trunk, or in front of everything the trunk wears."""
        kind, _, side = region.partition('_')
        if kind in ('arm', 'hand') and side:
            lift = 0.1 * (list(self.z).index(part) + 1)
            if f'arm_{side}' in self.body.behind:
                return Z['behind_arm'] + lift
            if f'arm_{side}' in self.body.front:
                return Z['front_arm'] + lift
        return self.z[part] - (0.5 if tight else 0)

    def _draw(self, part, z, shapes):
        # only the window around the shapes is drawn: a boot does not need the whole canvas
        boxes = [Shape(s, i).bbox() for i, s in enumerate(shapes)]
        x0, y0 = max(0, int(min(b[0] for b in boxes)) - 3), max(0, int(min(b[1] for b in boxes)) - 3)
        x1, y1 = min(W, int(max(b[2] for b in boxes)) + 4), min(H, int(max(b[3] for b in boxes)) + 4)
        w, h = max(1, x1 - x0), max(1, y1 - y0)
        r = SceneRenderer({'shapes': [_moved(s, -x0, -y0) for s in shapes], 'size': [w, h]}, self.style, self.pal, w, h)
        img, rep = r.run()
        on = lambda p: (p // w + y0) * W + p % w + x0
        return {'z': z, 'part': part, 'img': {on(p): v for p, v in enumerate(img) if v is not None},
                'details': {on(p) for p in set(r.details) | set(r.tiny_px)},
                'lines': {on(p) for p in set(r.outline) | set(r.inner)}, 'lint': rep}

    # ------------------------------------------------------------ wearing
    def worn(self, parts=None, order_body=True):
        """What the canvas shows when only these parts are worn: {dot: (kind, value, layer z, part)}."""
        parts = [p for p in PARTS if p in self.layers] if parts is None else parts
        hidden = set().union(*[self.hidden[p] for p in parts]) if parts else set()
        stack = [l for p in parts for l in self.layers[p]]
        for z, regions in ((Z['behind_arm'], self.body.behind), (Z['body'], None), (Z['front_arm'], self.body.front)):
            limbs = lambda r: r.replace('hand', 'arm')
            special = self.body.behind | self.body.front
            dots = {(y + PAD_T) * W + x + PAD_L: c for (x, y), c in self.body.dots.items()
                    if (limbs(self.body.region[x, y]) in regions if regions is not None else limbs(self.body.region[x, y]) not in special)}
            stack.append({'z': z, 'part': None, 'img': {p: c for p, c in dots.items() if p not in hidden}, 'lines': set()})
        out = {}
        for l in sorted(stack, key=lambda l: l['z']):
            below = dict(out)
            for p, v in l['img'].items():
                out[p] = ('body' if l['part'] is None else 'cloth', v, l['z'], l['part'])
            if l['part'] is not None and l['z'] > Z['body']:
                self._shadow(out, below, l)
        return out

    def _shadow(self, out, below, layer):
        """One tone darker, just below and right of a layer's edge."""
        mine = layer['img']
        for p in mine:
            x, y = p % W, p // W
            for k in range(1, SHADOW + 1):
                q = (y + k) * W + x + (k + 1) // 2
                if x + k >= W or y + k >= H or q in mine or q not in below or q not in out:
                    continue
                kind, v, z, part = below[q]
                if out[q][1] != v or z >= layer['z']:
                    continue
                if part is not None and any(q in l['details'] or q in l['lines'] for l in self.layers[part] if l['z'] == z):
                    continue
                dark = self.body.darker.get(v, v) if kind == 'body' else self.pal.darker[v]
                if dark is not None and dark != self.pal.darkest():
                    out[q] = (kind, dark, z, part)

    def tidy(self, dots):
        """Clean what stacking left behind: slivers of cloth that show between two layers
        as single dots or as dots held by a corner. -> number of dots changed"""
        keep, n = self.kept(dots), 0
        for _ in range(4):
            changed = {}
            for p, (kind, v, z, part) in dots.items():
                if kind != 'cloth' or p in keep:
                    continue
                near = [dots[q] for q in neighbours(p, W, H) if q in dots and dots[q][0] == 'cloth']
                if any(d[1] == v for d in near) or not near:
                    continue
                own = [d for d in near if d[2:] == (z, part)] or near       # rather a tone of the same cloth
                count = Counter(d[1] for d in own)
                best = max(count, key=lambda c: (count[c], -math.dist(self.pal.lab[c], self.pal.lab[v])))
                changed[p] = (kind, best) + next(d for d in own if d[1] == best)[2:]
            if not changed:
                break
            for p, d in changed.items():        # two neighbours may each want the other's color: one at a time
                if not any(dots[q][:2] == dots[p][:2] for q in neighbours(p, W, H) if q in dots):
                    dots[p] = d
                    n += 1
        return n

    def kept(self, dots):
        """Dots that stand alone on purpose: details, lines, and the body's own drawing."""
        keep = {p for p, d in dots.items() if d[0] == 'body'}
        for layers in self.layers.values():
            for l in layers:
                keep |= {p for p in l['details'] | l['lines'] if p in dots and dots[p][2] == l['z']}
        return keep

    # ------------------------------------------------------------ pictures
    def rgba(self, dots, pal=None, gray_body=False, only=None):
        pal = pal or self.pal
        out = [(0, 0, 0, 0)] * (W * H)
        for p, (kind, v, _, part) in dots.items():
            if kind == 'cloth':
                out[p] = pal.rgb[v] + (255,)
            elif gray_body:
                g = int(105 + 105 * self.body.light[v])
                out[p] = (g, g, min(255, g + 8), 255)
            else:
                out[p] = tuple(v) + (255,)
        return out

    # ------------------------------------------------------------ checks
    def check(self, dots):
        img = [None] * (W * H)
        for p, (kind, v, _, _) in dots.items():
            img[p] = v if kind == 'cloth' else ('b', v)
        keep = self.kept(dots)
        lines = {p for ls in self.layers.values() for l in ls for p in l['lines'] if p in dots and dots[p][2] == l['z']}
        rep = lint(img, W, H, protected=frozenset(keep), line_values=frozenset(), line_mask=lines)
        cloth = {p: d for p, d in dots.items() if d[0] == 'cloth'}
        body = {(y + PAD_T) * W + x + PAD_L for x, y in self.body.dots}
        n = max(1, len(cloth))
        share = Counter(d[3] for d in cloth.values())
        full = {p: len(set().union(*[set(l['img']) for l in ls])) if ls else 0 for p, ls in self.layers.items()}
        ramps = Counter()
        for d in cloth.values():
            ramps[self.pal.names[d[1]].rstrip('012+-') if hasattr(self.pal, 'slots') else d[1]] += 1
        xs = lambda s: (min(p % W for p in s), max(p % W for p in s)) if s else (0, 0)
        no_weapon = {p for p, d in cloth.items() if d[3] != 'weapon'}
        bx, cx = xs(body), xs(no_weapon | {p for p, d in dots.items() if d[0] == 'body'})
        bare = [p for p, d in dots.items() if d[0] == 'body']
        out = {
            'orphan_dots': rep['orphan_dots'], 'stuck_dots': rep['stuck_dots'], 'l_corners': rep['l_corners'],
            'part_share': {p: round(share[p] / n, 2) for p in self.layers},
            'part_visible': {p: round(share[p] / full[p], 2) if full[p] else 0 for p in self.layers},
            'material_share': {m: round(k / n, 2) for m, k in ramps.most_common()},
            'width_vs_body': round((cx[1] - cx[0] + 1) / (bx[1] - bx[0] + 1), 2),
            'outside_body': round(len(no_weapon - body) / len(body), 2),
            'skin_left': round(len(bare) / len(body), 2),
            'skin_specks': [[p % W - PAD_L, p // W - PAD_T] for p in _specks(set(bare), 4)],
            'lost_borders': self._lost(dots),
        }
        for k in ('orphan_examples', 'stuck_examples', 'l_corner_examples'):
            if rep.get(k):
                out[k] = [[x - PAD_L, y - PAD_T] for x, y in rep[k]]
        out['notes'] = self._notes(out)
        return out

    def _lost(self, dots):
        """Pairs of parts whose colors are so close where they meet that the border does not read."""
        lab, seen, close = self.pal.lab, Counter(), Counter()
        for p, d in dots.items():
            if d[0] != 'cloth':
                continue
            for q in ((p + 3) if p % W < W - 3 else None, p + 3 * W):      # past the 1-dot outline
                e = dots.get(q)
                if e and e[0] == 'cloth' and e[3] != d[3]:
                    pair = tuple(sorted((d[3], e[3])))
                    seen[pair] += 1
                    close[pair] += math.dist(lab[d[1]], lab[e[1]]) < 0.07
        return [f'{a}/{b}' for (a, b), n in seen.items() if n >= 12 and close[a, b] / n > 0.5]

    @staticmethod
    def _notes(c):
        out = []
        if c['skin_specks']:
            out.append(f"skin shows through in specks at {c['skin_specks'][:4]}: widen 'loose' or cover it")
        for p, v in c['part_visible'].items():
            if v < 0.25:
                out.append(f"'{p}' is {round((1 - v) * 100)} % hidden when everything is worn")
        for pair in c['lost_borders']:
            out.append(f"{pair}: the colors are nearly the same where they meet; move one a tone apart or add a trim")
        shares = list(c['material_share'].values())
        if len(shares) >= 3 and shares[0] < 0.4:
            out.append('no main color: the biggest material covers under 40 %')
        if c['part_share'] and max(c['part_share'].values()) < 0.3:
            out.append('no leading part: the biggest part covers under 30 %')
        return out


def _specks(dots, size):
    left, out = set(dots), []
    while left:
        p = left.pop()
        comp, q = [p], [p]
        while q:
            for n in neighbours(q.pop(), W, H, N8):
                if n in left:
                    left.remove(n)
                    comp.append(n)
                    q.append(n)
        if len(comp) < size:
            out += comp[:1]
    return out
