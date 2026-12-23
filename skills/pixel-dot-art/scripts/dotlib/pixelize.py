"""Image -> dot grid + five-tone ramps (for pictures from an image model, a
photo, or a hand sketch).

`find_materials` picks the middle tones from the image; with a fixed palette
(asked for by name) the same steps use its colors.

  1. each grid cell samples its source pixels (never a single nearest pixel)
     - busy cells (an edge runs through them) take the majority palette color
     - calm cells take the color nearest the cell's mean and remember how far
       the mean sits toward the next ramp color (the mix ratio)
  2. a uniform border color can be dropped to transparency (--bg auto)
  3. stray / stuck dots and tiny islands are merged away; high-contrast lone
     dots (eyes, glints) are kept as deliberate details
  4. mix ratios are rendered as ordered dither between ramp neighbours only
  5. big flat areas get sparse stipple, outline is optional
     (4 and the stipple are off in the default style)
"""
import math
from collections import Counter

from .color import rgb_to_oklab, lab_dist, hex_to_rgb, rgb_to_hex
from .materials import five_tones
from .cleanup import fix_stuck, merge_islands, components, neighbours, l_corners, lint, N4, N8
from . import dither as D

BUSY_VAR = 0.004      # OKLab variance above which a cell is treated as an edge cell


MAX_MATERIALS = 10
GOOD_ENOUGH = 0.035   # mean OKLab distance at which more materials would only split hairs
OTHER_COLOR = 0.06  # this far (OKLab) from every ramp, a color reads as another one
SMALL_THING = 0.004  # share of the picture from which such a color gets its own material


def find_materials(SW, SH, src):
    """{name: middle tone} for the materials in an image. Colors that sit on one
    five-tone ramp count as one material, so the light and the shadow of a red
    ball ask for a single middle tone. The middle tones are picked one by one,
    each time the one whose ramp brings the image closest."""
    bins = {}
    step = max(1, int(math.sqrt(SW * SH / 40000)))
    for y in range(0, SH, step):
        for x in range(0, SW, step):
            c = src[y * SW + x]
            if c[3] >= 128:
                k = (c[0] >> 4, c[1] >> 4, c[2] >> 4)
                b = bins.setdefault(k, [0, 0, 0, 0])
                for i in range(3):
                    b[i] += c[i]
                b[3] += 1
    colors = [(tuple(int(round(v / b[3])) for v in b[:3]), b[3]) for b in bins.values()]
    colors.sort(key=lambda c: (-c[1], c[0]))
    colors = colors[:400]
    if not colors:
        return {}
    labs = [rgb_to_oklab(c) for c, _ in colors]
    # small areas count for more than their size: an eye is few pixels, not little
    weight = [n ** 0.7 for _, n in colors]
    total = sum(weight)
    fits = []
    for c, _ in colors[:120]:
        ramp = [rgb_to_oklab(hex_to_rgb(h)) for h in five_tones(rgb_to_hex(c))]
        fits.append((rgb_to_hex(c), [min(lab_dist(l, r) for r in ramp) for l in labs]))
    left, chosen = [0.5] * len(labs), {}
    while len(chosen) < MAX_MATERIALS and sum(e * w for e, w in zip(left, weight)) / total > GOOD_ENOUGH:
        name, fit = min(fits, key=lambda f: sum(min(a, b) * w for a, b, w in zip(left, f[1], weight)))
        new = [min(a, b) for a, b in zip(left, fit)]
        if sum((a - b) * w for a, b, w in zip(left, new, weight)) < 0.002 * total:
            break
        chosen[f'm{len(chosen) + 1}'], left = name, new
    # a small thing in a color of its own (a sun, a gold buckle) hardly moves the
    # average, but it must not take the color of something else
    seen = sum(n for _, n in colors)
    while len(chosen) < MAX_MATERIALS:
        off = [i for i, (_, n) in enumerate(colors) if left[i] > OTHER_COLOR and n >= SMALL_THING * seen]
        if not off:
            break
        name, fit = min(fits, key=lambda f: sum(min(left[i], f[1][i]) * weight[i] for i in off))
        new = [min(a, b) for a, b in zip(left, fit)]
        if new == left:
            break
        chosen[f'm{len(chosen) + 1}'], left = name, new
    return chosen


