"""Materials with their own ramp, and recoloring by swapping ramps.

A scene may name its materials and give each one only a middle color:

  "materials": {"cloak": "#8f2433", "trim": {"mid": "#c89a45", "opposite": "cloak"}},
  "colorings": {"white": {"cloak": "#b9b3c4"}}

The other four tones follow from the middle one (`five_tones`). A sprite is
rendered once; a coloring keeps every dot's tone number and swaps the ramps, so
all colorings share exactly the same dots. Scenes without "materials" are not
affected: the fixed palette stays the default.

The numbers were measured on 52 ramps of game costumes (references/coloring.md,
sections 9 and 10; coloring-data.md). Hues that were not measured (green, purple) keep their hue.
"""
import math

from .color import hex_to_rgb, rgb_to_hex, rgb_to_oklab, chroma, hue_deg, oklch_to_rgb
from .palette import Palette
from .surface import SURFACES

# lightness of the five tones, by the lightness of the middle one. Dark cloth
# gets a narrow range, light cloth a wide one. .24-.82 is measured; the first
# and last row only carry the curve to black and white.
SPACING = [
    (0.00, 0.00, 0.00, 0.05, 0.12),
    (0.15, 0.19, 0.24, 0.32, 0.42),
    (0.22, 0.26, 0.33, 0.43, 0.54),
    (0.31, 0.36, 0.45, 0.56, 0.68),
    (0.42, 0.49, 0.60, 0.72, 0.83),
    (0.52, 0.62, 0.74, 0.86, 0.95),
    (0.57, 0.69, 0.82, 0.93, 0.99),
    (0.74, 0.87, 1.00, 1.00, 1.00),
]
# per 1.0 of lightness: hue turn in degrees, chroma change below / above the middle tone
SHIFT = {
    'plain': (0, 0.0, -1.0),    # black, white, navy, and every hue that was not measured
    'red': (20, 2.0, 1.5),      # deepens as it gets lighter
    'pink': (35, -0.5, -2.0),
    'warm': (90, 0.0, -1.5),    # gold, cream, brown: turns from red-brown to yellow
}
TONES = ('-2', '-1', '', '+1', '+2')
MID = 2
# a trim closer than CLEAR to its cloth disappears; these lightnesses put it on the other side
CLEAR, TRIM_LIGHT, TRIM_DARK = 0.22, 0.72, 0.38


def family(L, C, h):
    if C < 0.03:
        return 'plain'
    if h >= 345 or h < 30:
        return 'red' if L < 0.6 else 'pink'
    return 'warm' if h < 110 else 'plain'


def shade(mid, L):
    """The color of material `mid` (hex) at lightness L (0-1)."""
    lab = rgb_to_oklab(hex_to_rgb(mid))
    C, h = chroma(lab), hue_deg(lab)
    turn, below, above = SHIFT[family(lab[0], C, h)]
    d = L - lab[0]
    C *= max(0.2, min(1.6, 1 + (above if d > 0 else below) * d))
    return rgb_to_hex(oklch_to_rgb(L, C, h + turn * d))


def spacing(L):
    """Five lightnesses, dark to light, for a middle tone of lightness L."""
    L = max(0.0, min(1.0, L))
    for a, b in zip(SPACING, SPACING[1:]):
        if L <= b[MID]:
            f = (L - a[MID]) / (b[MID] - a[MID])
            return [x + (y - x) * f for x, y in zip(a, b)]


def five_tones(mid):
    """['#hex'] * 5, dark to light; the middle one is `mid` itself."""
    mid = rgb_to_hex(hex_to_rgb(mid))
    out = [shade(mid, L) for L in spacing(rgb_to_oklab(hex_to_rgb(mid))[0])]
    out[MID] = mid
    return out


def set_against(mid, cloth):
    """`mid`, or the same color moved to the other side when it is too close to `cloth` in lightness."""
    L, Lc = (rgb_to_oklab(hex_to_rgb(c))[0] for c in (mid, cloth))
    if abs(L - Lc) >= CLEAR:
        return mid
    return shade(mid, min(TRIM_DARK, Lc - CLEAR) if Lc >= 0.55 else max(TRIM_LIGHT, Lc + CLEAR))


def _spec(name, v):
    """'#hex' | [five '#hex'] | {'mid' or 'ramp', 'opposite', 'surface'} -> dict of those keys"""
    v = dict(v) if isinstance(v, dict) else {'ramp': v} if isinstance(v, (list, tuple)) else {'mid': v}
    unknown = set(v) - {'mid', 'ramp', 'opposite', 'surface'}
    if unknown:
        raise ValueError(f"material '{name}': unknown key {', '.join(sorted(unknown))}; use mid, ramp, opposite, surface")
    if v.get('surface', 'cloth') not in SURFACES:
        raise ValueError(f"material '{name}': unknown surface {v['surface']!r}; use {', '.join(SURFACES)}")
    if 'ramp' in v and len(v['ramp']) != 5:
        raise ValueError(f"material '{name}': ramp needs five colors, dark to light")
    for c in list(v.get('ramp', [])) + [v[k] for k in ('mid',) if k in v]:
        try:
            hex_to_rgb(c)
        except ValueError:
            raise ValueError(f"material '{name}': {c!r} is not a color like '#8f2433'") from None
    return v


