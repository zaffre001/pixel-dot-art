"""The five tones of a material (references/coloring.md, rules 9-11).

A material has ONE colour, its middle tone as it is seen. The other four follow from it: first the distances in lightness, then the turn of
the hue. The numbers were measured on 52 ramps of game costumes. A light of another hour does not touch the tones: it only swaps the ramps,
by leading every material along one path of hues (`Path`).
"""
import math

from .color import chroma, hex_to_rgb, hue_deg, oklch_to_rgb, rgb_to_oklab

# lightness of the five tones for a middle tone of that lightness: dark cloth has a narrow range, light cloth a wide one.
# .24-.82 is measured; the first and the last row only carry the curve on to black and white
SPACING = ((0., 0., 0., .05, .12), (.15, .19, .24, .32, .42), (.22, .26, .33, .43, .54), (.31, .36, .45, .56, .68), (.42, .49, .60, .72, .83),
           (.52, .62, .74, .86, .95), (.57, .69, .82, .93, .99), (.74, .87, 1., 1., 1.))
# for 1.0 of lightness: turn of the hue in degrees, change of chroma below and above the middle tone
SHIFT = {'plain': (0, 0., -1.), 'red': (20, 2., 1.5), 'pink': (35, -.5, -2.), 'warm': (90, 0., -1.5)}


def family(L, C, h):
    """black, white, navy (and green and purple, which were not measured) keep their hue; red deepens as it gets lighter;
    gold, cream, hair, skin and brown turn from red-brown to yellow"""
    if C < .03:
        return 'plain'
    if h >= 345 or h < 30:
        return 'red' if L < .6 else 'pink'
    return 'warm' if h < 110 else 'plain'


def spacing(L):
    for a, b in zip(SPACING, SPACING[1:]):
        if L <= b[2] or b[2] == 1.:
            f = (L - a[2]) / (b[2] - a[2])
            return [x + (y - x) * f for x, y in zip(a, b)]


def five_tones(color):
    """[(L, C, h)] * 5 from dark to light; the middle one is the colour itself"""
    lab = rgb_to_oklab(hex_to_rgb(color) if isinstance(color, str) else color)
    return tones_of(lab[0], chroma(lab), hue_deg(lab))


def tones_of(L0, C0, h0):
    turn, below, above = SHIFT[family(L0, C0, h0)]
    out = []
    for L in spacing(L0):
        d = L - L0
        out.append((L, C0 * max(.2, min(1.6, 1 + (above if d > 0 else below) * d)), h0 + turn * d))
    return out


class Path:
    """All materials on one way of hues, from the dark end to the light end (rule 11, the second way).
    stops: (lightness, hue, chroma).   pull: how far a material leaves its own hue at the middle tone, next to it, and at both ends.
    dim: (a, b): lightness becomes a + b x lightness."""

    def __init__(self, stops, pull=(.3, .6, .85), dim=(0., 1.)):
        self.stops, self.pull, self.dim = stops, pull, dim

    def at(self, L):
        s = self.stops
        for (l0, h0, c0), (l1, h1, c1) in zip(s, s[1:]):
            if L <= l1 or l1 == s[-1][0]:
                f = max(0., min(1., (L - l0) / (l1 - l0)))
                turn = (h1 - h0 + 180) % 360 - 180
                return h0 + turn * f, c0 + (c1 - c0) * f

    def lead(self, tones, hold=1.):
        """hold < 1: a material that keeps more of its own colour (skin). Pale and grey things take less of the path's colour than red ones."""
        out, much = [], min(1., .35 + 4 * tones[2][1])
        for i, (L, C, h) in enumerate(tones):
            L = self.dim[0] + self.dim[1] * L
            w, (ph, pc) = self.pull[abs(i - 2)] * hold, self.at(L)
            pc *= much
            a = C * math.cos(math.radians(h)) * (1 - w) + pc * math.cos(math.radians(ph)) * w
            b = C * math.sin(math.radians(h)) * (1 - w) + pc * math.sin(math.radians(ph)) * w
            out.append((L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360))
        return out


class Curve:
    """All materials bend toward one hue as they get darker, and white things are truly white, as in a photo with its white balance set
    (rule 11, the second way; made on the maintainer's word). tools/color_editor.py shows these numbers as sliders.
    A hue is turned, not mixed, so that nothing gets muddy on the way: blue passes through violet, green through olive, skin through coral.
    hue: where the dark end goes.   pull: how far each of the five tones turns, dark to light.   tint: chroma that grey and white things take on in the dark.
    dim: (a, b): lightness becomes a + b x lightness.   sat: chroma of everything;  reds: chroma of what is near red.
    cool, green: a step from yellow to blue and from red to green (OKLab's b and a axes).
    white: 0-1, how far the light tones of pale things lose their cast and rise toward the lightness top. They stay light when dim lowers the rest;
    strong colours such as gold, and skin and hair, keep theirs."""

    def __init__(self, hue, pull, tint=.03, dim=(0., 1.), sat=1., reds=1., cool=0., green=0., white=0., top=.95):
        self.hue, self.pull, self.tint, self.dim, self.sat, self.reds = hue, pull, tint, dim, sat, reds
        self.cool, self.green, self.white, self.top = cool, green, white, top

    def lead(self, tones, hold=1.):
        out, own = [], .5 + .5 * hold
        for (L, C, h), w in zip(tones, self.pull):
            turn = (self.hue - h + 180) % 360 - 180
            C, h = C + max(0., self.tint * (1 - C / .1)) * w, math.radians(h + turn * w)
            a, b = C * math.cos(h) - self.green * own, C * math.sin(h) - self.cool * own
            C, h = math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
            pale = self.white * (hold == 1.) * max(0., min(1., (L - .72) / .14)) * max(0., min(1., (.085 - C) / .03))
            red = max(0., 1 - abs((h - 22 + 180) % 360 - 180) / 45)
            L = max(0., self.dim[0] + self.dim[1] * L)
            out.append((L + (self.top - L) * .6 * pale, C * (1 - pale) * self.sat * (1 + (self.reds - 1) * red), h))
        return out


def colors(color, path=None, hold=1.):
    """five (r, g, b), dark to light"""
    tones = five_tones(color)
    mid = hex_to_rgb(color) if isinstance(color, str) else tuple(color)
    out = [oklch_to_rgb(*t) for t in (path.lead(tones, hold) if path else tones)]
    if not path:
        out[2] = mid
    return out


def outline(color, path=None, hold=1.):
    """(r, g, b): the darkest colour of an outline in the simple way (cel.py), the lowest tone of the ramp that has the shade of the colour as its middle.
    The next one of that ramp is the deep tone of the colour itself, so light, middle, shade and the two of the line are five tones of one ramp."""
    tones = tones_of(*five_tones(color)[1])
    return oklch_to_rgb(*(path.lead(tones, hold) if path else tones)[0])


# violet to yellow and violet to pale blue, measured on the two examples of such costumes in references/coloring/hue-path.png
DUSK = ((.20, 320, .06), (.27, 350, .09), (.36, 354, .105), (.46, 16, .13), (.60, 40, .13), (.75, 62, .125), (.86, 84, .13), (.96, 96, .07))
MOON = ((.20, 297, .06), (.27, 296, .086), (.36, 287, .10), (.46, 277, .11), (.52, 269, .13), (.60, 258, .12), (.66, 250, .13), (.80, 232, .11), (.95, 212, .05))


# the simple way by day (dotlib/cel.py); tools/color_editor.py writes this line. With no pull and dim=(0, 1) every tone is that of the guide
RED = Curve(18, (0, 0, 0, 0, 0), dim=(0, 1))
