"""Clean-up rules that keep the grid free of stray dots.

Vocabulary (pixel-art terms):
  orphan       a dot with no same-colored neighbour in its 8-neighbourhood.
  stuck dot    a dot that touches its own color only diagonally -- it sits
               'wedged in a corner' between two other areas (코너 사이 끼인 픽셀).
  island       a tiny 4-connected blob (smaller than min_cluster dots).
  L-corner     in a 1-dot line, a dot that turns the line into an "L"
               (doubled corner). Pixel-perfect lines step diagonally instead.

Grids are flat lists indexed p = y*W + x. `None` means 'no label' (skipped).
"""
from collections import Counter, deque

N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
N8 = N4 + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def neighbours(p, W, H, offsets=N4):
    x, y = p % W, p // W
    for dx, dy in offsets:
        nx, ny = x + dx, y + dy
        if 0 <= nx < W and 0 <= ny < H:
            yield ny * W + nx


def fix_stuck(grid, W, H, key=None, protected=frozenset(), passes=3, allow=None, region=None):
    """Recolor dots that have no orthogonal neighbour with the same value.

    key(v)  -> identity used for 'same' (default: the value itself)
    region(p) -> only neighbours in the same region count / can be copied
    allow(p, old, new) -> False to veto a change (e.g. keep a high-contrast eye)
    Returns number of changed dots.
    """
    key = key or (lambda v: v)
    changed = 0
    for _ in range(passes):
        upd = {}
        for p, v in enumerate(grid):
            if v is None or p in protected:
                continue
            k = key(v)
            reg = region(p) if region else None
            nb = [grid[q] for q in neighbours(p, W, H)
                  if grid[q] is not None and (region is None or region(q) == reg)]
            if not nb or any(key(n) == k for n in nb):
                continue
            # majority of orthogonal neighbours wins; ties -> first seen
            cnt = Counter(key(n) for n in nb)
            best_k = cnt.most_common(1)[0][0]
            new = next(n for n in nb if key(n) == best_k)
            if allow is None or allow(p, v, new):
                upd[p] = new
        if not upd:
            break
        for p, v in upd.items():
            grid[p] = v
        changed += len(upd)
    return changed


def components(grid, W, H, key=None, skip=frozenset(), region=None):
    """4-connected components of equal key (and equal region(p) when given).
    Yields (key, [cells])."""
    key = key or (lambda v: v)
    seen = bytearray(len(grid))
    for s, v in enumerate(grid):
        if v is None or seen[s] or s in skip:
            continue
        k = key(v)
        reg = region(s) if region else None
        comp, dq = [], deque([s])
        seen[s] = 1
        while dq:
            p = dq.popleft()
            comp.append(p)
            for q in neighbours(p, W, H):
                if (not seen[q] and grid[q] is not None and q not in skip and key(grid[q]) == k
                        and (region is None or region(q) == reg)):
                    seen[q] = 1
                    dq.append(q)
        yield k, comp


def merge_islands(grid, W, H, min_cluster, key=None, region=None, protected=frozenset(), allow=None):
    """Absorb blobs smaller than min_cluster into the most common bordering value
    (restricted to the same region when region(p) is given)."""
    if min_cluster <= 1:
        return 0
    key = key or (lambda v: v)
    changed = 0
    for k, comp in list(components(grid, W, H, key, skip=protected, region=region)):
        if len(comp) >= min_cluster:
            continue
        cs = set(comp)
        reg = region(comp[0]) if region else None
        border = Counter()
        sample = {}
        for p in comp:
            for q in neighbours(p, W, H):
                if q in cs or grid[q] is None:
                    continue
                if region and region(q) != reg:
                    continue
                bk = key(grid[q])
                if bk != k:
                    border[bk] += 1
                    sample[bk] = grid[q]
        if not border:
            continue
        new = sample[border.most_common(1)[0][0]]
        for p in comp:
            if allow is None or allow(p, grid[p], new):
                grid[p] = new
                changed += 1
    return changed


def l_corners(mask, W, H):
    """Dots of a 1-dot line (set of p) that form an L with two orthogonal line
    neighbours whose shared diagonal is free -- i.e. removable doubled corners."""
    out = []
    for p in mask:
        x, y = p % W, p // W
        nb8 = [q for q in neighbours(p, W, H, N8) if q in mask]
        if len(nb8) != 2:
            continue
        a, b = nb8
        ax, ay, bx, by = a % W, a // W, b % W, b // W
        # both orthogonal to p, one horizontal + one vertical
        if {(ax - x, ay - y), (bx - x, by - y)} in (
                {(1, 0), (0, 1)}, {(1, 0), (0, -1)}, {(-1, 0), (0, 1)}, {(-1, 0), (0, -1)}):
            out.append(p)
    return out


def lint(img, W, H, protected=frozenset(), line_values=frozenset(), line_mask=None):
    """Report remaining problems on a final palette-index image (None = clear).

    protected: dots that are intentionally isolated (dither, stipple, details).
    line_values: palette indices used for outlines/lines -- these may legally
    connect diagonally (that is how pixel-perfect lines are drawn).
    """
    orphans, stuck = [], []
    for p, v in enumerate(img):
        if v is None or p in protected:
            continue
        same4 = any(img[q] == v for q in neighbours(p, W, H, N4))
        if same4:
            continue
        same8 = any(img[q] == v for q in neighbours(p, W, H, N8))
        if not same8:
            orphans.append(p)
        elif v not in line_values and (line_mask is None or p not in line_mask):
            stuck.append(p)
    lc = []
    if line_mask is not None:       # renderer knows exactly which dots are lines
        lc = l_corners(set(line_mask), W, H)
    else:                           # standalone: treat each line color separately
        for v in line_values:
            mask = {p for p, c in enumerate(img) if c == v}
            lc += l_corners(mask, W, H)
    xy = lambda ps: [[p % W, p // W] for p in ps[:20]]
    return {
        'orphan_dots': len(orphans), 'orphan_examples': xy(orphans),
        'stuck_dots': len(stuck), 'stuck_examples': xy(stuck),
        'l_corners': len(lc), 'l_corner_examples': xy(lc),
    }