class MaterialPalette(Palette):
    """The base palette plus five entries per material. Everything that picks a
    color by itself (automatic ramps, black, nearest color) still sees only the
    base palette."""

    def __init__(self, base, materials, colorings=None):
        self.__dict__.update({k: (list(v) if isinstance(v, list) else v) for k, v in base.__dict__.items()})
        self.name_to_idx = dict(base.name_to_idx)
        self.n_base = len(base.rgb)
        self.specs = {str(n).lower(): _spec(n, v) for n, v in materials.items()}
        self.colorings = {c: {str(n).lower(): _spec(n, v) for n, v in m.items()} for c, m in (colorings or {}).items()}
        for n, v in self.specs.items():
            if 'mid' not in v and 'ramp' not in v:
                raise ValueError(f"material '{n}' needs a middle color ('mid') or five colors ('ramp')")
        for c, m in self.colorings.items():
            for n in m:
                if n not in self.specs:
                    raise ValueError(f"coloring '{c}': unknown material '{n}'; the scene has: {', '.join(self.specs)}")
                if 'surface' in m[n]:
                    raise ValueError(f"coloring '{c}': a coloring keeps every tone, so '{n}' cannot change its surface")
        self.surfaces = {n: v['surface'] for n, v in self.specs.items() if 'surface' in v}
        self.slots = {}
        for n in self.specs:
            if n in base.name_to_idx:
                raise ValueError(f"material '{n}' has the name of a palette color; pick another name")
            self.slots[n] = list(range(len(self.names), len(self.names) + 5))
            self.names += [n + t for t in TONES]
        self.name_to_idx.update({n: i for i, n in enumerate(self.names) if i >= self.n_base})
        self.ramps, self.moved = self._ramps({})
        self._fill()

    def _ramps(self, changes):
        """{material: five hex} for one coloring, and the trims that had to change sides."""
        spec = {n: {**({'opposite': s['opposite']} if 'opposite' in s else {}), **changes.get(n, s)} for n, s in self.specs.items()}
        mid = {}
        for n, s in spec.items():
            if 'mid' not in s and 'ramp' not in s:
                s['mid'] = self.specs[n].get('mid') or self.specs[n]['ramp'][MID]
            mid[n] = s['ramp'][MID] if 'ramp' in s else s['mid']
        ramps, moved = {}, []
        for n, s in spec.items():
            if 'ramp' in s:
                ramps[n] = [rgb_to_hex(hex_to_rgb(c)) for c in s['ramp']]
                continue
            m = mid[n]
            if s.get('opposite'):
                cloth = str(s['opposite']).lower()
                if cloth not in mid:
                    raise ValueError(f"material '{n}': opposite '{cloth}' is not a material of this scene")
                m = set_against(m, mid[cloth])
                if m != mid[n]:
                    moved.append(n)
            ramps[n] = five_tones(m)
        return ramps, moved

    def _fill(self):
        self.hex = self.hex[:self.n_base] + [c for n in self.slots for c in self.ramps[n]]
        self.rgb = [hex_to_rgb(h) for h in self.hex]
        self.lab = [rgb_to_oklab(c) for c in self.rgb]

    def recolored(self, name):
        """The same palette slots with the ramps of coloring `name`."""
        new = object.__new__(MaterialPalette)
        new.__dict__.update(self.__dict__)
        new.ramps, new.moved = self._ramps(self.colorings[name])
        new._fill()
        return new

    def as_json(self):
        """Loadable with --palette; "colorings" holds the ramps to swap in."""
        ramps = {n: [self.names[i] for i in s] for n, s in self.slots.items()}
        return {'id': self.id, 'name': self.name,
                'colors': [{'name': n, 'hex': h} for n, h in zip(self.names, self.hex)],
                'ramps': {**self.ramp_overrides, **ramps},
                'materials': self.ramps,
                'colorings': {c: self.recolored(c).ramps for c in self.colorings}}

    # ------------------------------------------------------------ lookup
    def nearest(self, lab, candidates=None):
        return super().nearest(lab, range(self.n_base) if candidates is None else candidates)

    def darkest(self):
        return min(range(self.n_base), key=lambda i: self.lab[i][0])

    def lightest(self):
        return max(range(self.n_base), key=lambda i: self.lab[i][0])

    def ramp(self, base, explicit=None):
        b = self.index(base)
        if explicit is None and b >= self.n_base:
            slot = self.slots[list(self.slots)[(b - self.n_base) // 5]]
            return list(slot), slot.index(b)
        return super().ramp(base, explicit)
