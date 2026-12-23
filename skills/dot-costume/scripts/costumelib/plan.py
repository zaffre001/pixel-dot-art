"""The planning sheet: the costume worn, every part on a grey body, the color
variants -- as one picture, and as a page with the planner's words."""
import base64
import html
import os

from . import tiny
from .outfit import H, PAD_L, PAD_T, PARTS, W
from dotlib import imageio as IO

BACK, PANEL, INK, SOFT = (238, 236, 231, 255), (214, 213, 209, 255), (43, 40, 48, 255), (120, 116, 124, 255)


class Canvas:
    def __init__(self, w, h, color=BACK):
        self.w, self.h, self.px = w, h, [color] * (w * h)

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y * self.w + x] = c

    def box(self, x, y, w, h, c):
        for j in range(max(0, y), min(self.h, y + h)):
            for i in range(max(0, x), min(self.w, x + w)):
                self.px[j * self.w + i] = c

    def paste(self, x, y, rgba, crop, unit=1):
        x0, y0, x1, y1 = crop
        for j in range(y0, y1):
            for i in range(x0, x1):
                c = rgba[j * W + i]
                if c[3]:
                    self.box(x + (i - x0) * unit, y + (j - y0) * unit, unit, unit, c)


def bounds(pictures, margin=4):
    xs, ys = [], []
    for px in pictures:
        for p, c in enumerate(px):
            if c[3]:
                xs.append(p % W)
                ys.append(p // W)
    return max(0, min(xs) - margin), max(0, min(ys) - margin), min(W, max(xs) + margin + 1), min(H, max(ys) + margin + 1)


def pictures(outfit):
    """{'worn': rgba, 'parts': {part: rgba}, 'looks': {coloring: rgba}} and the checked dots."""
    dots = outfit.worn()
    changed = outfit.tidy(dots)
    parts = {}
    for p in outfit.layers:
        d = outfit.worn([p])
        outfit.tidy(d)
        parts[p] = outfit.rgba(d, gray_body=True)
    looks = {c: outfit.rgba(dots, outfit.pal.recolored(c)) for c in getattr(outfit.pal, 'colorings', {})}
    return {'worn': outfit.rgba(dots), 'parts': parts, 'looks': looks}, dots, changed


def sheet(pics, pal):
    """One picture: worn at 3x and 1x, the parts at 1x and the variants at 1x, the ramps."""
    big = bounds([pics['worn']])
    every = bounds(list(pics['parts'].values()))
    bw, bh = big[2] - big[0], big[3] - big[1]
    pw, ph = every[2] - every[0], every[3] - every[1]
    names = [p for p in PARTS if p in pics['parts']]
    cols = max(3, (len(names) + 1) // 2)
    rows = -(-len(names) // cols)
    left = bw * 3 + 24
    looks = pics['looks']
    ramps = getattr(pal, 'slots', {})
    w = max(left + bw + 24 + cols * (pw + 8) + 12, left + bw + 24 + len(looks) * (bw + 8) + 12)
    h = max(bh * 3 + 24, 12 + rows * (ph + 18) + (bh + 22 if looks else 0) + 40)
    cv = Canvas(w, h)
    cv.box(12, 12, bw * 3, bh * 3, PANEL)
    cv.paste(12, 12, pics['worn'], big, 3)
    cv.box(left, 12, bw, bh, PANEL)
    cv.paste(left, 12, pics['worn'], big)
    x0 = left + bw + 24
    for i, p in enumerate(names):
        x, y = x0 + i % cols * (pw + 8), 12 + i // cols * (ph + 18)
        tiny.write(cv.put, x, y, p, INK, 2)
        cv.box(x, y + 13, pw, ph, PANEL)
        cv.paste(x, y + 13, pics['parts'][p], every)
    y = 12 + rows * (ph + 18) + 6
    for i, (c, px) in enumerate(looks.items()):
        x = x0 + i * (bw + 8)
        tiny.write(cv.put, x, y, c, INK, 2)
        cv.box(x, y + 13, bw, bh, PANEL)
        cv.paste(x, y + 13, px, big)
    y = h - 24
    for i, (m, hexes) in enumerate(pal.ramps.items() if ramps else ()):
        for k, hx in enumerate(hexes):
            cv.box(left + i * 48 + k * 8, y, 8, 12, tuple(int(hx[j:j + 2], 16) for j in (1, 3, 5)) + (255,))
    return cv


def grid(body, unit=6):
    """A body with a coordinate grid and its joints, to read places from."""
    xs, ys = [x for x, _ in body.dots], [y for _, y in body.dots]
    x0, y0, x1, y1 = min(xs) - 22, min(ys) - 14, max(xs) + 22, max(ys) + 10
    cv = Canvas((x1 - x0) * unit, (y1 - y0) * unit, (205, 210, 215, 255))
    for (x, y), c in body.dots.items():
        g = int(105 + 120 * body.light[c])
        cv.box((x - x0) * unit, (y - y0) * unit, unit, unit, (g, g, g, 255))
    for x in range(-(-x0 // 10) * 10, x1, 10):
        cv.box((x - x0) * unit, 0, 1, cv.h, (225, 90, 90, 255))
        tiny.write(cv.put, (x - x0) * unit + 3, 3, x, (170, 20, 20, 255), 2)
    for y in range(-(-y0 // 10) * 10, y1, 10):
        cv.box(0, (y - y0) * unit, cv.w, 1, (100, 130, 235, 255))
        tiny.write(cv.put, 3, (y - y0) * unit + 3, y, (30, 40, 170, 255), 2)
    for j in body.joints.values():
        cv.box(int((j[0] - x0 + 0.5) * unit) - 2, int((j[1] - y0 + 0.5) * unit) - 2, 5, 5, (20, 150, 70, 255))
    return cv


# ---------------------------------------------------------------- page
CSS = """
body{margin:0;background:#eeece7;color:#2b2830;font:16px/1.65 -apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif}
main{max-width:1080px;margin:0 auto;padding:40px 24px 80px}
h1{font-size:2rem;margin:0 0 4px}h2{font-size:1.15rem;margin:44px 0 12px;border-bottom:2px solid #2b2830;padding-bottom:6px}
p{margin:0 0 12px;max-width:46em}.sub{color:#6d6873}img{image-rendering:pixelated;display:block}
.top{display:grid;grid-template-columns:auto 1fr;gap:32px;align-items:start;margin-top:24px}
.stage{background:#d6d5d1;padding:8px}.parts,.looks{display:grid;gap:16px;grid-template-columns:repeat(auto-fill,minmax(210px,1fr))}
figure{margin:0}figcaption{padding-top:8px;font-size:.93rem}figcaption b{display:block}
figure .stage{display:flex;justify-content:center}
.ramp{display:flex;align-items:center;gap:12px;margin:6px 0}.ramp span{display:flex}.ramp i{width:26px;height:22px}
.ramp code{min-width:7em}table{border-collapse:collapse}td,th{padding:4px 18px 4px 0;text-align:left;vertical-align:top}
@media(max-width:760px){.top{grid-template-columns:1fr}}
"""
WORDS = {
    'ko': {'parts': '부위', 'looks': '색 변형', 'colors': '재질과 다섯 톤', 'check': '검수', 'base': '기본',
           'body': '바디', 'share': '비중', 'none': '지적 사항 없음',
           'names': dict(cap='모자', face='얼굴', hair='머리', neck='목가슴', coat='상의', belt='허리', pants='하의', shoes='신발', weapon='무기')},
    'en': {'parts': 'Parts', 'looks': 'Color variants', 'colors': 'Materials and their five tones', 'check': 'Checks', 'base': 'base',
           'body': 'Body', 'share': 'share', 'none': 'Nothing to report',
           'names': {p: p.capitalize() for p in PARTS}},
}


def _img(path_or_px, crop, unit, alt):
    x0, y0, x1, y1 = crop
    w, h = x1 - x0, y1 - y0
    px = [path_or_px[y * W + x] for y in range(y0, y1) for x in range(x0, x1)]
    data = IO.png_bytes(w, h, px) if hasattr(IO, 'png_bytes') else _bytes(w, h, px)
    return (f'<img src="data:image/png;base64,{base64.b64encode(data).decode()}" width="{w * unit}" height="{h * unit}" '
            f'alt="{html.escape(alt)}">')


def _bytes(w, h, px):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.png')
        IO.write_png(p, w, h, px)
        with open(p, 'rb') as f:
            return f.read()


def page(costume, body, pics, report, pal, lang='ko'):
    t, e = WORDS[lang], lambda s: html.escape(str(s))
    big, every = bounds([pics['worn']]), bounds(list(pics['parts'].values()))
    title = costume.get('title') or costume.get('name', '')
    out = [f'<!DOCTYPE html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
           f'<title>{e(title)}</title><style>{CSS}</style><main><h1>{e(title)}</h1><p class="sub">{t["body"]}: {e(body.title)}</p>',
           f'<div class="top"><div class="stage">{_img(pics["worn"], big, 4, title)}</div><div>']
    out += [f'<p>{e(x)}</p>' for x in str(costume.get('concept', '')).split('\n') if x.strip()]
    out.append(f'<div class="stage" style="display:inline-block">{_img(pics["worn"], big, 1, "1x")}</div></div></div>')
    out.append(f'<h2>{t["parts"]}</h2><div class="parts">')
    for p in PARTS:
        if p not in pics['parts']:
            continue
        spec = costume['parts'][p]
        note = spec.get('note', '') if isinstance(spec, dict) else ''
        out.append(f'<figure><div class="stage">{_img(pics["parts"][p], every, 2, p)}</div><figcaption><b>{t["names"][p]}</b>{e(note)}</figcaption></figure>')
    out.append('</div>')
    if pics['looks']:
        out.append(f'<h2>{t["looks"]}</h2><div class="looks">')
        for name, px in [(t['base'], pics['worn'])] + list(pics['looks'].items()):
            out.append(f'<figure><div class="stage">{_img(px, big, 2, name)}</div><figcaption><b>{e(name)}</b></figcaption></figure>')
        out.append('</div>')
    if hasattr(pal, 'slots'):
        out.append(f'<h2>{t["colors"]}</h2>')
        for m, hexes in pal.ramps.items():
            share = report['material_share'].get(m)
            out.append(f'<div class="ramp"><code>{e(m)}</code><span>' + ''.join(f'<i style="background:{h}" title="{h}"></i>' for h in hexes)
                       + f'</span><small>{hexes[2]}{f" · {round(share * 100)} %" if share else ""}</small></div>')
    out.append(f'<h2>{t["check"]}</h2>')
    notes = report['notes'] or [t['none']]
    out.append('<ul>' + ''.join(f'<li>{e(n)}</li>' for n in notes) + '</ul></main></html>')
    return ''.join(out)
