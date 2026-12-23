"""An animated GIF from exact colors (at most 255), with nothing but the standard library."""
import struct


def _lzw(codes, size):
    clear, end = 1 << size, (1 << size) + 1
    out, acc, bits = bytearray(), 0, 0
    table, width, nxt = {}, size + 1, end + 1

    def put(c):
        nonlocal acc, bits
        acc |= c << bits
        bits += width
        while bits >= 8:
            out.append(acc & 255)
            acc >>= 8
            bits -= 8

    put(clear)
    cur = codes[0]
    for c in codes[1:]:
        k = (cur, c)
        if k in table:
            cur = table[k]
            continue
        put(cur)
        if nxt < 4096:
            table[k] = nxt
            nxt += 1
            if nxt > (1 << width) and width < 12:
                width += 1
        else:
            put(clear)
            table, width, nxt = {}, size + 1, end + 1
        cur = c
    put(cur)
    put(end)
    if bits:
        out.append(acc & 255)
    return bytes(out)


def write_gif(path, w, h, frames, ms, loop=True):
    """frames: lists of w*h (r, g, b) or None for transparent; ms: time of each frame."""
    colors = sorted({c[:3] for f in frames for c in f if c is not None})
    if len(colors) > 255:
        raise ValueError(f'a GIF holds 255 colors and this animation has {len(colors)}; use the PNG sheet')
    index, table = {c: i + 1 for i, c in enumerate(colors)}, [(0, 0, 0)] + colors
    size = max(2, (len(table) - 1).bit_length())
    table += [(0, 0, 0)] * ((1 << size) - len(table))
    out = bytearray(b'GIF89a' + struct.pack('<HHBBB', w, h, 0xF0 | (size - 1), 0, 0))
    out += bytes(v for c in table for v in c)
    if loop:
        out += b'\x21\xff\x0bNETSCAPE2.0\x03\x01\x00\x00\x00'
    for f, t in zip(frames, ms):
        clear = any(c is None for c in f)
        out += b'\x21\xf9\x04' + struct.pack('<BHB', (2 << 2) | clear, round(t / 10), 0) + b'\x00'
        out += b'\x2c' + struct.pack('<HHHHB', 0, 0, w, h, 0) + bytes([size])
        data = _lzw([0 if c is None else index[c[:3]] for c in f], size)
        for i in range(0, len(data), 255):
            part = data[i:i + 255]
            out += bytes([len(part)]) + part
        out += b'\x00'
    with open(path, 'wb') as fh:
        fh.write(bytes(out) + b'\x3b')
