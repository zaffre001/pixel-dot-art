"""Color helpers: hex <-> RGB, sRGB -> OKLab, perceptual distance.

OKLab is used everywhere a "how similar are these two colors" question is
asked, because plain RGB distance groups colors badly (dark blues and dark
greens look 'close' in RGB but not to the eye).
"""
import math


def hex_to_rgb(h):
    h = str(h).strip().lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"bad hex color: {h!r}")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgb_to_hex(rgb):
    return '#%02x%02x%02x' % tuple(int(v) for v in rgb[:3])


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _cbrt(x):
    return x ** (1.0 / 3.0) if x >= 0 else -((-x) ** (1.0 / 3.0))


def rgb_to_oklab(rgb):
    r, g, b = (_lin(v) for v in rgb[:3])
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = _cbrt(l), _cbrt(m), _cbrt(s)
    return (
        0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
        1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
        0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_,
    )


def lab_dist(p, q):
    return math.sqrt((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2)


def chroma(lab):
    return math.hypot(lab[1], lab[2])


def hue_deg(lab):
    return math.degrees(math.atan2(lab[2], lab[1])) % 360.0


def oklch_to_rgb(L, C, h):
    """OKLCH (hue in degrees) -> 8-bit RGB. A color outside sRGB keeps its
    lightness and hue and gives up chroma."""
    def linear(c):
        a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
        l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        return (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
                -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
                -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)

    def inside(c):
        return all(-1e-4 <= v <= 1 + 1e-4 for v in linear(c))
    L = max(0.0, min(1.0, L))
    if not inside(C):
        lo, hi = 0.0, C
        for _ in range(20):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if inside(mid) else (lo, mid)
        C = lo
    return tuple(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
                 for v in (max(0.0, min(1.0, v)) for v in linear(C)))
