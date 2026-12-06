"""Dependency-free PNG I/O plus the three output views.

Pillow is used for reading when it is installed (any format); otherwise a
small pure-Python PNG decoder handles 8/16-bit, palette, gray and RGBA PNGs.
"""
import struct
import zlib

_SIG = b'\x89PNG\r\n\x1a\n'


def _chunk(t, data):
    return struct.pack('>I', len(data)) + t + data + struct.pack('>I', zlib.crc32(t + data) & 0xffffffff)


def write_png(path, W, H, rgba):
    """rgba: flat list of (r, g, b, a) tuples, row-major."""
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for px in rgba[y * W:(y + 1) * W]:
            raw += bytes(px)
    data = (_SIG + _chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 6, 0, 0, 0)) +
            _chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + _chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(data)


def read_image(path):
    """-> (W, H, [(r, g, b, a), ...])"""
    try:
        from PIL import Image  # optional
        im = Image.open(path).convert('RGBA')
        return im.width, im.height, list(im.getdata())
    except ImportError:
        pass
    with open(path, 'rb') as f:
        data = f.read()
    if data[:8] != _SIG:
        raise SystemExit(f'{path}: not a PNG. Convert it to PNG first, or `pip install pillow` to read other formats.')
    pos, idat, plte, trns = 8, b'', None, None
    while pos < len(data):
        ln, = struct.unpack('>I', data[pos:pos + 4])
        ct, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if ct == b'IHDR':
            W, H, bd, ctype, _, _, inter = struct.unpack('>IIBBBBB', body)
        elif ct == b'PLTE':
            plte = [tuple(body[i:i + 3]) for i in range(0, len(body), 3)]
        elif ct == b'tRNS':
            trns = body
        elif ct == b'IDAT':
            idat += body
        elif ct == b'IEND':
            break
    if inter:
        raise SystemExit(f'{path}: interlaced PNG -- re-save without interlace or install pillow.')
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
    bits = ch * bd
    stride = (W * bits + 7) // 8
    bpp = max(1, bits // 8)
    raw = zlib.decompress(idat)
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(H):
        ft = raw[i]
        line = bytearray(raw[i + 1:i + 1 + stride])
        i += 1 + stride
        if ft == 1:
            for k in range(bpp, stride):
                line[k] = (line[k] + line[k - bpp]) & 255
        elif ft == 2:
            for k in range(stride):
                line[k] = (line[k] + prev[k]) & 255
        elif ft == 3:
            for k in range(stride):
                a = line[k - bpp] if k >= bpp else 0
                line[k] = (line[k] + ((a + prev[k]) >> 1)) & 255
        elif ft == 4:
            for k in range(stride):
                a = line[k - bpp] if k >= bpp else 0
                b = prev[k]
                c = prev[k - bpp] if k >= bpp else 0
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[k] = (line[k] + pr) & 255
        rows.append(line)
        prev = line

    def samples(line):
        if bd == 8:
            return list(line)
        if bd == 16:
            return [line[k] for k in range(0, len(line), 2)]
        per, mask = 8 // bd, (1 << bd) - 1
        out = []
        for byte in line:
            for s in range(per):
                out.append((byte >> (8 - bd * (s + 1))) & mask)
        return out

    px = []
    for line in rows:
        s = samples(line)
        for x in range(W):
            if ctype == 6:
                px.append(tuple(s[x * 4:x * 4 + 4]))
            elif ctype == 2:
                px.append(tuple(s[x * 3:x * 3 + 3]) + (255,))
            elif ctype == 3:
                idx = s[x]
                r, g, b = plte[idx]
                a = trns[idx] if trns and idx < len(trns) else 255
                px.append((r, g, b, a))
            elif ctype == 0:
                v = s[x] * 255 // ((1 << bd) - 1) if bd < 8 else s[x]
                px.append((v, v, v, 255))
            elif ctype == 4:
                px.append((s[x * 2], s[x * 2], s[x * 2], s[x * 2 + 1]))
    return W, H, px


# ---------------------------------------------------------------- views
def to_rgba(img, palette):
    return [(0, 0, 0, 0) if v is None else palette.rgb[v] + (255,) for v in img]


def upscale(W, H, rgba, unit):
    out = []
    for y in range(H):
        row = []
        for x in range(W):
            row.extend([rgba[y * W + x]] * unit)
        for _ in range(unit):
            out.extend(row)
    return W * unit, H * unit, out


def preview(W, H, img, palette, unit, used):
    """Upscaled view with a faint dot grid, transparency checker, a palette
    strip (used colors full height, unused short) and, at the bottom, the
    sprite at real size (1x) and 2x -- check readability there, not only zoomed."""
    u = max(unit, 4)
    sw = max(8, (W * u) // len(palette))
    strip_h = max(16, u * 3)
    thumb_top = H * u + strip_h + 10
    PW = max(W * u, sw * len(palette), 3 * W + 24)
    PH = thumb_top + 2 * H + 6
    out = [(40, 40, 46, 255)] * (PW * PH)
    for y in range(H * u):
        for x in range(W * u):
            v = img[(y // u) * W + (x // u)]
            if v is None:
                c = (205, 205, 210, 255) if ((x // 4 + y // 4) % 2) else (235, 235, 240, 255)
            else:
                c = palette.rgb[v] + (255,)
            if u >= 4 and (x % u == 0 or y % u == 0):  # grid line: darken 18%
                c = (int(c[0] * 0.82), int(c[1] * 0.82), int(c[2] * 0.82), 255)
            out[y * PW + x] = c
    top = H * u + 4
    for i in range(len(palette)):
        h = strip_h if i in used else strip_h // 3
        for y in range(top + strip_h - h, top + strip_h):
            for x in range(i * sw, min(PW, (i + 1) * sw - 1)):
                out[y * PW + x] = palette.rgb[i] + (255,)
    for scale, ox in ((1, 6), (2, W + 16)):
        for y in range(H * scale):
            for x in range(W * scale):
                v = img[(y // scale) * W + (x // scale)]
                c = (120, 120, 128, 255) if v is None else palette.rgb[v] + (255,)
                out[(thumb_top + y) * PW + ox + x] = c
    return PW, PH, out


def sheet(images, gap=8, bg=(60, 60, 68, 255)):
    """Side-by-side contact sheet of (W, H, rgba) images; transparency -> checker."""
    W = sum(w for w, _, _ in images) + gap * (len(images) + 1)
    H = max(h for _, h, _ in images) + 2 * gap
    out = [bg] * (W * H)
    x0 = gap
    for w, h, px in images:
        for y in range(h):
            for x in range(w):
                c = px[y * w + x]
                if c[3] < 128:
                    c = (200, 200, 205, 255) if ((x // 8 + y // 8) % 2) else (225, 225, 230, 255)
                out[(y + gap) * W + x0 + x] = c
        x0 += w + gap
    return W, H, out
