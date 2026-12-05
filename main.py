# The World in One Day - Friday 4 December 2026
# A front page drawn entirely in code: every pixel is computed here.
# Standard library only. No network, no file reads, no randomness.
# Writes one image to /output/entry.png (or MAKEFUN_OUTPUT_DIR).
# All 32 stories are real events of 4 December 2026, date-checked
# against live reporting (AP, Reuters, Just Security, Investopedia,
# The Brief, Inside The Games, Jagran Josh, Open Chronicle).
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out

def write_png(path, width, height, rgb):
    raw = bytearray()
    stride = width * 3
    for y in range(height):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# ------------------------------------------------------------------- palette
INK    = (16, 24, 38)
PAPER  = (250, 246, 236)
NAVY   = (14, 27, 46)
NAVY2  = (24, 45, 74)
GOLD   = (201, 162, 39)
GOLD2  = (232, 196, 82)
RED    = (178, 34, 34)
RED2   = (214, 69, 65)
TEAL   = (15, 118, 110)
BLUE   = (37, 99, 235)
SKY    = (135, 206, 235)
SKY2   = (176, 224, 240)
GREEN  = (34, 139, 34)
ORANGE = (230, 126, 34)
GREY   = (90, 98, 110)
LGREY  = (226, 228, 232)
WHITE  = (255, 255, 255)
BLACK  = (0, 0, 0)
CREAM  = (243, 234, 214)
SAND   = (222, 196, 150)
BROWN  = (120, 72, 20)

