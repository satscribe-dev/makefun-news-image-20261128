#!/usr/bin/env python3
"""The World in One Day - Saturday 28 November 2026.

Entry for make.fun news-image-20261128. A self-contained Python program
(standard library only) that renders one deterministic image summing up the
day's world news and writes it to /output/entry.png.

No network, no clock, no randomness, no model calls. All news is baked in
as data/news.json next to this file. Running it twice writes identical bytes.
"""
import json
import os
import struct
import sys
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
NAVY = (20, 50, 79)
RED = (176, 42, 32)
BLUE = (43, 94, 140)
TAN = (232, 220, 192)
OCEAN = (214, 228, 236)
GREY = (107, 107, 107)
GOLD = (200, 162, 75)
WHITE = (255, 255, 255)
LIGHT = (238, 232, 214)

# 5x7 bitmap font. Each glyph is 7 rows of 5 bits (MSB = leftmost pixel).
FONT = {
    "A": [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "B": [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    "C": [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    "D": [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    "E": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    "F": [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    "G": [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    "H": [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    "I": [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "J": [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    "K": [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    "L": [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    "M": [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    "N": [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    "O": [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "P": [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    "Q": [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    "R": [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    "S": [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    "T": [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    "U": [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    "V": [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    "W": [0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A],
    "X": [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    "Y": [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    "Z": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    "0": [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    "1": [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    "2": [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    "3": [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    "4": [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    "5": [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    "6": [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    "7": [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    "8": [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    "9": [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    " ": [0, 0, 0, 0, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 0x0C, 0x0C],
    ",": [0, 0, 0, 0, 0x0C, 0x04, 0x08],
    ":": [0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0],
    ";": [0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08],
    "!": [0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04],
    "?": [0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04],
    "'": [0x04, 0x04, 0x08, 0, 0, 0, 0],
    '"': [0x0A, 0x0A, 0, 0, 0, 0, 0],
    "-": [0, 0, 0, 0x0E, 0, 0, 0],
    "(": [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ")": [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    "/": [0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10],
    "&": [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    "%": [0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13],
    "$": [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    "+": [0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0],
    "=": [0, 0, 0x1F, 0, 0x1F, 0, 0],
    "_": [0, 0, 0, 0, 0, 0, 0x1F],
    "#": [0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A],
    "*": [0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0],
    "[": [0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E],
    "]": [0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E],
    "<": [0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02],
    ">": [0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08],
    "@": [0x0E, 0x11, 0x17, 0x15, 0x16, 0x10, 0x0E],
    "|": [0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - 1) * (r - 1) <= d2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def text(self, x, y, s, c, scale=1):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits & (1 << (4 - col)):
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx - x

    def text_w(self, s, scale=1):
        return len(s) * 6 * scale - scale

    def wrap(self, s, max_w, scale):
        words = s.split(" ")
        lines = []
        cur = ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack(">I", len(data)) + typ + data
        out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---- world map: rough continent outlines in (lon, lat) ----
N_AMERICA = [(-168, 66), (-150, 70), (-130, 71), (-110, 72), (-95, 80), (-85, 66),
             (-80, 73), (-65, 60), (-55, 47), (-60, 46), (-70, 42), (-75, 35),
             (-80, 25), (-83, 30), (-90, 21), (-95, 19), (-105, 22), (-115, 28),
             (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-168, 66)]
GREENLAND = [(-45, 60), (-32, 68), (-22, 70), (-25, 76), (-40, 80), (-55, 80),
             (-58, 74), (-52, 70), (-45, 60)]
S_AMERICA = [(-78, 7), (-70, 11), (-60, 10), (-50, 5), (-40, 0), (-35, -6),
             (-38, -15), (-40, -22), (-48, -28), (-55, -35), (-62, -41),
             (-65, -45), (-68, -50), (-70, -54), (-73, -45), (-73, -30),
             (-75, -18), (-80, -5), (-81, 0), (-78, 7)]
EUROPE = [(-10, 36), (-9, 43), (-2, 48), (-1, 50), (3, 53), (7, 57), (10, 59),
          (18, 56), (21, 59), (25, 65), (30, 70), (40, 68), (45, 65), (42, 60),
          (40, 58), (35, 55), (30, 50), (28, 45), (23, 40), (20, 42), (15, 44),
          (10, 44), (7, 44), (3, 42), (-2, 37), (-10, 36)]
AFRICA = [(-17, 15), (-10, 30), (-5, 35), (0, 36), (10, 37), (20, 32), (30, 31),
          (35, 28), (40, 25), (43, 12), (48, 11), (51, 10), (48, 2), (40, -5),
          (38, -12), (35, -18), (32, -26), (28, -32), (20, -35), (16, -30),
          (12, -18), (10, -5), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 15)]
ASIA = [(30, 70), (40, 68), (50, 69), (60, 70), (70, 73), (85, 75), (100, 77),
        (115, 76), (130, 72), (145, 72), (160, 70), (170, 66), (178, 65),
        (170, 62), (162, 58), (158, 52), (150, 50), (142, 45), (140, 40),
        (135, 35), (130, 33), (127, 35), (126, 30), (122, 28), (120, 25),
        (115, 22), (110, 20), (108, 15), (105, 10), (103, 7), (100, 8),
        (98, 10), (95, 15), (92, 18), (90, 22), (88, 22), (85, 20), (80, 15),
        (78, 10), (76, 8), (74, 12), (72, 20), (68, 23), (65, 25), (62, 25),
        (58, 26), (55, 27), (52, 28), (50, 30), (48, 30), (46, 29), (44, 29),
        (42, 20), (40, 15), (39, 12), (43, 12), (40, 15), (38, 20), (36, 28),
        (34, 30), (30, 36), (28, 40), (27, 42), (30, 45), (32, 50), (35, 55),
        (38, 60), (35, 65), (30, 70)]
AUSTRALIA = [(113, -22), (114, -28), (115, -33), (118, -35), (124, -33),
             (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
             (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
             (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
             (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
             (114, -22), (113, -22)]
INDONESIA = [(95, 5), (98, 3), (100, 0), (102, -3), (105, -6), (108, -7),
             (112, -7), (115, -8), (118, -9), (120, -10), (122, -9), (125, -8),
             (128, -6), (130, -4), (132, -3), (135, -4), (138, -6), (140, -8),
             (138, -8), (135, -6), (130, -4), (125, -3), (120, -5), (115, -5),
             (110, -7), (105, -6), (100, -2), (96, 2), (95, 5)]
JAPAN = [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
         (141, 40), (142, 42), (143, 44), (141, 45), (140, 42), (139, 39),
         (137, 37), (135, 35), (133, 34), (131, 32), (130, 31)]
BRITAIN = [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
           (-3, 50), (-5, 50)]
CONTINENTS = [N_AMERICA, GREENLAND, S_AMERICA, EUROPE, AFRICA, ASIA,
              AUSTRALIA, INDONESIA, JAPAN, BRITAIN]

REGION_COLORS = {
    "MIDDLE EAST": (176, 42, 32),
    "AFRICA": (200, 130, 30),
    "SOUTH ASIA": (43, 94, 140),
    "EAST ASIA": (30, 120, 90),
    "SE ASIA": (120, 90, 160),
    "EUROPE": (20, 50, 79),
    "RUSSIA": (90, 90, 110),
    "AMERICAS": (40, 110, 130),
    "OCEANIA": (150, 100, 40),
    "GLOBAL": (107, 107, 107),
}


def draw_map(cv, x0, y0, w, h, stories):
    # Ocean + graticule.
    cv.rect(x0, y0, w, h, OCEAN)
    for lon in range(-150, 181, 30):
        gx = x0 + int((lon + 180) / 360.0 * w)
        cv.vline(gx, y0, h, (200, 214, 222))
    for lat in (-60, -30, 0, 30, 60):
        gy = y0 + int((72 - lat) / 130.0 * h)
        cv.hline(x0, gy, w, (200, 214, 222))
    # Land. Equirectangular, lon -180..180, lat 72..-58.
    def proj(lon, lat):
        return (x0 + int((lon + 180) / 360.0 * w),
                y0 + int((72 - lat) / 130.0 * h))
    for poly in CONTINENTS:
        cv.poly([proj(lon, lat) for lon, lat in poly], TAN)
    cv.rect(x0, y0, w, 2, NAVY)
    cv.rect(x0, y0 + h - 2, w, 2, NAVY)
    # Pins: small dots coloured by region, white ring; lead 6 numbered.
    for s in stories:
        px, py = proj(s["lon"], s["lat"])
        col = REGION_COLORS.get(s["region"], GREY)
        cv.disc(px, py, 4, WHITE)
        cv.disc(px, py, 3, col)
    for s in stories[:6]:
        px, py = proj(s["lon"], s["lat"])
        cv.disc(px, py, 7, WHITE)
        cv.disc(px, py, 6, RED)
        num = str(s["n"])
        tw = cv.text_w(num, 1)
        cv.text(px - tw // 2, py - 3, num, WHITE, 1)


def section_title(cv, x, y, label, w):
    cv.text(x, y, label, NAVY, 2)
    cv.hline(x, y + 22, w, RED, 3)


def draw_masthead(cv, data):
    cv.rect(0, 0, W, 96, NAVY)
    cv.text(16, 10, "THE WORLD IN ONE DAY", WHITE, 5)
    cv.text(16, 52, "SATURDAY 28 NOVEMBER 2026", GOLD, 2)
    right = "%d DATED STORIES - %d REGIONS" % (data["claim_stories"],
                                               data["claim_regions"])
    cv.text(W - 16 - cv.text_w(right, 2), 52, right, WHITE, 2)
    cv.hline(0, 96, W, RED, 4)
    cv.text(16, 106, "ONE DAY. THE WHOLE WORLD. EVERY STORY DATED.",
            GREY, 1)


def draw_lead(cv, lead):
    # Left: headline + detail. Right: drawn scene.
    cv.rect(16, 126, 600, 118, LIGHT)
    cv.text(28, 134, "LEAD STORY - KUNAR, AFGHANISTAN", RED, 2)
    lines = cv.wrap(lead["headline"], 576, 3)
    yy = 162
    for ln in lines:
        cv.text(28, yy, ln, INK, 3)
        yy += 24
    dlines = cv.wrap(lead["detail"], 576, 2)
    for ln in dlines:
        cv.text(28, yy, ln, GREY, 2)
        yy += 18
    # Scene: mountains, school block, blast burst (flat pictogram).
    sx, sy, sw, sh = 632, 126, 376, 118
    cv.rect(sx, sy, sw, sh, (214, 228, 236))
    cv.poly([(sx, sy + sh), (sx + 90, sy + 30), (sx + 180, sy + sh)], (120, 140, 160))
    cv.poly([(sx + 130, sy + sh), (sx + 250, sy + 45), (sx + 360, sy + sh)],
            (100, 125, 145))
    cv.rect(sx + 150, sy + 66, 90, 52, (240, 235, 220))
    cv.rect(sx + 150, sy + 66, 90, 8, RED)
    for wx in (162, 188, 214):
        cv.rect(sx + wx, sy + 82, 14, 14, NAVY)
    cx, cy = sx + 300, sy + 34
    for ang in range(0, 360, 30):
        import math
        r1, r2 = 12, 26
        a = math.radians(ang)
        x1 = cx + int(r1 * math.cos(a))
        y1 = cy + int(r1 * math.sin(a))
        x2 = cx + int(r2 * math.cos(a))
        y2 = cy + int(r2 * math.sin(a))
        cv.line(x1, y1, x2, y2, GOLD)
    cv.disc(cx, cy, 11, GOLD)
    cv.disc(cx, cy, 6, RED)
    cv.text(sx + 8, sy + sh - 18, "ASADABAD - SATURDAY MORNING", INK, 1)


def draw_figures(cv, x, y, w, figures):
    section_title(cv, x, y, "THE DAY IN FIGURES", w)
    bw = (w - 3 * 10) // 4
    for i, f in enumerate(figures):
        bx = x + i * (bw + 10)
        cv.rect(bx, y + 28, bw, 62, LIGHT)
        cv.rect(bx, y + 28, bw, 4, RED)
        big = f["big"]
        bs = 2 if cv.text_w(big, 2) <= bw - 12 else 1
        cv.text(bx + 8, y + 36, big, NAVY, bs)
        small = cv.wrap(f["small"], bw - 12, 1)
        yy = y + 36 + (14 if bs == 2 else 10) + 4
        # 4 lines: the old [:2] cap silently dropped words — incl. the
        # attribution word "CLAIMS" in figure 2 ("DRONES RUSSIA CLAIMS
        # DOWNED" wraps to 4 lines at 64px; [:3] still drops "DOWNED").
        # Small text starts 4px higher (see below) so line 4 stays
        # inside the 62px box (ends y+88, box bottom y+90).
        for ln in small[:4]:
            cv.text(bx + 8, yy, ln, INK, 1)
            yy += 9


def draw_timeline(cv, x, y, w, items):
    section_title(cv, x, y, "AS THE DAY UNFOLDED", w)
    cv.hline(x, y + 46, w, NAVY, 3)
    n = len(items)
    for i, it in enumerate(items):
        cx = x + int((i + 0.5) * w / n)
        cv.disc(cx, y + 46, 6, RED)
        cv.ring(cx, y + 46, 6, WHITE)
        cv.text(cx - cv.text_w(it["when"], 1) // 2, y + 28, it["when"], RED, 1)
        lines = cv.wrap(it["text"], w // n - 12, 1)
        yy = y + 58
        for ln in lines[:2]:
            cv.text(cx - cv.text_w(ln, 1) // 2, yy, ln, INK, 1)
            yy += 9


def draw_stories(cv, x, y, w, h, stories):
    cols = 3
    rows = (len(stories) + cols - 1) // cols
    cw = (w - (cols - 1) * 12) // cols
    ch = h // rows
    for idx, s in enumerate(stories):
        col = idx // rows
        row = idx % rows
        bx = x + col * (cw + 12)
        by = y + row * ch
        tag = s["region"]
        if s["date"] != "28 NOV":
            tag = tag + " - " + s["date"]
        col = REGION_COLORS.get(s["region"], GREY)
        cv.rect(bx, by, 4, ch - 6, col)
        cv.text(bx + 10, by, tag, col, 1)
        lines = cv.wrap(s["headline"], cw - 10, 2)
        yy = by + 9
        for ln in lines[:2]:
            cv.text(bx + 10, yy, ln, INK, 2)
            yy += 14
        cv.hline(bx, by + ch - 1, cw, (220, 214, 196), 1)


def render(data):
    cv = Canvas(W, H, PAPER)
    stories = data["stories"]
    lead = stories[0]
    rest = stories[1:]
    draw_masthead(cv, data)
    draw_lead(cv, lead)
    # Map row: map left, figures right.
    section_title(cv, 16, 252, "THE WORLD AT A GLANCE - 28 NOV 2026", 640)
    draw_map(cv, 16, 278, 640, 168, stories)
    cv.text(16, 450, "DOTS MARK ALL %d STORIES - RED NUMBERS ARE THE LEAD SIX"
            % len(stories), GREY, 1)
    draw_figures(cv, 672, 252, 336, data["figures"])
    cv.text(672, 348, "SOURCES: AP / REUTERS / UN / OFFICIAL", GREY, 1)
    cv.text(672, 362, "STATEMENTS. CLAIMS ARE ATTRIBUTED,", GREY, 1)
    cv.text(672, 376, "NOT ASSERTED AS FACT.", GREY, 1)
    cv.text(672, 396, "DATE CHECK: 28 NOV 2026 WAS A", INK, 1)
    cv.text(672, 410, "SATURDAY. ITEMS MARKED 26/27 NOV", INK, 1)
    cv.text(672, 424, "HAPPENED THEN AND WERE REPORTED", INK, 1)
    cv.text(672, 438, "ON 28 NOV.", INK, 1)
    cv.text(672, 458, "NO BRENT PRICE SHOWN: SOURCES", RED, 1)
    cv.text(672, 472, "DISAGREED ON IT.", RED, 1)
    draw_timeline(cv, 16, 470, 992, data["timeline"])
    draw_stories(cv, 16, 552, 992, 456, rest)
    cv.hline(16, 1012, 992, NAVY, 2)
    cv.text(16, 1016, "THE WORLD IN ONE DAY - SATURDAY 28 NOVEMBER 2026",
            GREY, 1)
    return cv


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "data", "news.json"), "r") as f:
        data = json.load(f)
    cv = render(data)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    n = write_png(cv, path)
    return path, n


if __name__ == "__main__":
    p, n = main()
    sys.stdout.write("wrote %s (%d bytes)\n" % (p, n))
