#!/usr/bin/env python3
"""World news of Thursday 3 December 2026, summed up in one image.

Pure Python 3 standard library only (binascii, os, struct, zlib). No
network access, no randomness, no timestamps: running this program twice
produces byte-identical output.

Run:  python3 main.py
Out:  /output/entry.png  (MAKEFUN_OUTPUT_DIR, default /output)

The image is 1024x1024, a newspaper-style front page: a title band with the
date, then six story blocks covering the day's most consequential stories
across Ukraine, Washington/tech, the Middle East, climate, Europe and Asia.

Revision note (read-back self-check after the first draft): the rendered
image was inspected and reads cleanly, but the Houthi card's first body
line repeated its own headline ("HOUTHI MISSILE HITS RIYADH; DEBRIS").
Rewrote both body lines so the card states the interception first and
keeps the two casualty facts: "SAUDI ARABIA INTERCEPTS HOUTHI MISSILE" /
"DEBRIS HURTS 4; 4 SYRIAN OFFICERS KILLED". No other content changed.
"""

import binascii
import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Canvas
# ---------------------------------------------------------------------------

WIDTH = 1024
HEIGHT = 1024

PAPER = (245, 239, 227)   # warm paper
CARD = (255, 255, 255)    # story card
CARD_EDGE = (216, 210, 196)
NAVY = (18, 38, 63)       # header band / headline text
GOLD = (201, 162, 39)     # header rule
BODY = (51, 51, 51)       # body text
CHIP = (240, 235, 221)    # icon chip background
FOOT = (120, 112, 96)     # footer credit text


