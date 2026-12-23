"""Palettes. The default is "open": no color limit, see materials.py. This file
holds the fixed ones (asked for by name) and their automatic light/shadow ramps.

A *ramp* is an ordered run of palette colors from dark to light that read as
"the same material under different light". In a fixed palette you cannot
invent new shades, so every color's shadow and highlight must be borrowed from
another palette entry. `Palette` finds, for every color, the best darker and
lighter neighbour in OKLab space and chains them into ramps.

Cost of picking j as the shadow of i (lower is better):
  * the lightness step should be close to IDEAL_STEP (not too subtle, not a jump)
  * the chroma/hue should stay close to i, but nudged toward a cool hue
    (shadows go blue/purple) -- for highlights nudged toward warm/yellow.
    This "hue shifting" is what makes hand-made pixel art ramps feel alive.
Palette JSON may pin ramps by hand under "ramps": {"red": ["black", ...]}.
"""
import json
import math
import os

from .color import hex_to_rgb, rgb_to_oklab, lab_dist, rgb_to_hex

SKILL_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PALETTE_DIR = os.path.join(SKILL_ROOT, 'palettes')

MIN_STEP = 0.035   # OKLab L: smaller steps are not a visible shade change
IDEAL_STEP = 0.13
COOL = (0.010, -0.030)   # ab nudge for shadows (toward blue/purple)
WARM = (-0.006, 0.030)   # ab nudge for highlights (toward yellow)
AB_WEIGHT = 2.2


class Palette:
    def __init__(self, data):
        self.id = data.get('id', 'custom')
        self.name = data.get('name', self.id)
        cols = data['colors']
        self.hex = []
        self.names = []
        for i, c in enumerate(cols):
            if isinstance(c, str):
                c = {'name': f'c{i}', 'hex': c}
            self.hex.append(rgb_to_hex(hex_to_rgb(c['hex'])))
            self.names.append(str(c.get('name', f'c{i}')).lower())
        self.rgb = [hex_to_rgb(h) for h in self.hex]
        self.lab = [rgb_to_oklab(c) for c in self.rgb]
        self.name_to_idx = {n: i for i, n in enumerate(self.names)}
        self.ramp_overrides = {k.lower(): v for k, v in (data.get('ramps') or {}).items()}
        self._build_neighbours()

    # ------------------------------------------------------------ lookup
    def __len__(self):
        return len(self.rgb)

    def index(self, spec):
        """name | '#hex' (snapped to nearest) | int | 'c<n>' -> palette index."""
        if isinstance(spec, int):
            if 0 <= spec < len(self):
                return spec
            raise ValueError(f'palette index out of range: {spec}')
        s = str(spec).strip().lower()
        if s in self.name_to_idx:
            return self.name_to_idx[s]
        if s.startswith('#'):
            return self.nearest(rgb_to_oklab(hex_to_rgb(s)))
        if s.startswith('c') and s[1:].isdigit():
            return self.index(int(s[1:]))
        raise ValueError(f"unknown color {spec!r}; palette '{self.id}' has: {', '.join(self.names)}")

    def nearest(self, lab, candidates=None):
        cand = range(len(self)) if candidates is None else candidates
        return min(cand, key=lambda i: lab_dist(lab, self.lab[i]))

    def darkest(self):
        return min(range(len(self)), key=lambda i: self.lab[i][0])

    def lightest(self):
        return max(range(len(self)), key=lambda i: self.lab[i][0])

    # ------------------------------------------------------------ ramps
    def _pick(self, i, direction):
        Li, ai, bi = self.lab[i]
        nudge = COOL if direction < 0 else WARM
        ta, tb = ai * 0.85 + nudge[0], bi * 0.85 + nudge[1]
        best, best_cost = None, 1e9
        for j in range(len(self)):
            if j == i:
                continue
            Lj, aj, bj = self.lab[j]
            dL = (Li - Lj) if direction < 0 else (Lj - Li)
            if dL < MIN_STEP:
                continue
            cost = abs(dL - IDEAL_STEP) + AB_WEIGHT * math.hypot(aj - ta, bj - tb)
            if cost < best_cost:
                best, best_cost = j, cost
        return best

    def _build_neighbours(self):
        n = len(self)
        self.darker = [self._pick(i, -1) for i in range(n)]
        self.lighter = [self._pick(i, +1) for i in range(n)]

    def ramp(self, base, explicit=None):
        """Return (ramp_indices_dark_to_light, base_position)."""
        b = self.index(base)
        spec = explicit if explicit is not None else self.ramp_overrides.get(self.names[b])
        if spec:
            r = [self.index(c) for c in spec]
            if b in r:
                return r, r.index(b)
            # base not in the list: put it where its lightness fits
            r = sorted(set(r + [b]), key=lambda i: self.lab[i][0])
            return r, r.index(b)
        down, cur = [], b
        while self.darker[cur] is not None:
            cur = self.darker[cur]
            down.append(cur)
        up, cur = [], b
        while self.lighter[cur] is not None:
            cur = self.lighter[cur]
            up.append(cur)
        r = list(reversed(down)) + [b] + up
        return r, len(down)

    def tone(self, base, offset, explicit=None):
        """Palette index `offset` steps from base along its ramp (clamped)."""
        r, p = self.ramp(base, explicit)
        return r[max(0, min(len(r) - 1, p + offset))]

    def describe(self):
        lines = [f'{self.name} ({self.id}) -- ramps (dark -> light, [base]):']
        for i in sorted(range(len(self)), key=lambda k: self.lab[k][0]):
            r, p = self.ramp(i)
            names = [(f'[{self.names[k]}]' if n == p else self.names[k]) for n, k in enumerate(r)]
            lines.append(f'  {self.names[i]:>11} {self.hex[i]}  L={self.lab[i][0]:.2f}  : ' + ' > '.join(names))
        return '\n'.join(lines)


def load_palette(spec):
    """Palette id (open, db16, pico8, ...), a .json path, or a Lospec .hex file."""
    path = spec
    if not os.path.exists(path):
        path = os.path.join(PALETTE_DIR, f'{spec}.json')
    if not os.path.exists(path):
        avail = sorted(f[:-5] for f in os.listdir(PALETTE_DIR) if f.endswith('.json'))
        raise SystemExit(f"palette '{spec}' not found. built-in: {', '.join(avail)}")
    if path.endswith('.hex') or path.endswith('.txt'):
        with open(path) as f:
            cols = [ln.strip() for ln in f if ln.strip()]
        return Palette({'id': os.path.basename(path).rsplit('.', 1)[0], 'colors': cols})
    with open(path) as f:
        data = json.load(f)
    if 'mids' in data:
        from .materials import OpenPalette
        return OpenPalette(data)
    return Palette(data)
