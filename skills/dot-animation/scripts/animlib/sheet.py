"""Packs frames: a one-dot sheet with its numbers for an engine, and enlarged pictures to look at."""
from dotlib import imageio as IO
from costumelib.tiny import width, write

from .gif import write_gif

GROUND, INK, LINE = (236, 233, 242), (92, 84, 112), (206, 178, 200)


def bounds(pics, pad=1):
    xs, ys = [x for p in pics for x, _ in p], [y for p in pics for _, y in p]
    return min(xs) - pad, min(ys) - pad, max(xs) + pad + 1, max(ys) + pad + 1


def atlas(pics, motion, anchor, path):
    """All frames side by side at one pixel per dot; returns the numbers an engine needs."""
    x0, y0, x1, y1 = bounds(pics)
    w, h, n = x1 - x0, y1 - y0, len(pics)
    px = [(0, 0, 0, 0)] * (w * n * h)
    for k, pic in enumerate(pics):
        for (x, y), c in pic.items():
            px[(y - y0) * w * n + k * w + x - x0] = tuple(c[:3]) + (255,)
    IO.write_png(path, w * n, h, px)
    return {'name': motion['name'], 'cell': [w, h], 'anchor': [anchor[0] - x0, anchor[1] - y0], 'loop': bool(motion.get('loop')),
            'speed_dots_per_frame': motion.get('speed', 0), 'frames': [{'x': k * w, 'y': 0, 'w': w, 'h': h, 'ms': f['ms'], 'name': f.get('name', '')} for k, f in enumerate(motion['frames'])]}


def _canvas(pic, box, unit, floor=None, scroll=0):
    x0, y0, x1, y1 = box
    W, H = (x1 - x0) * unit, (y1 - y0) * unit
    px = [GROUND] * (W * H)
    for y in floor or ():                       # marks on the floor that move with the ground
        for x in range(x0, x1):
            if (x - scroll) % 16 < 6:
                for j in range(unit):
                    i = ((y - y0) * unit + j) * W + (x - x0) * unit
                    px[i:i + unit] = [LINE] * unit
    for (x, y), c in pic.items():
        if x0 <= x < x1 and y0 <= y < y1:
            for j in range(unit):
                i = ((y - y0) * unit + j) * W + (x - x0) * unit
                px[i:i + unit] = [tuple(c[:3])] * unit
    return W, H, px


def movie(pics, motion, path, unit=4, floor=None, pad=5):
    """A looping GIF. With floor rows, the ground runs under the figure, so a sliding foot shows at once."""
    x0, y0, x1, y1 = bounds(pics, pad)
    speed = motion.get('speed', 0)
    turns = 1
    while speed and turns * len(pics) * speed % 16:
        turns += 1
    out, ms = [], []
    for k in range(len(pics) * (turns if floor else 1)):
        W, H, px = _canvas(pics[k % len(pics)], (x0, y0, x1, y1), unit, floor, -k * speed)
        out.append(px)
        ms.append(motion['frames'][k % len(pics)]['ms'])
    write_gif(path, W, H, out, ms, motion.get('loop', True))


def contact(rows, motion, path, unit=4, cols=8, floor=None):
    """Every frame enlarged with its number and time; rows: lists of pictures drawn under each other."""
    x0, y0, x1, y1 = bounds([p for r in rows for p in r], 3)
    w, h, top = (x1 - x0) * unit, (y1 - y0) * unit, 26
    n = len(rows[0])
    cols = min(cols, n)
    lines = -(-n // cols)
    W, H = w * cols, (h + top) * lines * len(rows)
    px = [GROUND + (255,)] * (W * H)

    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            px[y * W + x] = c + (255,)

    for r, pics in enumerate(rows):
        for k, pic in enumerate(pics):
            ox, oy = (k % cols) * w, (r * lines + k // cols) * (h + top)
            _, _, cell = _canvas(pic, (x0, y0, x1, y1), unit, floor)
            for y in range(h):
                i = (oy + top + y) * W + ox
                px[i:i + w] = [c + (255,) for c in cell[y * w:(y + 1) * w]]
            t = f"{k + 1} {motion['frames'][k]['ms']}MS"
            write(put, ox + (w - width(t, 2)) // 2, oy + 9, t, INK, 2)
    IO.write_png(path, W, H, px)
