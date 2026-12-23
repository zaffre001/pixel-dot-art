"""Scene -> palette-index image, enforcing the house style.

Pipeline (each step exists to satisfy one rule of the style):
  1. rasterise shapes onto the dot grid             -> fixed dot size
  2. clean the ownership map (stray bits, 1-2 dot holes), round inner corners
  3. outline + inner lines (1 dot, pixel-perfect)   -> no L-corners
  4. light every dot (fixed light direction) and map to ramp tones
     -2 deep shadow, -1 shadow, 0 base, +1 light, +2 highlight
  5. clean the tone map (orphans, stuck dots, islands)
  6. ordered dither only along chosen tone boundaries, only between ramp
     neighbours, never on edges; stray dither dots are reverted
  7. stipple big flat areas with sparse, never-touching dots
     (6 and 7 are off in the default style: tones end as solid shapes)
  8. compose, final stuck-dot pass, lint report
"""
import math
from collections import Counter

from .raster import Shape
from .cleanup import (fix_stuck, merge_islands, components, neighbours, l_corners, lint, N4, N8)
from . import dither as D
from . import surface as S

DEFAULT_STYLE = {
    'name': 'default',
    'palette': 'open',
    'base': 512, 'unit': 8,
    'light': [-0.55, -0.7, 0.55],
    'ambient': 0.3, 'diffuse_max': 0.9,
    'bounce': 0.1, 'bounce_dir': [0.5, 0.8, 0.25],
    'spec_power': 60,
    'thresholds': [0.25, 0.47, 0.70, 0.86],
    'contrast_mid': 0.62,
    'gradient_thresholds': [0.2, 0.4, 0.6, 0.8],
    'outline': 'selout', 'outline_tone': -3, 'inner_lines': True,
    'outline_lit_tone': -1,     # tone of the outline beside a light surface (None: outline_tone everywhere)
    'cast_shadow': {'offset': 2, 'strength': 0.6},
    'dither': {'mode': 'none', 'width': 1.5, 'pairs': [[-1, 0]], 'min_size': 48},
    'stipple': {'mode': 'none', 'min_area': 40, 'flat_gradient': 0.006,
                'max_density': 0.75, 'min_size': 48},
    'cleanup': {'min_cluster': 3},
    'ground_shadow': {'dither': False},
}


def merge_style(user):
    st = json_clone(DEFAULT_STYLE)
    for k, v in (user or {}).items():
        if isinstance(v, dict) and isinstance(st.get(k), dict):
            st[k].update(v)
        else:
            st[k] = v
    return st


def json_clone(o):
    import json
    return json.loads(json.dumps(o))


def _n3(v):
    d = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / d for c in v)


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


