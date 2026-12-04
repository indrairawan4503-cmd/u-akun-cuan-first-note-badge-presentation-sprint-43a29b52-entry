#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint — variant B (tight crop on the stamp).

Presents the real FIRST NOTE badge (earned on-chain, token #376) as the
unmistakable subject of the frame: the stamp large and centred, with the
entrant's name, Prelude Pass number and 8-note melody as large legible
captions underneath, a slim DETAIL PASSPORT header strip on top so it still
reads as the stamp in the Detail Passport section.

Standard library only. No network. Deterministic: two runs are byte-identical.
Writes /output/entry.png first, then a repo-root copy guarded in try/except.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ---------------------------------------------------------------
NAVY = (9, 14, 28)         # deep navy, matches the badge art background
NAVY2 = (15, 23, 42)       # slightly lighter navy for the header band
GOLD = (216, 180, 90)      # badge gold
GOLD_DIM = (168, 138, 66)  # dimmer gold for the footer line
IVORY = (245, 241, 230)    # caption text

# ---- 5x7 bitmap font (glyphs as 7 rows of 5 bits) --------------------------
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "#": ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw text left-aligned at (x, y); glyphs are 5x7 scaled by `scale`."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            xx = cx + col * scale + dx
                            yy = y + row * scale + dy
                            if 0 <= xx < W and 0 <= yy < H:
                                px[yy * W + xx] = color
        cx += 6 * scale


def draw_text_centered(px, cx, y, text, scale, color):
    draw_text(px, cx - text_width(text, scale) // 2, y, text, scale, color)


def fill_rect(px, x0, y0, x1, y1, color):
    for yy in range(max(0, y0), min(H, y1)):
        base = yy * W
        for xx in range(max(0, x0), min(W, x1)):
            px[base + xx] = color


def draw_ring(px, cx, cy, r, color, thick=3):
    """Thin circle outline, plotted parametrically."""
    import math
    steps = int(2 * math.pi * r * 2)
    for i in range(steps):
        a = 2 * math.pi * i / steps
        for t in range(-thick // 2, thick // 2 + 1):
            xx = int(round(cx + (r + t) * math.cos(a)))
            yy = int(round(cy + (r + t) * math.sin(a)))
            if 0 <= xx < W and 0 <= yy < H:
                px[yy * W + xx] = color


# ---- minimal stdlib PNG decoder (8-bit RGBA, non-interlaced) ---------------
def decode_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos = 8
    idat = b""
    width = height = bitdepth = colortype = None
    while pos < len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        chunk = data[pos + 8:pos + 8 + length]
        if ctype == b"IHDR":
            width, height, bitdepth, colortype, _, _, interlace = struct.unpack(
                ">IIBBBBB", chunk)
            assert bitdepth == 8 and colortype == 6 and interlace == 0
        elif ctype == b"IDAT":
            idat += chunk
        elif ctype == b"IEND":
            break
        pos += 12 + length
    raw = zlib.decompress(idat)
    bpp = 4
    stride = width * bpp
    out = bytearray(width * height * bpp)
    prev = bytearray(stride)
    p = 0
    for y in range(height):
        f = raw[p]
        p += 1
        line = bytearray(raw[p:p + stride])
        p += stride
        if f == 1:  # Sub
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif f == 2:  # Up
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif f == 3:  # Average
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((a + prev[i]) // 2)) & 0xFF
        elif f == 4:  # Paeth
            for i in range(stride):
                a = line[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                pp = a + b - c
                pa, pb, pc = abs(pp - a), abs(pp - b), abs(pp - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[i] = (line[i] + pr) & 0xFF
        out[y * stride:(y + 1) * stride] = line
        prev = line
    return width, height, out


def blit_bilinear(px, src_w, src_h, src, dst_x, dst_y, dst_w, dst_h):
    """Composite src RGBA scaled to dst_w x dst_h, alpha-blended."""
    for dy in range(dst_h):
        sy = (dy + 0.5) * src_h / dst_h - 0.5
        y0 = max(0, min(src_h - 2, int(sy)))
        fy = max(0.0, min(1.0, sy - y0))
        yy = dst_y + dy
        if yy < 0 or yy >= H:
            continue
        for dx in range(dst_w):
            sx = (dx + 0.5) * src_w / dst_w - 0.5
            x0 = max(0, min(src_w - 2, int(sx)))
            fx = max(0.0, min(1.0, sx - x0))
            xx = dst_x + dx
            if xx < 0 or xx >= W:
                continue
            acc = [0.0, 0.0, 0.0, 0.0]
            for wy, wgt_y in ((y0, 1 - fy), (y0 + 1, fy)):
                for wx, wgt_x in ((x0, 1 - fx), (x0 + 1, fx)):
                    wgt = wgt_y * wgt_x
                    off = (wy * src_w + wx) * 4
                    for c in range(4):
                        acc[c] += src[off + c] * wgt
            a = acc[3] / 255.0
            idx = yy * W + xx
            bg = px[idx]
            px[idx] = tuple(
                int(round(acc[c] * a + bg[c] * (1 - a))) for c in range(3))


# ---- PNG encoder (filter 0, zlib level 9) ----------------------------------
def encode_png(px):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r, g, b = px[y * W + x]
            raw.extend((r, g, b))
    comp = zlib.compress(bytes(raw), 9)

    def chunk(ctype, payload):
        out = struct.pack(">I", len(payload)) + ctype + payload
        return out + struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    px = [NAVY] * (W * H)

    # Slim passport header strip (keeps the Detail Passport context).
    fill_rect(px, 0, 0, W, 78, NAVY2)
    draw_text_centered(px, W // 2, 25, "DETAIL PASSPORT - FIRST NOTE", 4, GOLD)
    fill_rect(px, 112, 78, W - 112, 81, GOLD)

    # The FIRST NOTE stamp, dominant and centred.
    # neighbouring badge intrudes at the right edge (x >= ~335), so crop
    # the source to x in [16, 332): the left crop also drops a faint
    # vertical streak in the source photo at x ~ 10-12. Our medallion's
    # own border ends ~x=332, so the full stamp survives the crop.
    here = os.path.dirname(os.path.abspath(__file__))
    bw, bh, badge = decode_png(os.path.join(here, "assets", "badge-first-note.png"))
    crop_x0, crop_x1 = 16, 332
    crop_w = crop_x1 - crop_x0
    cropped = bytearray(crop_w * bh * 4)
    for yy in range(bh):
        src_off = yy * bw * 4 + crop_x0 * 4
        cropped[yy * crop_w * 4:(yy + 1) * crop_w * 4] = badge[src_off:src_off + crop_w * 4]
    badge_size = 600
    badge_w = badge_size * crop_w // bh  # 526, keeps the 316:360 aspect
    bx = (W - badge_w) // 2
    by = 104
    blit_bilinear(px, crop_w, bh, cropped, bx, by, badge_w, badge_size)
    # Gold frame ring, drawn AFTER the badge so it reads as a deliberate frame.
    draw_ring(px, W // 2, by + badge_size // 2, badge_size // 2 + 8, GOLD, 3)

    # One short leader line from the stamp down to the name caption.
    fill_rect(px, W // 2 - 2, by + badge_size + 16, W // 2 + 2, 742, GOLD)
    fill_rect(px, W // 2 - 8, by + badge_size + 10, W // 2 + 8, by + badge_size + 16, GOLD)

    # Large legible captions: name, Pass number, melody.
    draw_text_centered(px, W // 2, 748, "DEALOVA.AI", 9, IVORY)
    draw_text_centered(px, W // 2, 836, "PRELUDE PASS #515", 6, GOLD)
    draw_text_centered(px, W // 2, 898, "MELODY D4 E5 E4 A4 G5 A4 E5 C4", 5, IVORY)
    draw_text_centered(px, W // 2, 958, "FIRST NOTE - DAY 1 - TOKEN #376", 4, GOLD_DIM)

    png = encode_png(px)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as f:
        f.write(png)
    try:
        with open(os.path.join(here, "entry.png"), "wb") as f:
            f.write(png)
    except OSError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