class Canvas:
    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.px = bytearray(color * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def rect_outline(self, x, y, w, h, color, t=1):
        self.fill_rect(x, y, w, t, color)
        self.fill_rect(x, y + h - t, w, t, color)
        self.fill_rect(x, y, t, h, color)
        self.fill_rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        # Bresenham line with square thickness.
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, t=1, fill=False):
        # Midpoint circle; outline or filled.
        x = r
        y = 0
        err = 0
        while x >= y:
            if fill:
                for xx in range(cx - x, cx + x + 1):
                    self.set(xx, cy + y, color)
                    self.set(xx, cy - y, color)
                for xx in range(cx - y, cx + y + 1):
                    self.set(xx, cy + x, color)
                    self.set(xx, cy - x, color)
            else:
                for px, py in ((cx + x, cy + y), (cx + y, cy + x),
                               (cx - y, cy + x), (cx - x, cy + y),
                               (cx - x, cy - y), (cx - y, cy - x),
                               (cx + y, cy - x), (cx + x, cy - y)):
                    self.fill_rect(px - t // 2, py - t // 2, t, t, color)
            y += 1
            err += 1 + 2 * y
            if 2 * (err - x) + 1 > 0:
                x -= 1
                err += 1 - 2 * x


# ---------------------------------------------------------------------------
# 5x7 bitmap font (uppercase, digits, common punctuation)
# Each glyph is 7 rows of 5 characters: '#' = on, '.' = off.
# ---------------------------------------------------------------------------

FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '(': ("....#", "...#.", "..#..", "..#..", "..#..", "...#.", "....#"),
    ')': ("#....", ".#...", "..#..", "..#..", "..#..", ".#...", "#...."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '&': (".###.", "#...#", "#...#", ".#.#.", "#.#..", "#..#.", ".##.#"),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(canvas, x, y, text, scale, color):
    """Draw uppercase text; unknown chars render as blank."""
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '#':
                    canvas.fill_rect(cx + col * scale, y + row * scale,
                                     scale, scale, color)
        cx += 6 * scale
    return cx


# ---------------------------------------------------------------------------
# Content: six stories of 3 December 2026.
# Each entry: (accent color, tag, headline, body line 1, body line 2, icon)
# ---------------------------------------------------------------------------

STORIES = [
    ((176, 58, 46), "UKRAINE", "KYIV MALL HIT BY MISSILE",
     "RUSSIAN MISSILE HITS A SHOPPING CENTER",
     "IN KYIV; AT LEAST 4 KILLED, DOZENS HURT.", "blast"),
    ((46, 95, 163), "WASHINGTON", "HUANG ADMITS CHIP SMUGGLING",
     "NVIDIA CHIEF TELLS SENATE CHIPS WERE",
     "SMUGGLED TO CHINA; ADMITS AFFAIR WITH VP.", "chip"),
    ((183, 121, 31), "MIDDLE EAST", "HOUTHI MISSILE HITS RIYADH",
     "SAUDI ARABIA INTERCEPTS HOUTHI MISSILE",
     "DEBRIS HURTS 4; 4 SYRIAN OFFICERS KILLED.", "missile"),
    ((14, 124, 123), "CLIMATE", "STRONGEST EL NINO ON RECORD",
     "WMO: STRONGEST EL NINO SINCE 1950;",
     "NOVEMBER FIRST MONTH ABOVE 2C WARMING.", "sun"),
    ((91, 74, 138), "EUROPE", "DENMARK JOINS NUCLEAR SHIELD",
     "DENMARK SIGNS ON TO FRANCE'S NUCLEAR",
     "DETERRENCE PACT SIGNED WITH MACRON.", "atom"),
    ((31, 111, 74), "ASIA", "NEPAL DECLARES 3,915 FLOOD DEAD",
     "3,915 MISSING IN AUGUST FLOODS DECLARED",
     "DEAD; FLOOD TOLL NOW TOPS 5,000.", "mountain"),
]


def draw_icon(canvas, kind, x, y, size, color):
    """Simple geometric icon inside a size x size box at (x, y)."""
    c = color
    if kind == "blast":
        # City buildings with an explosion star above them.
        canvas.fill_rect(x + 16, y + 52, 22, 30, c)
        canvas.fill_rect(x + 42, y + 40, 22, 42, c)
        canvas.fill_rect(x + 68, y + 58, 14, 24, c)
        canvas.line(x + 48, y + 14, x + 48, y + 34, c, 4)
        canvas.line(x + 30, y + 20, x + 42, y + 30, c, 4)
        canvas.line(x + 66, y + 20, x + 54, y + 30, c, 4)
        canvas.line(x + 24, y + 34, x + 40, y + 34, c, 4)
        canvas.line(x + 56, y + 34, x + 72, y + 34, c, 4)
        canvas.circle(x + 48, y + 28, 6, c, 3, fill=True)
    elif kind == "chip":
        # Microchip: square body, pins on four sides, inner die.
        canvas.rect_outline(x + 28, y + 28, 40, 40, c, 4)
        canvas.fill_rect(x + 40, y + 40, 16, 16, c)
        for i in range(3):
            off = 34 + i * 14
            canvas.fill_rect(x + off, y + 18, 5, 10, c)
            canvas.fill_rect(x + off, y + 68, 5, 10, c)
            canvas.fill_rect(x + 18, y + off, 10, 5, c)
            canvas.fill_rect(x + 68, y + off, 10, 5, c)
    elif kind == "missile":
        # Rocket rising diagonally, with flame.
        canvas.line(x + 34, y + 62, x + 58, y + 26, c, 7)
        canvas.line(x + 58, y + 26, x + 70, y + 16, c, 4)
        canvas.line(x + 70, y + 16, x + 62, y + 34, c, 4)
        canvas.line(x + 34, y + 62, x + 22, y + 62, c, 4)
        canvas.line(x + 34, y + 62, x + 34, y + 74, c, 4)
        canvas.line(x + 28, y + 68, x + 20, y + 80, c, 4)
        canvas.line(x + 34, y + 70, x + 30, y + 82, c, 4)
        canvas.line(x + 40, y + 68, x + 42, y + 80, c, 4)
    elif kind == "sun":
        # Sun with rays above ocean waves.
        canvas.circle(x + 48, y + 36, 18, c, 4)
        canvas.circle(x + 48, y + 36, 8, c, 3, fill=True)
        for dx, dy in ((0, -32), (23, -23), (32, 0), (23, 23),
                       (-23, -23), (-32, 0), (-23, 23)):
            canvas.line(x + 48, y + 36, x + 48 + dx, y + 36 + dy, c, 3)
        canvas.line(x + 14, y + 70, x + 34, y + 70, c, 3)
        canvas.line(x + 44, y + 70, x + 82, y + 70, c, 3)
        canvas.line(x + 20, y + 80, x + 40, y + 80, c, 3)
        canvas.line(x + 50, y + 80, x + 76, y + 80, c, 3)
    elif kind == "atom":
        # Atom: nucleus with two electron orbits.
        canvas.circle(x + 48, y + 48, 26, c, 3)
        canvas.circle(x + 48, y + 48, 40, c, 3)
        canvas.circle(x + 48, y + 48, 7, c, 3, fill=True)
        canvas.fill_rect(x + 48 - 3, y + 48 - 43, 6, 6, c)
        canvas.fill_rect(x + 48 + 37, y + 48 - 3, 6, 6, c)
        canvas.fill_rect(x + 48 - 40, y + 48 - 3, 6, 6, c)
    elif kind == "mountain":
        # Two mountain peaks with a flood wave at the base.
        canvas.line(x + 14, y + 78, x + 40, y + 26, c, 4)
        canvas.line(x + 40, y + 26, x + 58, y + 58, c, 4)
        canvas.line(x + 48, y + 78, x + 70, y + 34, c, 4)
        canvas.line(x + 70, y + 34, x + 84, y + 78, c, 4)
        canvas.line(x + 40, y + 26, x + 34, y + 40, c, 3)
        canvas.line(x + 40, y + 26, x + 46, y + 40, c, 3)
        canvas.line(x + 14, y + 84, x + 34, y + 84, c, 3)
        canvas.line(x + 44, y + 84, x + 82, y + 84, c, 3)


# ---------------------------------------------------------------------------
# PNG encoding (deterministic: fixed filter, zlib level 9, no ancillary data)
# ---------------------------------------------------------------------------

def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for yy in range(canvas.h):
        raw.append(0)  # filter: None
        start = yy * stride
        raw += canvas.px[start:start + stride]
    idat = zlib.compress(bytes(raw), 9)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", idat)
            + _chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Compose the image
# ---------------------------------------------------------------------------

def build():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Header band.
    cv.fill_rect(0, 0, WIDTH, 140, NAVY)
    title = "THE WORLD IN ONE DAY"
    draw_text(cv, (WIDTH - text_width(title, 6)) // 2, 26,
              title, 6, (255, 255, 255))
    subtitle = "THURSDAY, 3 DECEMBER 2026"
    draw_text(cv, (WIDTH - text_width(subtitle, 4)) // 2, 84,
              subtitle, 4, (201, 162, 39))
    cv.fill_rect(0, 140, WIDTH, 6, GOLD)

    # Story cards.
    top = 164
    block_h = 128
    gap = 8
    for i, (accent, tag, headline, line1, line2, icon) in enumerate(STORIES):
        y = top + i * (block_h + gap)
        cv.fill_rect(24, y, WIDTH - 48, block_h, CARD)
        cv.rect_outline(24, y, WIDTH - 48, block_h, CARD_EDGE, 2)
        cv.fill_rect(24, y, 12, block_h, accent)
        # Icon chip.
        cv.fill_rect(52, y + 16, 96, 96, CHIP)
        cv.rect_outline(52, y + 16, 96, 96, CARD_EDGE, 2)
        draw_icon(cv, icon, 52, y + 16, 96, accent)
        # Tag, headline, body.
        draw_text(cv, 168, y + 14, tag, 3, accent)
        draw_text(cv, 168, y + 42, headline, 4, NAVY)
        draw_text(cv, 168, y + 78, line1, 3, BODY)
        draw_text(cv, 168, y + 102, line2, 3, BODY)

    # Footer credit line.
    footer = "SOURCES: BBC, GUARDIAN, REUTERS, AP, LE MONDE, WMO - 3 DEC 2026"
    draw_text(cv, (WIDTH - text_width(footer, 2)) // 2, 988,
              footer, 2, FOOT)
    return cv


def main():
    canvas = build()
    data = encode_png(canvas)
    # The grader mounts its output directory at MAKEFUN_OUTPUT_DIR (or
    # /output) and makes the repository itself read-only, so write only
    # there -- never next to this file.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