class SceneRenderer:
    def __init__(self, scene, style, palette, W, H):
        self.scene, self.st, self.pal, self.W, self.H = scene, style, palette, W, H
        self.N = W * H
        self.stats = Counter()

    # ------------------------------------------------------------ helpers
    def xy(self, p):
        return p % self.W, p // self.W

    def _shape_ramp(self, sh):
        s = sh.spec
        if 'color' in s:
            r, b = self.pal.ramp(self.pal.index(s['color']))
            return r, b, True
        mat = s.get('material')
        if mat is None and sh.role != 'shadow':
            raise ValueError(f"shape #{sh.index} ({sh.type}) needs 'material' or 'color'")
        r, b = self.pal.ramp(mat, s.get('ramp')) if mat is not None else ([self.pal.darkest()], 0)
        return r, b, False

    def ths(self, sh):
        """Tone thresholds of the style; gradients split evenly."""
        return self.st['gradient_thresholds'] if sh.form == 'gradient' else self.st['thresholds']

    def min_level(self, sh):
        """Lowest tone a fill may use. A fill dot in the outline's own color
        merges with the outline (a cast shadow turns into a black blob), so
        tones equal to the outline color are skipped while a lighter one exists."""
        if getattr(sh, '_min_level', None) is not None:
            return sh._min_level
        mode = self.st['outline']
        ol = None if mode == 'none' else (self.pal.darkest() if mode == 'black'
                                          else self.tone_of(sh, self.st['outline_tone']))
        m = -2
        if sh.far:              # a far part keeps its dark tones: it may sink into its outline
            return self.floor(sh)
        while m < 0 and ol is not None and self.tone_of(sh, m) == ol:
            m += 1
        sh._min_level = m
        return m

    def floor(self, sh):
        """Lowest tone for metal bands, far parts and the shade under a piece.
        They may use the outline's color, but not the palette's black: a black
        band would eat the silhouette."""
        dark = self.pal.darkest()
        return next((m for m in (-2, -1) if self.tone_of(sh, m) != dark), 0)

    def _has_folds(self, sh):
        if not sh.spec.get('folds') or sh.role == 'shadow' or sh.type in ('line', 'pixels'):
            return False
        if 'tone' in sh.spec or 'color' in sh.spec or sh.form == 'gradient' or S.surface_of(sh, self.pal) == 'metal':
            raise ValueError(f"shape #{sh.index}: 'folds' are for cloth painted by the light "
                             "(not with 'tone', 'color', a gradient or metal)")
        return not sh.small

    def tone_of(self, sh, level):
        r, b = sh.ramp, sh.base
        return r[max(0, min(len(r) - 1, b + level))]

    # ------------------------------------------------------------ main
    def run(self):
        W, H, N, pal, st = self.W, self.H, self.N, self.pal, self.st
        shapes = [Shape(s, i) for i, s in enumerate(self.scene.get('shapes', []))]
        self.shapes = shapes
        owner = [None] * N
        shadow_cells, details = set(), {}
        self._detail_is_line = {}
        for sh in shapes:
            mask = sh.rasterize(W, H)
            x0, y0, x1, y1 = sh.bbox()
            # under 5 dots across there is no room for a light-to-shadow ramp:
            # shade it flat so it reads as one clean color blob
            sh.small = min(x1 - x0, y1 - y0) < 5
            sh.far = S.far_steps(sh)
            sh.metal = S.is_metal(sh, pal)
            if sh.role == 'shadow':
                sh.ramp, sh.base, sh.fixed = ([pal.index(sh.spec['color'])], 0, True) if 'color' in sh.spec \
                    else ([pal.darkest()], 0, True)
                shadow_cells |= {y * W + x for x, y in mask}
                continue
            sh.ramp, sh.base, sh.fixed = self._shape_ramp(sh) if (sh.type != 'pixels') else ([0], 0, True)
            if sh.type == 'pixels':
                for x, y in mask:
                    details[y * W + x] = pal.index(sh.detail_color(x, y))
                continue
            if sh.type == 'line':
                col = pal.index(sh.spec['color']) if 'color' in sh.spec else \
                    self.tone_of(sh, S.far_level(int(sh.spec.get('tone', st['outline_tone'])), sh.far))
                for x, y in mask:
                    details[y * W + x] = col
                    self._detail_is_line[y * W + x] = True
                continue
            for x, y in mask:
                owner[y * W + x] = sh.index
        self.details = details

        grp = lambda p: None if owner[p] is None else shapes[owner[p]].group
        # tiny deliberate shapes (an eye, a button: <= 4 dots in total) are
        # details, not noise -- clean-up must never eat them
        gsize = Counter(grp(p) for p in range(N) if owner[p] is not None)
        self.tiny_px = frozenset(p for p in range(N) if owner[p] is not None and gsize[grp(p)] <= 4)
        # -- 2. ownership clean-up ------------------------------------
        self.stats['owner_fixes'] += self._clean_owner(owner, grp)
        is_sil = [o is not None and shapes[o].role == 'sprite' and shapes[o].spec.get('outline', True)
                  for o in owner]
        if st['outline'] != 'none':
            self.stats['inner_corners_rounded'] += self._round_inner_corners(owner, is_sil)
            is_sil = [o is not None and shapes[o].role == 'sprite' and shapes[o].spec.get('outline', True)
                      for o in owner]

        # -- 3. lines --------------------------------------------------
        outline, inner = {}, {}
        if st['outline'] != 'none':
            dark = pal.darkest()
            for p in range(N):
                if is_sil[p]:
                    continue
                cand = [owner[q] for q in neighbours(p, W, H) if is_sil[q]]
                if cand:
                    o = max(cand)  # top-most neighbour decides the selout color
                    outline[p] = dark if st['outline'] == 'black' else self.tone_of(shapes[o], st['outline_tone'])
        if st.get('inner_lines', True):
            for p in range(N):
                o = owner[p]
                if o is None or shapes[o].role != 'sprite':
                    continue
                best = None
                for q in neighbours(p, W, H):
                    b = owner[q]
                    if b is None or b <= o or shapes[b].role != 'sprite':
                        continue
                    if shapes[b].group == shapes[o].group or not shapes[b].spec.get('line', True):
                        continue
                    best = b if best is None else max(best, b)
                if best is not None:
                    inner[p] = pal.darkest() if st['outline'] == 'black' else \
                        self.tone_of(shapes[best], st['outline_tone'])
            for _ in range(2):  # pixel-perfect: drop doubled corners
                lc = l_corners(set(inner), W, H)
                for p in lc:
                    del inner[p]
                self.stats['inner_l_corners_removed'] += len(lc)
        self.outline, self.inner = outline, inner
        line_px = set(outline) | set(inner)
        lit_tone = st.get('outline_lit_tone') if st['outline'] == 'selout' else None

        # -- 4. light & tones -----------------------------------------
        L = _n3(st['light'])
        Lb = _n3(st['bounce_dir'])
        Hh = _n3((L[0], L[1], L[2] + 1.0))
        th = st['thresholds']
        cs = st.get('cast_shadow') or {}
        lsx = -1 if L[0] < -0.2 else (1 if L[0] > 0.2 else 0)
        lsy = -1 if L[1] < -0.2 else (1 if L[1] > 0.2 else 0)
        inten = [None] * N
        level = [None] * N
        pieces = S.Pieces(owner, shapes, W, H, L)
        folds = {sh.index: S.Folds(sh, L) for sh in shapes if self._has_folds(sh)}
        ruled = set()       # dots whose tone comes from a rule, not from the light: no dither or stipple there
        for p in range(N):
            o = owner[p]
            if o is None or p in line_px:
                continue
            sh = shapes[o]
            x, y = self.xy(p)
            if sh.form == 'gradient':
                I = sh.gradient_value(x, y)
            else:
                turned = pieces.normal(sh, x, y)
                n = turned or ((0.0, 0.0, 1.0) if sh.small else sh.normal(x, y))
                I = st['ambient'] + (1 - st['ambient']) * max(0.0, _dot(n, L)) * st['diffuse_max']
                I += st['bounce'] * max(0.0, _dot(n, Lb))
                # per-shape contrast squeezes (<1) or widens (>1) the light and
                # shadow bands around the base tone without moving the light
                c = float(sh.spec.get('contrast', 1.0))
                if c != 1.0:
                    mid = st.get('contrast_mid', 0.62)
                    I = mid + (I - mid) * c
                shiny = float(sh.spec.get('shiny', 0))
                if shiny:
                    h = Hh
                    if sh.form == 'cylinder':
                        # a cylinder's normals never tilt along its axis, so take the
                        # half-vector's component across the axis: gives the
                        # highlight streak that runs along a blade, pipe or limb
                        ax = sh.axis_vec()
                        d = _dot(h, ax)
                        h = _n3((h[0] - d * ax[0], h[1] - d * ax[1], h[2] - d * ax[2]))
                    I += shiny * max(0.0, _dot(n, h)) ** st['spec_power']
            I += float(sh.spec.get('light', 0))
            in_cast = 0
            if cs and sh.role == 'sprite' and cs.get('offset', 0) > 0:
                for k in range(1, int(cs['offset']) + 1):
                    qx, qy = x + lsx * k, y + lsy * k
                    if 0 <= qx < W and 0 <= qy < H:
                        b = owner[qy * W + qx]
                        if b is not None and b > o and shapes[b].role == 'sprite' \
                                and shapes[b].group != sh.group and shapes[b].spec.get('cast', True):
                            I *= cs.get('strength', 0.6)
                            in_cast = 1
                            break
            inten[p] = I
            if 'tone' in sh.spec:
                level[p] = int(sh.spec['tone'])
            elif sh.metal and not sh.small and not sh.fixed:
                level[p] = max(-2, S.metal_level(sh, n, L, turned is not None) - in_cast)
                ruled.add(p)
            elif sh.fixed:
                level[p] = 0
            elif o in folds:
                v = S.tone_place(I, self.ths(sh)) + folds[o].change(x, y)
                level[p] = max(-2, min(2, math.floor(v + 0.5)))
                ruled.add(p)
            else:
                level[p] = max(self.min_level(sh), -2 + sum(1 for t in self.ths(sh) if I >= t))
            if sh.far:
                level[p] = S.far_level(level[p], sh.far)
            if p in pieces.shade:
                level[p] = min(level[p], pieces.shade[p])
                ruled.add(p)
            if (sh.far or p in ruled) and 'tone' not in sh.spec:
                level[p] = max(level[p], self.floor(sh))
        self.inten = inten
        cloth = [{p for p in range(N) if owner[p] == o and p not in line_px} for o in folds]
        for dots in cloth:
            S.step_by_step(level, dots, W)

        # -- 5. tone clean-up -----------------------------------------
        region = lambda p: None if owner[p] is None else (shapes[owner[p]].group, tuple(shapes[owner[p]].ramp))
        fixed_px = frozenset(p for p in range(N) if owner[p] is not None and 'tone' in shapes[owner[p]].spec)
        self.stats['tone_stuck_fixed'] += fix_stuck(level, W, H, protected=fixed_px, region=region)
        self.stats['tone_islands_merged'] += merge_islands(
            level, W, H, st['cleanup']['min_cluster'], region=region, protected=fixed_px)
        self.stats['tone_stuck_fixed'] += fix_stuck(level, W, H, protected=fixed_px, region=region)
        for dots in cloth:      # clean-up may have eaten a thin tone between two others
            S.step_by_step(level, dots, W)
        clean_level = list(level)
        if lit_tone is not None:
            for p in outline:
                q = max((q for q in neighbours(p, W, H) if is_sil[q]), key=lambda q: owner[q])
                if level[q] is not None and level[q] >= 1 and q not in line_px:
                    outline[p] = self.tone_of(shapes[owner[q]], lit_tone)

        fixed_px |= ruled

        # -- 6. dither ------------------------------------------------
        dith = st.get('dither') or {}
        dither_keep = set()
        if dith.get('mode', 'none') != 'none' and min(W, H) >= dith.get('min_size', 0):
            dither_keep = self._dither(owner, level, inten, region, line_px, fixed_px, dith, th)
        # -- 7. stipple -----------------------------------------------
        stip = st.get('stipple') or {}
        stipple_dots = set()
        if stip.get('mode', 'none') != 'none' and min(W, H) >= stip.get('min_size', 0):
            stipple_dots = self._stipple(owner, level, inten, region, line_px, fixed_px, stip, L, th,
                                         dither_keep)

        # -- 8. compose -----------------------------------------------
        bg = self.scene.get('background')
        bg_idx = pal.index(bg) if bg not in (None, 'none', 'transparent') else None
        img = [bg_idx] * N
        for p in range(N):
            o = owner[p]
            if o is not None and level[p] is not None:
                img[p] = self.tone_of(shapes[o], level[p])
        for p, c in inner.items():
            img[p] = c
        for p, c in outline.items():
            img[p] = c
        gsd = (st.get('ground_shadow') or {}).get('dither', False)
        shadow_dots = set()
        for p in shadow_cells:
            if is_sil[p] or p in outline:
                continue
            o = owner[p]
            if o is not None and level[p] is not None:      # on a background shape: darken 1 step
                img[p] = self.tone_of(shapes[o], level[p] - 1)
            elif bg_idx is not None:
                img[p] = pal.tone(bg_idx, -1)
            else:
                x, y = self.xy(p)
                if gsd and (x + y) % 2:
                    continue
                img[p] = pal.darkest()
                if gsd:
                    shadow_dots.add(p)
        for p, c in details.items():
            img[p] = c

        protected = frozenset(set(details) | dither_keep | stipple_dots | line_px | shadow_dots
                              | set(self.tiny_px))
        self.stats['final_stuck_fixed'] += fix_stuck(img, W, H, protected=protected)
        line_vals = frozenset(set(outline.values()) | set(inner.values()))
        line_mask = set(line_px) | {p for p in details if self._detail_is_line.get(p)}
        report = lint(img, W, H, protected=protected, line_values=line_vals, line_mask=line_mask)
        report['dither_dots'] = len(dither_keep)
        report['stipple_dots'] = len(stipple_dots)
        report['fixes'] = dict(self.stats)
        self.img = img
        return img, report

    # ------------------------------------------------------------ steps
    def _clean_owner(self, owner, grp):
        """Remove stray fragments of a shape (< min_cluster, not its main body)
        and fill 1-2 dot holes. Lone tiny shapes (an eye) are kept as-is."""
        W, H, shapes = self.W, self.H, self.shapes
        mc = self.st['cleanup']['min_cluster']
        changed = 0
        comps = {}
        for k, comp in components(owner, W, H, key=lambda o: shapes[o].group):
            comps.setdefault(k, []).append(comp)
        for k, lst in comps.items():
            if len(lst) < 2:
                continue
            biggest = max(len(c) for c in lst)
            for comp in lst:
                if len(comp) >= mc or len(comp) == biggest:
                    continue
                cs = set(comp)
                border = Counter()
                for p in comp:
                    for q in neighbours(p, W, H):
                        if q not in cs:
                            border[owner[q]] += 1
                if border:
                    new = border.most_common(1)[0][0]
                    for p in comp:
                        owner[p] = new
                    changed += len(comp)
        # stuck (diagonal-only) dots of a group, background counted as its own
        # value so diagonal nubs sticking out into empty space get trimmed too
        tmp = [-1 if o is None else o for o in owner]
        gkey = lambda o: '__bg__' if o == -1 else shapes[o].group
        changed += fix_stuck(tmp, W, H, key=gkey, protected=self.tiny_px)
        for p, o in enumerate(tmp):
            owner[p] = None if o == -1 else o
        # enclosed holes
        empty = [0 if o is None else None for o in owner]
        for _, comp in components(empty, W, H):
            if len(comp) >= mc:
                continue
            if any(p % W in (0, W - 1) or p // W in (0, H - 1) for p in comp):
                continue
            cs = set(comp)
            border = Counter(owner[q] for p in comp for q in neighbours(p, W, H) if q not in cs)
            if None in border:
                continue
            new = border.most_common(1)[0][0]
            for p in comp:
                owner[p] = new
            changed += len(comp)
        return changed

    def _round_inner_corners(self, owner, is_sil):
        """A background dot with silhouette on exactly two orthogonal sides that
        meet in a corner (and the diagonal between them filled) would make the
        outline turn an 'L'. Fill it so the outline steps diagonally instead."""
        W, H = self.W, self.H
        add = {}
        for p in range(self.N):
            if is_sil[p]:
                continue
            x, y = self.xy(p)
            orth = [(dx, dy) for dx, dy in N4 if 0 <= x + dx < W and 0 <= y + dy < H
                    and is_sil[(y + dy) * W + x + dx]]
            if len(orth) != 2:
                continue
            (ax, ay), (bx, by) = orth
            if ax + bx == 0 and ay + by == 0:  # opposite sides: a 1-dot gap, keep it
                continue
            dx, dy = x + ax + bx, y + ay + by
            if 0 <= dx < W and 0 <= dy < H and is_sil[dy * W + dx]:
                add[p] = owner[dy * W + dx]
        for p, o in add.items():
            owner[p] = o
        return len(add)

    def _gradient(self, p, inten, region):
        W, H = self.W, self.H
        x, y = self.xy(p)
        r = region(p)

        def val(qx, qy):
            if 0 <= qx < W and 0 <= qy < H:
                q = qy * W + qx
                if inten[q] is not None and region(q) == r:
                    return inten[q]
            return None
        g = []
        for (ax, ay), (bx, by) in (((x + 1, y), (x - 1, y)), ((x, y + 1), (x, y - 1))):
            a, b = val(ax, ay), val(bx, by)
            if a is not None and b is not None:
                g.append((a - b) / 2)
            elif a is not None:
                g.append(a - inten[p])
            elif b is not None:
                g.append(inten[p] - b)
            else:
                g.append(0.0)
        return math.hypot(*g)

    def _interior(self, p, owner, region, line_px, reach=1):
        """True if every dot within `reach` (Chebyshev) is the same region and
        not a line/detail. reach=2 keeps dither off thin parts (a 4-dot-wide
        strap would otherwise turn into a zig-zag)."""
        W, H = self.W, self.H
        x, y = self.xy(p)
        r = region(p)
        for dy in range(-reach, reach + 1):
            for dx in range(-reach, reach + 1):
                qx, qy = x + dx, y + dy
                if not (0 <= qx < W and 0 <= qy < H):
                    return False
                q = qy * W + qx
                if q in line_px or owner[q] is None or region(q) != r or q in self.details:
                    return False
        return True

    def _dither(self, owner, level, inten, region, line_px, fixed_px, dith, th):
        W, H, shapes = self.W, self.H, self.shapes
        mode = dith['mode']
        base_pairs = [tuple(pr) for pr in dith.get('pairs', [[-1, 0]])]
        all_pairs = [(-2, -1), (-1, 0), (0, 1), (1, 2)]
        clean = list(level)
        changed = set()
        for p in range(self.N):
            o = owner[p]
            if o is None or level[p] is None or p in fixed_px or p in line_px:
                continue
            sh = shapes[o]
            if sh.spec.get('dither', True) is False or sh.fixed:
                continue
            if not self._interior(p, owner, region, line_px, 1 if sh.form == 'gradient' else 2):
                continue
            g = self._gradient(p, inten, region)
            if g < 1e-4:
                continue
            width = float(sh.spec.get('dither_width', dith.get('width', 1.5)))
            pairs = all_pairs if sh.form == 'gradient' else base_pairs
            x, y = self.xy(p)
            for lo, hi in pairs:
                if lo < self.min_level(sh) or clean[p] not in (lo, hi):
                    continue
                T = self.ths(sh)[lo + 2]
                band = g * width
                if abs(inten[p] - T) >= band:
                    continue
                f = 0.5 + (inten[p] - T) / (2 * band)
                m = sh.spec.get('dither_mode', mode)
                level[p] = hi if D.pick_upper(m, f, x, y) else lo
                if level[p] != clean[p]:
                    changed.add(p)
                break
        # A dither dot must visibly belong to a pattern: either it continues a
        # checker (same tone on a diagonal) or at least 2 other dither dots sit
        # within 2 dots of it. Otherwise it would read as a dead pixel -> revert.
        for _ in range(2):
            for p in list(changed):
                if shapes[owner[p]].form == 'gradient':
                    continue   # gradient bands span the whole shape: always a readable pattern
                r = region(p)
                x, y = self.xy(p)
                diag = any(level[q] == level[p] and region(q) == r and q in changed
                           for q in neighbours(p, W, H, N8))
                near = sum(1 for dy in range(-2, 3) for dx in range(-2, 3)
                           if (dx or dy) and 0 <= x + dx < W and 0 <= y + dy < H
                           and (y + dy) * W + x + dx in changed)
                if not diag and near < 2:
                    level[p] = clean[p]
                    changed.discard(p)
                    self.stats['dither_strays_reverted'] += 1
        return changed

    def _stipple(self, owner, level, inten, region, line_px, fixed_px, stip, L, th, dither_keep):
        W, H, shapes = self.W, self.H, self.shapes
        pre = list(level)
        lx, ly = L[0], L[1]
        d = math.hypot(lx, ly) or 1.0
        lx, ly = lx / d, ly / d
        # per-region light-axis extent for flat areas
        proj, ext = {}, {}
        for p in range(self.N):
            if pre[p] is None:
                continue
            r = region(p)
            x, y = self.xy(p)
            proj.setdefault(r, []).append((p, x, y))
        centre = {}
        for r, pts in proj.items():
            cx = sum(x for _, x, _ in pts) / len(pts)
            cy = sum(y for _, _, y in pts) / len(pts)
            centre[r] = (cx, cy)
            ext[r] = max(abs((x - cx) * lx + (y - cy) * ly) for _, x, y in pts) or 1.0
        comp_size = {}
        for _, comp in components(pre, W, H, key=lambda v: v, region=region):
            for p in comp:
                comp_size[p] = len(comp)
        dots = set()
        maxd = stip.get('max_density', 0.75)
        for p in range(self.N):
            o = owner[p]
            if o is None or pre[p] is None or p in fixed_px or p in line_px or p in dither_keep:
                continue
            sh = shapes[o]
            tex = sh.spec.get('texture', 'auto' if stip['mode'] == 'auto' else stip['mode'])
            if tex == 'none' or (tex == 'auto' and sh.form == 'gradient'):
                continue   # gradients are dithered, not stippled
            x, y = self.xy(p)
            rank = D.stipple_rank(x, y)
            if rank is None:
                continue
            if comp_size.get(p, 0) < stip.get('min_area', 40):
                continue
            r = region(p)
            ok = True
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    qx, qy = x + dx, y + dy
                    if not (0 <= qx < W and 0 <= qy < H):
                        ok = False
                        break
                    q = qy * W + qx
                    if pre[q] != pre[p] or region(q) != r or q in line_px or q in self.details \
                            or q in dither_keep:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue
            g = self._gradient(p, inten, region) if inten[p] is not None else 0.0
            flat = g < stip.get('flat_gradient', 0.006)
            if tex == 'auto' and not flat:
                continue
            if flat or sh.fixed:
                cx, cy = centre[r]
                t = ((x - cx) * lx + (y - cy) * ly) / ext[r]   # +1 = side facing the light
            else:
                lv = pre[p]
                tt = self.ths(sh)
                lo = tt[lv + 1] if lv > -2 else 0.0
                hi = tt[lv + 2] if lv < 2 else 1.2
                u = (inten[p] - lo) / max(hi - lo, 1e-3)
                t = 2 * u - 1
            dark = max(0.0, min(1.0, (-t + 0.05) / 0.85)) * maxd
            light = max(0.0, min(1.0, (t - 0.35) / 0.65)) * maxd * 0.7
            new = None
            if rank < dark and pre[p] - 1 >= self.min_level(sh):
                new = pre[p] - 1
            elif rank < light and pre[p] + 1 <= 2:
                new = pre[p] + 1
            if new is not None and self.tone_of(sh, new) != self.tone_of(sh, pre[p]):
                level[p] = new
                dots.add(p)
        # one or two lonely stipple dots in an area look like dead pixels, not
        # texture: keep stipple only where a component got >= 3 dots
        per = Counter()
        cid = {}
        for k, (_, comp) in enumerate(components(pre, W, H, key=lambda v: v, region=region)):
            for p in comp:
                cid[p] = k
        for p in dots:
            per[cid[p]] += 1
        for p in list(dots):
            if per[cid[p]] < 3:
                level[p] = pre[p]
                dots.discard(p)
                self.stats['stipple_lonely_removed'] += 1
        return dots
