"""Colors without a limit: every material has its own ramp of five tones.

`OpenPalette` is the default. A shape's material is a name from
palettes/open.json, any '#rrggbb', or a name the scene defines itself -- each
stands for a middle tone, and the other four follow from it (`five_tones`):

  "materials": {"cloak": "#8f2433", "trim": {"mid": "#c89a45", "opposite": "cloak"}},
  "colorings": {"white": {"cloak": "#b9b3c4"}}

A sprite is rendered once; a coloring keeps every dot's tone number and swaps
the ramps, so all colorings share exactly the same dots. A fixed palette (asked
for by name) stays fixed: each material becomes its nearest color, see FixedPalette.

The numbers were measured on 52 ramps of game costumes (references/coloring.md,
sections 9 and 10; coloring-data.md). Hues that were not measured (green, purple) keep their hue.
"""
import math
import re

from .color import hex_to_rgb, rgb_to_hex, rgb_to_oklab, chroma, hue_deg, oklch_to_rgb
from .palette import Palette, load_palette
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


def _materials(materials, colorings):
    """The scene's words, checked: ({name: spec}, {coloring: {name: spec}})"""
    specs = {str(n).lower(): _spec(n, v) for n, v in (materials or {}).items()}
    colorings = {c: {str(n).lower(): _spec(n, v) for n, v in m.items()} for c, m in (colorings or {}).items()}
    for n, v in specs.items():
        if 'mid' not in v and 'ramp' not in v:
            raise ValueError(f"material '{n}' needs a middle color ('mid') or five colors ('ramp')")
        if n == 'ink':
            raise ValueError("'ink' is the darkest color all materials share; pick another name for this material")
    return specs, colorings


def _surfaces(specs):
    return {n: v['surface'] for n, v in specs.items() if 'surface' in v}


class OpenPalette(Palette):
    """No color limit: 'ink', and five entries per material. Materials that are
    not defined by the scene are added the first time they are used, so the
    palette of a sprite is exactly the ramps of what is in it."""

    def __init__(self, data, materials=None, colorings=None):
        super().__init__({'id': data['id'], 'name': data['name'], 'colors': [{'name': 'ink', 'hex': data['ink']}]})
        self.data = data
        self.named = {k.lower(): v for k, v in data['mids'].items()}
        self.specs, self.colorings = _materials(materials, colorings)
        for v in list(self.specs.values()):
            self._define(str(v.get('opposite', '')).lower())
        for c, m in self.colorings.items():
            for n in m:
                if not self._define(n):
                    raise ValueError(f"coloring '{c}': unknown material '{n}'; use a name from the scene's \"materials\", "
                                     "a color name or '#rrggbb'")
                if 'surface' in m[n]:
                    raise ValueError(f"coloring '{c}': a coloring keeps every tone, so '{n}' cannot change its surface")
        self.surfaces = _surfaces(self.specs)
        self.n_base, self.slots = 1, {}
        for n in self.specs:
            self._slot(n)
        self.ramps, self.moved = self._ramps({})
        self._fill()

    def scene(self, materials=None, colorings=None):
        """This palette for one scene."""
        return OpenPalette(self.data, materials, colorings)

    def _define(self, n):
        """Make sure material n has a spec: its own, a named middle tone, or a hex. False: no such color."""
        if n not in self.specs:
            if n in self.named:
                self.specs[n] = {'mid': self.named[n]}
            elif n.startswith('#'):
                self.specs[n] = {'mid': rgb_to_hex(hex_to_rgb(n))}
            else:
                return False
        return True

    def _slot(self, n):
        k = len(self.names)
        self.slots[n] = list(range(k, k + 5))
        self.names += [n + t for t in TONES]
        self.name_to_idx.update({n + t: k + i for i, t in enumerate(TONES)})
        self.darker += [None] + self.slots[n][:-1]
        self.lighter += self.slots[n][1:] + [None]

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
        new = object.__new__(OpenPalette)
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
    def darkest(self):
        return 0            # ink

    def _use(self, spec):
        """The material a name or hex stands for, added when it is new; None if there is none."""
        n = str(spec).strip().lower()
        if n not in self.slots:
            if not self._define(n):
                return None
            self._slot(n)
            self.ramps, self.moved = self._ramps({})
            self._fill()
        return n

    def index(self, spec):
        """One flat color (eyes, glints, lines). 'black' and 'white' mean ink and
        the lightest white here, unless the scene has materials of that name."""
        if isinstance(spec, int):
            return super().index(spec)
        s = str(spec).strip().lower()
        if self.specs.get(s, {'mid': self.named.get(s)}) == {'mid': self.named.get(s)}:
            s = {'black': 'ink', 'white': 'white+2'}.get(s, s)
        if s in self.name_to_idx:
            return self.name_to_idx[s]
        if self._use(re.sub(r'[+-][12]$', '', s)) is None:
            raise ValueError(f"unknown color {spec!r}; use '#rrggbb', a name from the scene's \"materials\", "
                             f"or one of: ink, {', '.join(self.named)}")
        return self.name_to_idx[s]

    def ramp(self, base, explicit=None):
        if explicit is None:
            if isinstance(base, int):
                if base >= self.n_base:
                    slot = self.slots[self.names[base - (base - self.n_base) % 5 + MID]]
                    return list(slot), slot.index(base)
            else:
                n = self._use(base)
                if n is not None:
                    return list(self.slots[n]), MID
        return super().ramp(base, explicit)

    def describe(self):
        lines = [f'{self.name}: middle tone -> five tones, dark to light. Any #rrggbb works the same way.']
        for n, c in self.named.items():
            lines.append(f'  {n:>9} {c} : ' + ' '.join(five_tones(c)))
        return '\n'.join(lines)


class FixedPalette(Palette):
    """A fixed palette for a scene written with materials or open color names:
    each becomes the palette's nearest color, and nothing outside it appears."""

    def __init__(self, base, open_palette, materials=None):
        self.__dict__.update(base.__dict__)
        specs, _ = _materials(materials, None)
        mids = {**open_palette.named, 'ink': open_palette.hex[0],
                **{n: v['ramp'][MID] if 'ramp' in v else v['mid'] for n, v in specs.items()}}
        self.surfaces = _surfaces(specs)
        self.alias = {n: self.nearest(rgb_to_oklab(hex_to_rgb(c))) for n, c in mids.items()
                      if n not in self.name_to_idx or n in specs}

    def index(self, spec):
        s = str(spec).strip().lower()
        if s in getattr(self, 'alias', {}):
            return self.alias[s]
        m = re.match(r'(.+)([+-][12])$', s)
        return self.tone(m.group(1), int(m.group(2))) if m else super().index(spec)


def scene_palette(spec, scene):
    """The palette a scene is drawn with. spec: palette id or path."""
    pal = load_palette(spec)
    if isinstance(pal, OpenPalette):
        return pal.scene(scene.get('materials'), scene.get('colorings'))
    return FixedPalette(pal, load_palette('open'), scene.get('materials'))
