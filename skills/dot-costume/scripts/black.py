#!/usr/bin/env python3
"""Look at a costume as an outline: python3 black.py out/NAME.png BODY

Writes NAME_black.png with three pictures side by side and prints the numbers behind them:
  1. the drawn body (grey), what the costume adds outside it (orange) and body dots that nothing covers (red)
  2. the whole figure in black
  3. the colors on a strong green ground, where a hole beside the face or at a wrist shows
"""
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent.parent / 'pixel-dot-art' / 'scripts')]
from costumelib import body as bodies          # noqa: E402
from dotlib import imageio                     # noqa: E402

SIDE = [(1, 0), (-1, 0), (0, 1), (0, -1)]
NEAR = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


def pieces(dots, steps):
    left, out = set(dots), []
    while left:
        g = [left.pop()]
        for x, y in g:
            for i, j in steps:
                if (x + i, y + j) in left:
                    left.remove((x + i, y + j))
                    g.append((x + i, y + j))
        out.append(g)
    return sorted(out, key=len, reverse=True)


def place(pic, b):
    """How far the body is moved in the picture: hands and face keep their colors, and most of them agree on one step."""
    by = {}
    for p, c in pic.items():
        by.setdefault(c, []).append(p)
    votes = Counter((x - i, y - j) for r in ('hand_l', 'hand_r', 'head') for i, j in b.of(r) for x, y in by.get(tuple(b.dots[i, j][:3]), ()))
    if not votes:
        raise SystemExit('error: no dot of the face or the hands is in this picture. Is it the right body?')
    return votes.most_common(1)[0][0]


def width(gap):
    """Side of the largest square that fits into a gap."""
    s = set(gap)
    return max(k for k in range(1, 12) if any(all((x + i, y + j) in s for i in range(k) for j in range(k)) for x, y in gap))


def measure(pic, b):
    ox, oy = place(pic, b)
    body, all_ = {(x + ox, y + oy) for x, y in b.dots}, set(pic)
    out = all_ - body
    rim = {p for p in out if any((p[0] + i, p[1] + j) in body for i, j in NEAR)}
    w, h = max(x for x, _ in all_) + 2, max(y for _, y in all_) + 2
    empty = pieces([(x, y) for x in range(-1, w) for y in range(-1, h) if (x, y) not in all_], SIDE)
    return {'body': body, 'outside': out, 'masses': [g for g in pieces(out - rim, NEAR) if len(g) >= 8],
            'gaps': [g for g in empty if (-1, -1) not in g],
            'bumps': sorted(p for p in all_ if sum((p[0] + i, p[1] + j) in all_ for i, j in SIDE) == 1)}


def draw(pic, m, w, h, path, k=4):
    W, H = (w * 3 + 8) * k, h * k
    img = [(226, 233, 226, 255)] * (W * H)

    def put(x, y, c):
        for j in range(k):
            at = (y * k + j) * W + x * k
            img[at:at + k] = [c + (255,)] * k
    for y in range(h):
        for x in range(w * 2 + 8, w * 3 + 8):
            put(x, y, (110, 190, 140))
    for p in m['body'] | set(pic):
        if 0 <= p[0] < w and 0 <= p[1] < h:
            put(*p, (240, 178, 90) if p in m['outside'] else (120, 128, 150) if p in pic else (230, 40, 40))
            if p in pic:
                put(p[0] + w + 4, p[1], (52, 48, 66))
                put(p[0] + 2 * w + 8, p[1], pic[p])
    imageio.write_png(path, W, H, img)


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    path = Path(sys.argv[1])
    if not path.exists():
        raise SystemExit(f"error: there is no {path}. costume.py names the picture after \"name\" in costume.json")
    b = bodies.load(sys.argv[2])
    w, h, px = imageio.read_image(str(path))
    pic = {(i % w, i // w): tuple(c[:3]) for i, c in enumerate(px) if c[3] > 127}
    m, to = measure(pic, b), path.with_name(path.stem + '_black.png')
    draw(pic, m, w, h, str(to))
    masses = [f"{len(g)} dots at x {min(x for x, _ in g)}-{max(x for x, _ in g)}, y {min(y for _, y in g)}-{max(y for _, y in g)}" for g in m['masses'][:5]]
    print(f"body lost: {len(m['body'] - set(pic))} dots, outside the body: {len(m['outside']) / len(pic):.0%}")
    print('masses outside the body: ' + ('; '.join(masses) or 'none'))
    if len(m['masses']) > 1:
        print(f"second mass / first mass: {len(m['masses'][1]) / len(m['masses'][0]):.2f}")
    print('enclosed gaps: ' + (', '.join(f'{len(g)} dots ({width(g)} wide)' for g in m['gaps']) or 'none'))
    print('dots that hang on one neighbour: ' + (', '.join(map(str, m['bumps'][:16])) or 'none'))
    print(f'wrote {to}')


if __name__ == '__main__':
    main()