def pixelize(SW, SH, src, W, H, pal, style, dither='none', bg='auto', outline=False,
             stipple=True, keep_contrast=0.18):
    N = W * H
    cache = {}
    stats = Counter()

    def lab(c):
        k = c[:3]
        v = cache.get(k)
        if v is None:
            v = cache[k] = rgb_to_oklab(k)
        return v

    near_cache = {}

    def nearest(c):
        k = c[:3]
        v = near_cache.get(k)
        if v is None:
            v = near_cache[k] = pal.nearest(lab(c))
        return v

    # ---- 1. sample cells ------------------------------------------------
    alpha = [0.0] * N
    mean = [None] * N
    busy = [False] * N
    mode = [None] * N
    for cy in range(H):
        y0, y1 = int(cy * SH / H), max(int(cy * SH / H) + 1, int((cy + 1) * SH / H))
        for cx in range(W):
            x0, x1 = int(cx * SW / W), max(int(cx * SW / W) + 1, int((cx + 1) * SW / W))
            sx = max(1, (x1 - x0) // 8)
            sy = max(1, (y1 - y0) // 8)
            samples = [src[y * SW + x] for y in range(y0, min(y1, SH), sy) for x in range(x0, min(x1, SW), sx)]
            p = cy * W + cx
            op = [s for s in samples if s[3] >= 128]
            alpha[p] = len(op) / max(1, len(samples))
            if not op:
                continue
            labs = [lab(s) for s in op]
            m = tuple(sum(l[i] for l in labs) / len(labs) for i in range(3))
            var = sum(lab_dist(l, m) ** 2 for l in labs) / len(labs)
            mean[p] = m
            busy[p] = var > BUSY_VAR
            mode[p] = Counter(nearest(s) for s in op).most_common(1)[0][0]

    img = [None] * N
    for p in range(N):
        if alpha[p] < 0.5 or mean[p] is None:
            continue
        img[p] = mode[p] if busy[p] else pal.nearest(mean[p])

    # ---- 2. background ---------------------------------------------------
    if bg == 'auto':
        corners = [0, W - 1, (H - 1) * W, N - 1]
        cm = [mean[c] for c in corners if mean[c] is not None and alpha[c] >= 0.5]
        if len(cm) == 4 and max(lab_dist(a, b) for a in cm for b in cm) < 0.06:
            bgc = tuple(sum(c[i] for c in cm) / 4 for i in range(3))
            bg_idx = pal.nearest(bgc)
            stack = [p for p in range(N) if (p % W in (0, W - 1) or p // W in (0, H - 1))]
            seen = set()
            while stack:
                p = stack.pop()
                if p in seen or img[p] is None or mean[p] is None:
                    continue
                # calm cells: mean close to the backdrop; edge cells: mostly backdrop
                if lab_dist(mean[p], bgc) > 0.08 and not (busy[p] and mode[p] == bg_idx):
                    continue
                seen.add(p)
                img[p] = None
                stack.extend(neighbours(p, W, H))
            stats['background_dots_removed'] = len(seen)

    # ---- 3. clean-up -----------------------------------------------------
    # dark colors that connect diagonally are line art (outlines step diagonally
    # on purpose) -- never 'fix' those
    Ls = sorted(l[0] for l in pal.lab)
    line_L = Ls[len(Ls) // 4]

    def is_line_dot(p, v):
        if v is None or v == -1 or pal.lab[v][0] > line_L:
            return False
        x, y = p % W, p // W
        return any(0 <= x + dx < W and 0 <= y + dy < H and img[(y + dy) * W + x + dx] == v
                   for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)))

    def allow(p, old, new):
        # keep deliberate high-contrast single dots (eyes, glints) and line art; remove noise
        if is_line_dot(p, old):
            return False
        return lab_dist(pal.lab[old], pal.lab[new]) < keep_contrast

    tmp = [-1 if v is None else v for v in img]
    stats['stuck_fixed'] += fix_stuck(tmp, W, H, allow=lambda p, o, n: o == -1 or (n == -1 and not is_line_dot(p, o)) or (n != -1 and allow(p, o, n)))
    mc = (style.get('cleanup') or {}).get('min_cluster', 3)
    stats['islands_merged'] += merge_islands(tmp, W, H, mc, allow=lambda p, o, n: o != -1 and n != -1 and allow(p, o, n))
    stats['stuck_fixed'] += fix_stuck(tmp, W, H, allow=lambda p, o, n: o == -1 or (n == -1 and not is_line_dot(p, o)) or (n != -1 and allow(p, o, n)))
    img = [None if v == -1 else v for v in tmp]
    kept_details = set()
    for p, v in enumerate(img):
        if v is not None and not any(img[q] == v for q in neighbours(p, W, H, N8)):
            kept_details.add(p)

    # ---- 4. dither -------------------------------------------------------
    # ramp neighbours in both directions (j is a neighbour of i if either
    # one is the other's chosen shadow/highlight)
    ramp_nb = {i: set() for i in range(len(pal))}
    for i in range(len(pal)):
        for j in (pal.darker[i], pal.lighter[i]):
            if j is not None:
                ramp_nb[i].add(j)
                ramp_nb[j].add(i)
    dith_keep = set()
    if dither in D.ORDERED_MODES:
        clean = list(img)
        for p in range(N):
            c1 = clean[p]
            if c1 is None or busy[p] or mean[p] is None or p in kept_details:
                continue
            nb = list(neighbours(p, W, H))
            if len(nb) < 4 or any(clean[q] is None for q in nb):
                continue
            # flat source area (no gradient around it): don't dither, the stipple
            # pass handles large solid areas; a uniform Bayer field looks mechanical
            if all(mean[q] is not None and lab_dist(mean[q], mean[p]) < 0.012 for q in nb):
                continue
            best = None
            for c2 in ramp_nb[c1]:
                if c2 is None:
                    continue
                a, b, m = pal.lab[c1], pal.lab[c2], mean[p]
                v = [b[i] - a[i] for i in range(3)]
                vv = sum(x * x for x in v) or 1e-9
                t = max(0.0, min(1.0, sum((m[i] - a[i]) * v[i] for i in range(3)) / vv))
                err = lab_dist(m, tuple(a[i] + t * v[i] for i in range(3)))
                if best is None or err < best[0]:
                    best = (err, c2, t)
            if best is None:
                continue
            err, c2, t = best
            if t < 0.12 or err >= lab_dist(mean[p], pal.lab[c1]):
                continue
            if any(clean[q] not in (c1, c2) for q in nb):
                continue   # never dither across an edge
            x, y = p % W, p // W
            if D.pick_upper(dither, t, x, y):
                img[p] = c2
                dith_keep.add(p)
        for p in list(dith_keep):   # same 'must belong to a pattern' rule as the renderer
            x, y = p % W, p // W
            diag = any(img[q] == img[p] and q in dith_keep for q in neighbours(p, W, H, N8))
            near = sum(1 for dy in range(-2, 3) for dx in range(-2, 3)
                       if (dx or dy) and 0 <= x + dx < W and 0 <= y + dy < H and (y + dy) * W + x + dx in dith_keep)
            if not diag and near < 2:
                img[p] = clean[p]
                dith_keep.discard(p)
                stats['dither_strays_reverted'] += 1
    elif dither in D.ERROR_MODES:
        err = [[0.0, 0.0, 0.0] for _ in range(N)]
        for y in range(H):
            for x in range(W):
                p = y * W + x
                if img[p] is None or mean[p] is None:
                    continue
                m = tuple(mean[p][i] + err[p][i] for i in range(3))
                c = pal.nearest(m)
                img[p] = c
                e = [m[i] - pal.lab[c][i] for i in range(3)]
                for (dx, dy), w in D.KERNELS[dither]:
                    qx, qy = x + dx, y + dy
                    if 0 <= qx < W and 0 <= qy < H and img[qy * W + qx] is not None:
                        q = qy * W + qx
                        for i in range(3):
                            err[q][i] += e[i] * w
        dith_keep = {p for p in range(N) if img[p] is not None}   # error diffusion: noise by design

    # ---- 5. stipple flat areas --------------------------------------------
    stip = style.get('stipple') or {}
    stipple_dots = set()
    if stipple and stip.get('mode', 'auto') != 'none' and min(W, H) >= stip.get('min_size', 32) \
            and dither not in D.ERROR_MODES:
        L = style.get('light', [-0.55, -0.7, 0.55])
        d = math.hypot(L[0], L[1]) or 1
        lx, ly = L[0] / d, L[1] / d
        pre = list(img)
        maxd = stip.get('max_density', 0.75)

        def line_cols(c):
            return {pal.darkest(), pal.tone(c, style.get('outline_tone', -3))}
        for _, comp in components(pre, W, H):
            if len(comp) < stip.get('min_area', 40):
                continue
            cs = set(comp)
            cx = sum(p % W for p in comp) / len(comp)
            cy = sum(p // W for p in comp) / len(comp)
            ext = max(abs((p % W - cx) * lx + (p // W - cy) * ly) for p in comp) or 1
            mine = []
            for p in comp:
                x, y = p % W, p // W
                rank = D.stipple_rank(x, y)
                if rank is None or p in dith_keep:
                    continue
                if not all(0 <= x + dx < W and 0 <= y + dy < H and ((y + dy) * W + x + dx) in cs
                           and ((y + dy) * W + x + dx) not in dith_keep
                           for dy in range(-2, 3) for dx in range(-2, 3)):
                    continue
                t = ((x - cx) * lx + (y - cy) * ly) / ext
                dark = max(0.0, min(1.0, (-t + 0.05) / 0.85)) * maxd
                light = max(0.0, min(1.0, (t - 0.35) / 0.65)) * maxd * 0.7
                c = pre[p]
                # a stipple dot in the outline color reads as a dead pixel or a stray
                # bit of outline (same rule as the renderer's min_level), so skip it
                dk = pal.darker[c]
                if rank < dark and dk is not None and dk not in line_cols(c):
                    mine.append((p, pal.darker[c]))
                elif rank < light and pal.lighter[c] is not None:
                    mine.append((p, pal.lighter[c]))
            if len(mine) >= 3:
                for p, c in mine:
                    img[p] = c
                    stipple_dots.add(p)

    # ---- 6. outline --------------------------------------------------------
    line_px = set()
    if outline:
        add = {}
        for p in range(N):
            if img[p] is not None:
                continue
            x, y = p % W, p // W
            orth = [(dx, dy) for dx, dy in N4 if 0 <= x + dx < W and 0 <= y + dy < H
                    and img[(y + dy) * W + x + dx] is not None]
            if len(orth) == 2 and not (orth[0][0] + orth[1][0] == 0 and orth[0][1] + orth[1][1] == 0):
                qx, qy = x + orth[0][0] + orth[1][0], y + orth[0][1] + orth[1][1]
                if 0 <= qx < W and 0 <= qy < H and img[qy * W + qx] is not None:
                    add[p] = img[qy * W + qx]
        for p, c in add.items():
            img[p] = c
        mode_ol = style.get('outline', 'selout')
        ol = {}
        for p in range(N):
            if img[p] is not None:
                continue
            nb = [img[q] for q in neighbours(p, W, H) if img[q] is not None]
            if nb:
                c = Counter(nb).most_common(1)[0][0]
                ol[p] = pal.darkest() if mode_ol == 'black' else pal.tone(c, style.get('outline_tone', -3))
                if mode_ol != 'black' and style.get('outline_lit_tone') is not None and hasattr(pal, 'slots'):
                    r, k = pal.ramp(c)
                    ol[p] = r[1] if len(r) == 5 and k >= 3 else r[0]    # one step lighter beside a light surface
        for p, c in ol.items():
            img[p] = c
        line_px = set(ol)
        stats['inner_corners_rounded'] = len(add)

    line_like = {p for p in range(N) if is_line_dot(p, img[p])}
    protected = frozenset(dith_keep | stipple_dots | kept_details | line_px | line_like)
    if dither not in D.ERROR_MODES:
        stats['final_stuck_fixed'] += fix_stuck(img, W, H, protected=protected)
    rep = lint(img, W, H, protected=frozenset(dith_keep | stipple_dots | kept_details),
               line_values=frozenset(), line_mask=line_px | line_like)
    rep['kept_isolated_details'] = len(kept_details)
    rep['kept_detail_examples'] = [[p % W, p // W] for p in list(kept_details)[:20]]
    rep['dither_mode'] = dither
    rep['dither_dots'] = 'error-diffusion' if dither in D.ERROR_MODES else len(dith_keep)
    rep['stipple_dots'] = len(stipple_dots)
    rep['fixes'] = dict(stats)
    return img, rep