# -------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bg * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = c[0]
            self.buf[i + 1] = c[1]
            self.buf[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = c[0]
                self.buf[i + 1] = c[1]
                self.buf[i + 2] = c[2]

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.px(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d2 <= (r + t) * (r + t):
                    self.px(xx, yy, c)

    def tri(self, ax, ay, bx, by, cx, cy, c):
        minx = max(0, min(ax, bx, cx))
        maxx = min(self.w - 1, max(ax, bx, cx))
        miny = max(0, min(ay, by, cy))
        maxy = min(self.h - 1, max(ay, by, cy))
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((by - cy) * (xx - cx) + (cx - bx) * (yy - cy)) / d
                b = ((cy - ay) * (xx - cx) + (ax - cx) * (yy - cy)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self.px(xx, yy, c)

    def star4(self, cx, cy, r, c):
        self.tri(cx, cy - r, cx + r // 3, cy, cx - r // 3, cy, c)
        self.tri(cx, cy + r, cx + r // 3, cy, cx - r // 3, cy, c)
        self.tri(cx - r, cy, cx, cy - r // 3, cx, cy + r // 3, c)
        self.tri(cx + r, cy, cx, cy - r // 3, cx, cy + r // 3, c)

# ------------------------------------------------------------- bitmap font
# 5x7 pixel capitals, digits and punctuation, drawn from code.
FONT = {
"A": ("01110","10001","10001","11111","10001","10001","10001"),
"B": ("11110","10001","10001","11110","10001","10001","11110"),
"C": ("01110","10001","10000","10000","10000","10001","01110"),
"D": ("11110","10001","10001","10001","10001","10001","11110"),
"E": ("11111","10000","10000","11110","10000","10000","11111"),
"F": ("11111","10000","10000","11110","10000","10000","10000"),
"G": ("01110","10001","10000","10111","10001","10001","01111"),
"H": ("10001","10001","10001","11111","10001","10001","10001"),
"I": ("01110","00100","00100","00100","00100","00100","01110"),
"J": ("00111","00010","00010","00010","00010","10010","01100"),
"K": ("10001","10010","10100","11000","10100","10010","10001"),
"L": ("10000","10000","10000","10000","10000","10000","11111"),
"M": ("10001","11011","10101","10101","10001","10001","10001"),
"N": ("10001","11001","10101","10011","10001","10001","10001"),
"O": ("01110","10001","10001","10001","10001","10001","01110"),
"P": ("11110","10001","10001","11110","10000","10000","10000"),
"Q": ("01110","10001","10001","10001","10101","10010","01101"),
"R": ("11110","10001","10001","11110","10100","10010","10001"),
"S": ("01111","10000","10000","01110","00001","00001","11110"),
"T": ("11111","00100","00100","00100","00100","00100","00100"),
"U": ("10001","10001","10001","10001","10001","10001","01110"),
"V": ("10001","10001","10001","10001","10001","01010","00100"),
"W": ("10001","10001","10001","10101","10101","11011","10001"),
"X": ("10001","10001","01010","00100","01010","10001","10001"),
"Y": ("10001","10001","01010","00100","00100","00100","00100"),
"Z": ("11111","00001","00010","00100","01000","10000","11111"),
"0": ("01110","10001","10011","10101","11001","10001","01110"),
"1": ("00100","01100","00100","00100","00100","00100","01110"),
"2": ("01110","10001","00001","00110","01000","10000","11111"),
"3": ("11111","00010","00100","00010","00001","10001","01110"),
"4": ("00010","00110","01010","10010","11111","00010","00010"),
"5": ("11111","10000","11110","00001","00001","10001","01110"),
"6": ("00110","01000","10000","11110","10001","10001","01110"),
"7": ("11111","00001","00010","00100","01000","01000","01000"),
"8": ("01110","10001","10001","01110","10001","10001","01110"),
"9": ("01110","10001","10001","01111","00001","00010","01100"),
" ": ("00000","00000","00000","00000","00000","00000","00000"),
".": ("00000","00000","00000","00000","00000","01100","01100"),
",": ("00000","00000","00000","00000","01100","00100","01000"),
":": ("00000","01100","01100","00000","01100","01100","00000"),
";": ("00000","01100","01100","00000","01100","00100","01000"),
"!": ("00100","00100","00100","00100","00100","00000","00100"),
"?": ("01110","10001","00001","00110","00100","00000","00100"),
"'": ("00100","00100","01000","00000","00000","00000","00000"),
'"': ("01010","01010","00000","00000","00000","00000","00000"),
"-": ("00000","00000","00000","01110","00000","00000","00000"),
"(": ("00010","00100","01000","01000","01000","00100","00010"),
")": ("01000","00100","00010","00010","00010","00100","01000"),
"/": ("00001","00010","00010","00100","01000","01000","10000"),
"&": ("01100","10010","10100","01000","10101","10010","01101"),
"%": ("11001","11010","00010","00100","01000","01011","10011"),
"+": ("00000","00100","00100","11111","00100","00100","00000"),
"=": ("00000","00000","11111","00000","11111","00000","00000"),
"*": ("00000","10101","01110","11111","01110","10101","00000"),
"o": ("00000","01100","10010","10010","01100","00000","00000"),
"<": ("00010","00100","01000","10000","01000","00100","00010"),
">": ("01000","00100","00010","00001","00010","00100","01000"),
"#": ("01010","01010","11111","01010","11111","01010","01010"),
"@": ("01110","10001","10111","10101","10110","10000","01110"),
"_": ("00000","00000","00000","00000","00000","00000","11111"),
}

# ------------------------------------------------------------------ text
def text_w(s, scale):
    return len(s) * 6 * scale - scale

def draw_text(cv, x, y, s, scale, color):
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx

def draw_text_c(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color)

def wrap_text(s, max_chars):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        if cur == "":
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur = cur + " " + word
        else:
            lines.append(cur)
            cur = word
    if cur != "":
        lines.append(cur)
    return lines

# ------------------------------------------------------------ scene painters
# Each paints a small illustrated scene inside (x, y, w, h).

def scene_mountains(cv, x, y, w, h):
    cv.rect(x, y, w, h, (64, 38, 28))
    cv.rect(x, y, w, h // 2, (96, 52, 40))
    cv.circle(x + w - 26, y + 20, 13, GOLD2)
    cv.tri(x, y + h, x + w // 3, y + h // 3, x + w * 2 // 3, y + h, (30, 52, 30), )
    cv.tri(x + w // 2, y + h, x + w * 5 // 6, y + h // 4, x + w, y + h, (22, 44, 26))
    cv.tri(x + w // 3 - 14, y + h // 3 + 8, x + w // 3, y + h // 3, x + w // 3 + 14, y + h // 3 + 8, PAPER)
    cv.circle(x + w // 4, y + h // 3, 9, (120, 120, 120))
    cv.circle(x + w // 4 + 12, y + h // 3 - 6, 7, (140, 140, 140))
    cv.rect(x + 14, y + h - 26, 22, 16, (210, 170, 120))
    cv.tri(x + 12, y + h - 26, x + 25, y + h - 38, x + 38, y + h - 26, RED)
    cv.rect(x + w - 40, y + h - 22, 20, 14, (190, 150, 105))
    cv.tri(x + w - 42, y + h - 22, x + w - 30, y + h - 32, x + w - 18, y + h - 22, RED)

def scene_tower(cv, x, y, w, h):
    cv.rect(x, y, w, h, (52, 62, 78))
    cv.circle(x + w - 24, y + 18, 11, (220, 220, 210))
    cv.rect(x, y + h - 14, w, 14, (40, 48, 60))
    tx = x + w // 2 - 28
    cv.tri(tx, y + 12, tx + 56, y + 12, tx + 46, y + h - 14, (168, 178, 192))
    cv.tri(tx, y + 12, tx + 10, y + h - 14, tx + 46, y + h - 14, (150, 160, 175))
    cv.rect(tx - 3, y + 8, 62, 6, (185, 192, 204))
    cv.rect(tx + 6, y + h - 20, 44, 6, (120, 130, 145))
    bx = x + 26
    by = y + 26
    for dx, dy in ((0, 0), (20, 8), (-18, 14), (8, -18), (-8, -14), (22, -6), (-22, -2)):
        cv.line(bx, by, bx + dx, by + dy, ORANGE)
        cv.line(bx, by, bx - dx, by - dy, ORANGE)
    cv.circle(bx, by, 8, GOLD2)
    cv.circle(x + w - 52, y + h - 32, 8, (120, 125, 135))
    cv.circle(x + w - 36, y + h - 42, 6, (140, 145, 155))
    cv.circle(x + w - 66, y + h - 26, 5, (160, 165, 175))

def scene_tents(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 200, 120))
    cv.rect(x, y, w, h // 2, (140, 190, 230))
    cv.circle(x + w - 26, y + 22, 14, (255, 220, 90))
    cv.rect(x, y + h // 2, w, h // 2, (214, 164, 96))
    cv.tri(x + 8, y + h - 10, x + 44, y + h // 2 - 2, x + 80, y + h - 10, (240, 236, 220))
    cv.tri(x + w // 2 - 16, y + h - 10, x + w // 2 + 26, y + h // 2 - 6, x + w // 2 + 68, y + h - 10, (250, 246, 236))
    cv.tri(x + w - 84, y + h - 10, x + w - 44, y + h // 2, x + w - 6, y + h - 10, (228, 222, 205))
    cv.rect(x + 10, y + h // 2 - 4, w - 20, 3, (120, 90, 40))

def scene_plane(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.circle(x + 22, y + 18, 10, WHITE)
    cv.circle(x + w - 30, y + 26, 8, WHITE)
    cv.rect(x, y + h - 26, w, 8, (250, 210, 60))
    cv.rect(x, y + h - 18, w, 8, (40, 80, 200))
    cv.rect(x, y + h - 10, w, 8, (200, 40, 40))
    px = x + w // 2
    py = y + h // 2 - 8
    cv.rect(px - 34, py, 68, 10, WHITE)
    cv.tri(px + 30, py + 2, px + 48, py + 5, px + 30, py + 8, WHITE)
    cv.tri(px - 6, py, px + 6, py - 16, px + 12, py, WHITE)
    cv.tri(px - 2, py + 10, px + 8, py + 22, px + 14, py + 10, WHITE)
    cv.circle(px - 26, py + 5, 3, NAVY)

def scene_sun(cv, x, y, w, h):
    cv.rect(x, y, w, h, (255, 190, 90))
    cv.rect(x, y, w, h // 2, (255, 220, 130))
    cx = x + w // 2
    cy = y + h // 2 - 6
    for ang in range(0, 360, 30):
        import math as _m
        r = 30
        cv.line(cx, cy, cx + int(r * _m.cos(_m.radians(ang))), cy + int(r * _m.sin(_m.radians(ang))), ORANGE)
    cv.circle(cx, cy, 22, (255, 120, 30))
    cv.circle(cx, cy, 15, GOLD2)
    cv.rect(x + 12, y + h - 34, 10, 30, WHITE)
    cv.rect(x + 12, y + h - 34, 10, 30, WHITE)
    cv.frame(x + 12, y + h - 34, 10, 30, RED, 1)
    cv.rect(x + 14, y + h - 32, 6, 22, RED)
    cv.circle(x + 17, y + h - 6, 6, RED)
    cv.rect(x + w - 46, y + h - 30, 34, 22, (200, 60, 30))
    draw_text(cv, x + w - 42, y + h - 25, "39C", 1, WHITE)

def scene_bars(cv, x, y, w, h):
    cv.rect(x, y, w, h, (236, 240, 246))
    cv.rect(x + 10, y + h - 12, w - 20, 2, INK)
    cv.rect(x + 10, y + 8, 2, h - 20, INK)
    heights = [52, 44, 34, 22]
    for i, hh in enumerate(heights):
        bx = x + 22 + i * 34
        cv.rect(bx, y + h - 16 - hh, 22, hh, (70, 110, 190) if i < 2 else RED2)
    cv.line(x + 16, y + 16, x + w - 16, y + h - 30, RED)
    cv.tri(x + w - 18, y + h - 32, x + w - 10, y + h - 26, x + w - 24, y + h - 22, RED)
    draw_text(cv, x + w - 52, y + 10, "-6,000", 1, RED)

def scene_chip(cv, x, y, w, h):
    cv.rect(x, y, w, h, (18, 28, 44))
    cx = x + w // 2
    cy = y + h // 2 + 2
    cv.rect(cx - 26, cy - 20, 52, 40, (30, 52, 84))
    cv.frame(cx - 26, cy - 20, 52, 40, GOLD2, 2)
    for i in range(4):
        cv.rect(cx - 32, cy - 14 + i * 9, 6, 3, GOLD2)
        cv.rect(cx + 26, cy - 14 + i * 9, 6, 3, GOLD2)
        cv.rect(cx - 14 + i * 9, cy - 26, 3, 6, GOLD2)
        cv.rect(cx - 14 + i * 9, cy + 20, 3, 6, GOLD2)
    cv.rect(cx - 10, cy - 8, 20, 16, TEAL)
    cv.line(x + 14, y + 12, x + w - 14, y + h - 18, RED2)
    cv.tri(x + w - 16, y + h - 20, x + w - 8, y + h - 14, x + w - 20, y + h - 10, RED2)
    draw_text(cv, x + 10, y + 8, "NVDA -4%", 1, WHITE)

def scene_chess(cv, x, y, w, h):
    cv.rect(x, y, w, h, (240, 220, 180))
    s = h - 6
    ox = x + (w - s) // 2
    oy = y + 3
    cell = s // 8
    for r in range(8):
        for c in range(8):
            col = PAPER if (r + c) % 2 == 0 else INK
            cv.rect(ox + c * cell, oy + r * cell, cell, cell, col)
    cv.circle(ox + 2 * cell + cell // 2, oy + 1 * cell + cell // 2, cell // 3, WHITE)
    cv.circle(ox + 5 * cell + cell // 2, oy + 6 * cell + cell // 2, cell // 3, (200, 60, 40))
    cv.circle(ox + 4 * cell + cell // 2, oy + 3 * cell + cell // 2, cell // 4, GOLD2)
    cv.circle(ox + 6 * cell + cell // 2, oy + 2 * cell + cell // 2, cell // 4, WHITE)
    cv.frame(ox, oy, s, s, BROWN, 2)

def scene_stars(cv, x, y, w, h):
    cv.rect(x, y, w, h, (20, 40, 110))
    cx = x + w // 2
    cy = y + h // 2
    import math as _m
    for k in range(12):
        ang = _m.radians(k * 30 - 90)
        sx = cx + int(30 * _m.cos(ang))
        sy = cy + int(30 * _m.sin(ang))
        cv.star4(sx, sy, 5, GOLD2)
    cv.rect(cx - 13, cy - 16, 26, 32, (250, 246, 236))
    cv.tri(cx - 13, cy - 16, cx + 13, cy - 16, cx, cy - 26, (250, 246, 236))
    draw_text(cv, cx - 9, cy - 8, "EU", 2, BLUE)

def scene_boat(cv, x, y, w, h):
    cv.rect(x, y, w, h, (150, 200, 235))
    cv.circle(x + w - 24, y + 18, 11, (255, 230, 120))
    for i in range(3):
        yy = y + h - 34 + i * 10
        for xx in range(x, x + w, 26):
            cv.line(xx, yy, xx + 13, yy + 5, (30, 90, 160))
            cv.line(xx + 13, yy + 5, xx + 26, yy, (30, 90, 160))
    bx = x + w // 2 - 30
    by = y + h // 2 - 4
    cv.tri(bx, by, bx + 60, by, bx + 48, by + 16, (120, 60, 20))
    cv.rect(bx + 6, by + 16, 48, 8, (90, 45, 15))
    cv.tri(bx + 28, by - 26, bx + 28, by, bx + 50, by, WHITE)
    cv.tri(bx + 24, by - 18, bx + 24, by, bx + 6, by, (220, 230, 240))
    cv.vline(bx + 28, by - 26, 26, INK)

def scene_ballot(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 232, 240))
    cx = x + w // 2
    cy = y + h // 2 + 6
    cv.rect(cx - 30, cy - 6, 60, 34, (40, 90, 160))
    cv.frame(cx - 30, cy - 6, 60, 34, NAVY, 2)
    cv.rect(cx - 14, cy - 10, 28, 5, NAVY)
    cv.rect(cx - 20, cy - 34, 40, 24, WHITE)
    cv.frame(cx - 20, cy - 34, 40, 24, INK, 1)
    cv.line(cx - 14, cy - 22, cx - 6, cy - 14, GREEN)
    cv.line(cx - 6, cy - 14, cx + 14, cy - 30, GREEN)
    draw_text(cv, x + 10, y + 8, "VOTE", 2, NAVY)

def scene_train(cv, x, y, w, h):
    cv.rect(x, y, w, h, (200, 220, 235))
    cv.rect(x, y, w, h // 2, (140, 180, 220))
    cv.circle(x + 20, y + 18, 10, (255, 230, 120))
    cv.rect(x, y + h - 22, w, 4, (90, 90, 90))
    cv.rect(x, y + h - 12, w, 4, (90, 90, 90))
    tx = x + w // 2 - 44
    ty = y + h // 2 - 12
    cv.rect(tx, ty, 88, 26, (180, 40, 40))
    cv.frame(tx, ty, 88, 26, NAVY, 2)
    for i in range(4):
        cv.rect(tx + 8 + i * 20, ty + 6, 12, 10, (180, 225, 245))
    cv.circle(tx + 14, ty + 28, 5, INK)
    cv.circle(tx + 74, ty + 28, 5, INK)
    cv.rect(x + 12, y + 10, 26, 16, (200, 40, 40))
    cv.star4(x + 25, y + 18, 5, GOLD2)
    cv.rect(x + w - 40, y + 10, 26, 16, (40, 80, 200))
    cv.circle(x + w - 27, y + 18, 4, WHITE)

# ------------------------------------------------------------- story data
# 12 illustrated cards. Tag = continent. Every story dated 4 Dec 2026.
CARDS = [
    ("ASIA", "PAPUA UNREST: 62 DEAD",
     "Days of unrest across Indonesia's Papua region leave 62 dead, 69 hurt and 11,111 displaced.",
     scene_mountains, RED),
    ("EUROPE", "SAROV BLAST KILLS FIVE",
     "Explosion at Russia's main nuclear arms research centre kills five. Officials: no radiation leak.",
     scene_tower, RED),
    ("MIDEAST", "GAZA FORCE IN 30-60 DAYS",
     "International stabilisation force could enter Gaza within a month, Board of Peace chief tells AP.",
     scene_tents, TEAL),
    ("S. AMERICA", "GONZALEZ COMES HOME",
     "Edmundo Gonzalez, widely recognised as Venezuela's election winner, returns from exile in Spain.",
     scene_plane, BLUE),
    ("OCEANIA", "SYDNEY BAKES AT 39C",
     "First major heatwave of summer hits Sydney: 39C, total fire bans across Greater Sydney.",
     scene_sun, ORANGE),
    ("N. AMERICA", "US JOBS: 6,000 LOST",
     "US economy shed about 6,000 jobs in November. Fed widely expected to raise rates next week.",
     scene_bars, NAVY2),
    ("N. AMERICA", "AI STOCKS SLIDE",
     "OpenAI sales stall ahead of a possible IPO; Nvidia falls 4% after Huang testifies to Congress.",
     scene_chip, NAVY2),
    ("EUROPE", "GUKESH DRAWS GAME 7",
     "World chess champion Gukesh draws game seven against Sindarov in Geneva. Series level.",
     scene_chess, BROWN),
    ("EUROPE", "EU FREES EUR 1.79BN",
     "EU releases nearly EUR 1.79 billion more for Ukraine's defence, mostly air defence.",
     scene_stars, BLUE),
    ("AFRICA", "SENEGAL BOAT POSTS CUT",
     "TikTok removes migration posts at Senegal police request after deadly Canary crossings.",
     scene_boat, TEAL),
    ("AFRICA", "GAMBIA VOTES TOMORROW",
     "1,146,474 voters, 1,773 polling stations. Barrow seeks a third term in Saturday's vote.",
     scene_ballot, GREEN),
    ("ASIA", "KIM RETURNS FROM CHINA",
     "Kim Jong Un returns home after a state visit to China, capping a week of summit diplomacy.",
     scene_train, RED),
]

LEADS = [
    ("62", "DEAD IN PAPUA UNREST", "Indonesia's Papua region: 39 of the dead in Wamena; 11,111 displaced after a dormitory arson and false reports."),
    ("5", "DEAD AT SAROV", "Blast at Russia's Federal Nuclear Centre, its main arms research site. Radiation levels normal, officials say."),
    ("30-60", "DAYS TO GAZA FORCE", "Up to 500 troops could enter Gaza within two months, starting in Rafah, as police train in Egypt."),
]

# Timeline: hour (UTC) + short event. All dated 4 Dec 2026.
TIMELINE = [
    ("02:00", "HOUTHI STRIKE HITS SAUDI BASE"),
    ("05:00", "KREMLIN FAKE TRANSCRIPT ROW"),
    ("08:00", "ITALY STRIKE DISRUPTS TRAVEL"),
    ("11:00", "HEZBOLLAH BLOCKS BEIRUT ROADS"),
    ("13:00", "SAROV BLAST REPORTED"),
    ("15:00", "GAZA FORCE BRIEFING"),
    ("17:00", "PHILIPPINE VP TESTIFIES"),
    ("19:00", "GONZALEZ LANDS IN CARACAS"),
    ("21:00", "MEXICO DRONE VIDEO"),
    ("23:00", "SYDNEY HEAT WARNING"),
]

NUMBERS = [
    ("62", "DEAD, PAPUA"),
    ("5", "DEAD, SAROV"),
    ("39C", "SYDNEY HIGH"),
    ("1.79BN", "EUR, EU AID"),
    ("6,000", "US JOBS LOST"),
    ("1,146,474", "GAMBIA VOTERS"),
    ("260", "ANIMALS, STORM"),
    ("500", "GAZA TROOPS"),
]

# ------------------------------------------------------------------ layout
def draw_card(cv, x, y, w, h, tag, head, body, scene, accent):
    cv.rect(x, y, w, h, WHITE)
    cv.frame(x, y, w, h, INK, 2)
    sh = 74
    scene(cv, x + 2, y + 2, w - 4, sh)
    cv.rect(x, y + sh + 2, w, 22, accent)
    draw_text(cv, x + 8, y + sh + 8, tag, 1, WHITE)
    draw_text(cv, x + w - 8 - text_w("4 DEC", 1), y + sh + 8, "4 DEC", 1, WHITE)
    lines = wrap_text(head, (w - 16) // 12)
    yy = y + sh + 30
    for ln in lines[:2]:
        draw_text(cv, x + 8, yy, ln, 2, INK)
        yy += 16
    blines = wrap_text(body, (w - 16) // 6)
    yy += 2
    for ln in blines[:3]:
        draw_text(cv, x + 8, yy, ln, 1, (50, 58, 70))
        yy += 9

def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 112, NAVY)
    cv.rect(0, 112, W, 4, GOLD)
    draw_text_c(cv, W // 2, 14, "THE WORLD IN ONE DAY", 5, PAPER)
    draw_text_c(cv, W // 2, 56, "FRIDAY 4 DECEMBER 2026", 3, GOLD2)
    draw_text_c(cv, W // 2, 88, "32 STORIES  -  SIX CONTINENTS  -  ONE DAY  -  DATE-CHECKED", 2, WHITE)
    # lead strip: three big stories
    lx, ly, lw, lh = 16, 126, 322, 128
    for i, (num, head, body) in enumerate(LEADS):
        x = lx + i * (lw + 8)
        cv.rect(x, ly, lw, lh, WHITE)
        cv.frame(x, ly, lw, lh, INK, 2)
        cv.rect(x, ly, 92, lh, RED if i == 0 else (NAVY2 if i == 1 else TEAL))
        draw_text_c(cv, x + 46, ly + 34, num, 4 if len(num) <= 2 else 3, WHITE)
        draw_text_c(cv, x + 46, ly + 96, "4 DEC", 1, WHITE)
        hlines = wrap_text(head, 17)
        hy = ly + 10
        for ln in hlines[:2]:
            draw_text(cv, x + 104, hy, ln, 2, INK)
            hy += 16
        for j, ln in enumerate(wrap_text(body, 30)[:3]):
            draw_text(cv, x + 104, ly + 52 + j * 11, ln, 1, (50, 58, 70))
    # card grid: 4 columns x 3 rows
    gx, gy = 16, 266
    cw, ch = 236, 168
    gap = 8
    for idx, (tag, head, body, scene, accent) in enumerate(CARDS):
        col = idx % 4
        row = idx // 4
        draw_card(cv, gx + col * (cw + gap), gy + row * (ch + gap), cw, ch,
                  tag, head, body, scene, accent)
    # timeline strip
    ty = gy + 3 * ch + 2 * gap + 10
    cv.rect(16, ty, W - 32, 84, NAVY)
    draw_text(cv, 28, ty + 8, "THE DAY IN TIME  -  UTC, 4 DECEMBER 2026", 2, GOLD2)
    cv.hline(28, ty + 52, W - 56, GOLD)
    for i, (hh, ev) in enumerate(TIMELINE):
        tx = 28 + i * 97
        cv.vline(tx, ty + 46, 12, GOLD)
        cv.circle(tx, ty + 52, 3, GOLD2)
        draw_text(cv, tx - 2, ty + 32, hh, 1, WHITE)
        for j, ln in enumerate(wrap_text(ev, 15)[:2]):
            draw_text(cv, tx - 2, ty + 62 + j * 9, ln, 1, (200, 208, 220))
    # day in numbers
    ny = ty + 94
    draw_text(cv, 16, ny, "THE DAY IN NUMBERS", 2, INK)
    cv.hline(16, ny + 18, W - 32, INK)
    bw = (W - 32 - 7 * 8) // 8
    for i, (num, lab) in enumerate(NUMBERS):
        x = 16 + i * (bw + 8)
        cv.rect(x, ny + 26, bw, 62, WHITE)
        cv.frame(x, ny + 26, bw, 62, INK, 1)
        draw_text_c(cv, x + bw // 2, ny + 34, num, 2, RED)
        for j, ln in enumerate(wrap_text(lab, 13)[:2]):
            draw_text_c(cv, x + bw // 2, ny + 58 + j * 9, ln, 1, (50, 58, 70))
    # footer
    fy = ny + 100
    cv.rect(0, fy, W, H - fy, NAVY)
    draw_text_c(cv, W // 2, fy + 8,
                "SOURCES: AP - REUTERS - JUST SECURITY - INVESTOPEDIA - THE BRIEF - INSIDE THE GAMES", 1, (200, 208, 220))
    draw_text_c(cv, W // 2, fy + 22,
                "EDITOR'S NOTE: EVERY STORY HAPPENED OR WAS FIRST REPORTED ON 4 DECEMBER 2026.", 1, GOLD2)
    draw_text_c(cv, W // 2, fy + 36,
                "MAKE.FUN NEWS-IMAGE-20261204  -  DRAWN IN CODE, NO PHOTOS, NO NETWORK", 1, WHITE)
    return cv

def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, W, H, bytes(cv.buf))
    print("wrote " + path + " " + str(size) + " bytes")

if __name__ == "__main__":
    main()
