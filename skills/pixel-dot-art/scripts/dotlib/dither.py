"""Dither / stipple patterns.

Ordered (positional) dithering compares a mix ratio f in [0, 1] against a
fixed threshold matrix, so the same ratio always yields the same tidy,
tileable pattern -- that is why pixel artists prefer it over error diffusion
(Floyd-Steinberg etc.), which scatters 'random' dots and creates noise.

Every mode here mixes exactly TWO colors that sit next to each other on a
ramp. Mixing distant colors (or 3+ colors) is what makes dithering look dirty.
"""


def _bayer(n):
    m = [[0]]
    size = 1
    while size < n:
        m = ([[4 * v + 0 for v in row] + [4 * v + 2 for v in row] for row in m] +
             [[4 * v + 3 for v in row] + [4 * v + 1 for v in row] for row in m])
        size *= 2
    return m


_MATS = {
    # f > threshold -> upper color. checker: f in (.25,.75) gives a pure 50% checkerboard
    'checker': [[0.25, 0.75], [0.75, 0.25]],
}
for _n in (2, 4, 8):
    _m = _bayer(_n)
    _MATS[f'bayer{_n}'] = [[(v + 0.5) / (_n * _n) for v in row] for row in _m]

ORDERED_MODES = tuple(_MATS)
ERROR_MODES = ('floyd', 'atkinson')
ALL_MODES = ('none',) + ORDERED_MODES + ERROR_MODES


def threshold(mode, x, y):
    m = _MATS[mode]
    n = len(m)
    return m[y % n][x % n]


def pick_upper(mode, f, x, y):
    """True -> use the upper (lighter) color of the pair."""
    if mode == 'none' or mode not in _MATS:
        return f >= 0.5
    return f > threshold(mode, x, y)


# ---------------------------------------------------------------- stipple
# Stipple sites come from a 16x16 tile filled by best-candidate sampling
# (a cheap blue noise): each new site is the farthest of a few random free
# cells, and its 8 neighbours are then blocked. So
#   * no two sites ever touch, not even diagonally (dots never clump), and
#   * any prefix of the order (= any density) is evenly spread but irregular,
#     which reads as hand-placed 점묘 rather than a mechanical grid.
_T = 16


def _blue_sites():
    """Mitchell's best-candidate sampling on a 16x16 torus (deterministic)."""
    import random
    rng = random.Random(1234)
    sites, blocked = [], set()
    free = [(x, y) for y in range(_T) for x in range(_T)]
    while free:
        best, bestd = None, -1.0
        for c in rng.sample(free, min(6, len(free))):
            d = min((min(abs(c[0] - s[0]), _T - abs(c[0] - s[0])) ** 2 +
                     min(abs(c[1] - s[1]), _T - abs(c[1] - s[1])) ** 2 for s in sites), default=1e9)
            if d > bestd:
                best, bestd = c, d
        sites.append(best)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                blocked.add(((best[0] + dx) % _T, (best[1] + dy) % _T))
        free = [c for c in free if c not in blocked]
    return {c: (r + 0.5) / len(sites) for r, c in enumerate(sites)}


_SITE_RANK = _blue_sites()
STIPPLE_MAX_FILL = len(_SITE_RANK) / float(_T * _T)   # ~0.2 of all dots at density 1.0


def stipple_rank(x, y):
    """None if (x, y) is not a stipple site, else its rank in [0, 1)."""
    return _SITE_RANK.get((x % _T, y % _T))


# ---------------------------------------------------------------- error diffusion
KERNELS = {
    'floyd': [((1, 0), 7 / 16), ((-1, 1), 3 / 16), ((0, 1), 5 / 16), ((1, 1), 1 / 16)],
    # Atkinson only spreads 6/8 of the error: lighter, more contrasty, less mush.
    'atkinson': [((1, 0), 1 / 8), ((2, 0), 1 / 8), ((-1, 1), 1 / 8), ((0, 1), 1 / 8),
                 ((1, 1), 1 / 8), ((0, 2), 1 / 8)],
}
