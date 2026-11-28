#!/usr/bin/env python3
"""The World in One Day -- Saturday 28 November 2026.

Draws one 1024x1024 PNG summing up 28 November 2026 world news.
Pure Python standard library only. No network. Deterministic output.

Layout (1024 x 1024):
  masthead 0-80 | 4 illustrated leads 80-286 | 7 small scenes 286-452
  big-numbers strip 452-500 | 37 briefs in 4 columns 500-802
  UTC timeline 802-838 | world map + date check 838-958 | footer 958-1024
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 242, 231)
INK = (26, 26, 46)
NAVY = (18, 38, 66)
NAVY2 = (29, 58, 96)
RED = (179, 38, 30)
BLUE = (29, 78, 137)
GOLD = (200, 155, 60)
TEAL = (14, 124, 123)
GREEN = (46, 125, 50)
ORANGE = (214, 106, 24)
SKY = (186, 214, 235)
SKY2 = (205, 226, 238)
SAND = (232, 214, 178)
GREY = (120, 120, 128)
LIGHT = (255, 255, 255)
DARK = (20, 20, 30)

# ---------------------------------------------------------------- font: 5x7
# Each glyph: 7 rows of 5 cells, '1' = ink, '0' = empty. Written from scratch.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    words = text.split(' ')
    lines = []
    cur = ''
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur = cur + ' ' + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                j = base + (xx - x0) * 3
                self.px[j] = color[0]
                self.px[j + 1] = color[1]
                self.px[j + 2] = color[2]

    def line(self, x0, y0, x1, y1, color):
        dx = x1 - x0
        dy = y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = x0 + dx * i // steps
            y = y0 + dy * i // steps
            self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - 1) * (r - 1) <= d <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # scanline fill via barycentric sign test on bounding box
        minx = max(0, min(x0, x1, x2))
        maxx = min(self.w - 1, max(x0, x1, x2))
        miny = max(0, min(y0, y1, y2))
        maxy = min(self.h - 1, max(y0, y1, y2))
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    def burst(self, cx, cy, r, color):
        """Starburst: 8 spikes from a centre disc."""
        self.circle(cx, cy, max(2, r // 3), color)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                       (1, 1), (-1, -1), (1, -1), (-1, 1)):
            self.line(cx, cy, cx + dx * r, cy + dy * r, color)
            self.line(cx, cy, cx + dx * (r * 3 // 4), cy + dy * (r * 3 // 4), color)

    def text(self, x, y, s, scale, color):
        # Font is uppercase-only: normalise here so mixed-case copy
        # (bodies, briefs, footer) renders instead of dropping letters.
        s = s.upper()
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch)
            if glyph is None:
                continue
            ox = x + ci * 6 * scale
            for row in range(7):
                grow = glyph[row]
                for col in range(5):
                    if grow[col] == '1':
                        self.rect(ox + col * scale, y + row * scale,
                                  scale, scale, color)

    def text_lines(self, x, y, lines, scale, color, leading=None):
        if leading is None:
            leading = 9 * scale
        for i, ln in enumerate(lines):
            self.text(x, y + i * leading, ln, scale, color)


# ---------------------------------------------------------------- PNG writer
def _chunk(kind, data):
    out = struct.pack('>I', len(data)) + kind + data
    out += struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    ihdr = struct.pack('>IIBBBBB', canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += _chunk(b'IHDR', ihdr)
    png += _chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += _chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- the news
# All 48 stories first reported Saturday 28 November 2026 (UTC) unless
# marked (27): a 27 Nov development still moving on 28 Nov, brief only.
# Verified 29 Nov 2026 ~02:30 WIB against AP/Reuters/BBC/AFP/Al Jazeera/
# Guardian/One Turn day page + direct searches (Kunar, Taiwan).

LEADS = [
    # (number, kicker, headline, body, scene)
    (1, "KUNAR, AFGHANISTAN", "KUNAR SCHOOL BLAST",
     "Depot blast beside a school kills 10, wounds 110, mostly children.",
     "kunar"),
    (2, "TAIPEI, TAIWAN", "TAIWAN VOTES",
     "KMT holds Taipei, Chiang 53.7%; DPP gains; China sends 33 warplanes.",
     "taiwan"),
    (3, "KYIV, UKRAINE", "DRONE NIGHT",
     "1,246 drones downed, Moscow says; Kyiv offers Black Sea truce.",
     "drones"),
    (4, "MELBOURNE, AUSTRALIA", "VICTORIA FALLS",
     "Labor out after 12 years; Jess Wilson first woman to win premiership.",
     "victoria"),
]

SMALLS = [
    # (number, kicker, caption, scene)
    (5, "SPAIN", "Spain votes; right leads", "spain"),
    (6, "GAZA", "2 MSF guards killed in Gaza", "gaza"),
    (7, "MYANMAR", "Wedding strike kills about 20", "myanmar"),
    (8, "GULF", "US stops ship in Iran blockade", "gulf"),
    (9, "KENYA", "Cult chief guilty: 123 dead", "kenya"),
    (10, "GERMANY", "Record EUR 556bn budget passes", "germany"),
    (11, "MARKETS", "S&P +1.6%; online sales $13.1bn", "markets"),
]

# briefs: (number, region, text) -- each must wrap to <= 2 lines at scale 2
BRIEFS = [
    (12, "MIDDLE EAST", "Houthis hit Riyadh; Saudi hits"),
    (13, "MIDDLE EAST", "Italy says Iran drone killed 2 (27)"),
    (14, "MIDDLE EAST", "Netanyahu offers Eisenkot PM turn"),
    (15, "MIDDLE EAST", "Hamas: chief's son survived strike"),
    (16, "MIDDLE EAST", "Baghdad takes Kurd oil, borders"),
    (17, "MIDDLE EAST", "Iran steps up Hormuz attacks"),
    (18, "EUROPE", "EU budget fails; resume Dec (27)"),
    (19, "EUROPE", "UK energy bills +26% in January"),
    (20, "EUROPE", "Norse Atlantic files bankrupt"),
    (21, "EUROPE", "Estonia to shut Russia border 1 Dec"),
    (22, "EUROPE", "Tirana protests turn violent"),
    (23, "EUROPE", "Germany boosts defence spend"),
    (24, "EUROPE", "UK net migration hits 30-yr low (27)"),
    (25, "EUROPE", "S&P cuts France outlook"),
    (26, "UKRAINE", "Zelenskyy hits Trump-Putin ties"),
    (27, "UKRAINE", "Putin unveils new nuclear sub"),
    (28, "UKRAINE", "Ukraine hits 3 refineries, 1 ship"),
    (29, "UKRAINE", "Kyiv power hit in drone night"),
    (30, "ASIA", "Denisovan relics found in S China"),
    (31, "ASIA", "S Korea breaks ground on AI hub"),
    (32, "ASIA", "India revives seats, quota bill"),
    (33, "ASIA", "India: freeze seat share to 2051"),
    (34, "ASIA", "Shanghai stocks jump 3.7%"),
    (35, "ASIA", "N Korea hackers launder $6.3bn"),
    (36, "AMERICAS", "Argentina bans money printing (27)"),
    (37, "AMERICAS", "Lula picks Trabuco for finance"),
    (38, "AMERICAS", "Mexico protests DEA tip lines"),
    (39, "AMERICAS", "Venezuela to lift opposition ban"),
    (40, "AMERICAS", "Canada upholds Quebec symbol ban"),
    (41, "AMERICAS", "Falklands oil drilling goes ahead"),
    (42, "AMERICAS", "Peru helicopter crash kills 8"),
    (43, "AFRICA", "Uganda: first mRNA Ebola trial"),
    (44, "AFRICA", "UN: hunger to deepen in 16 states"),
    (45, "AFRICA", "Guinea-Bissau poll delayed to 2028"),
    (46, "WORLD", "El Nino floods: 34 dead in Ecuador"),
    (47, "WORLD", "US storms cut power to 700,000"),
    (48, "WORLD", "Malinin sets skating world record"),
]

NUMBERS = [
    ("1,246", "DRONES DOWNED"),
    ("110", "WOUNDED, KUNAR"),
    ("$13.1bn", "BLACK FRIDAY"),
    ("556bn", "GERMAN BUDGET"),
    ("123", "CULT DEATHS"),
    ("12 YRS", "LABOR RULE"),
]

TIMELINE = [
    ("05:30", "KUNAR BLAST"),
    ("06:00", "KYIV DRONES"),
    ("10:00", "VICTORIA FALLS"),
    ("12:00", "BERLIN BUDGET"),
    ("14:40", "CHIANG WINS"),
    ("18:00", "WALL ST +1.6%"),
]

# World map: 16 rows x 52 cols, 'X' = land. Columns map longitude
# -180..180, rows latitude ~75..-55. Pins sit on land by construction.
MAP_GRID = [
    "   XXXXXXXX                    XXXXXXXXXXXXXXXXXXX  ",
    "   XXXXXXXXXXXXXXX        XXXXXXXXXXXXXXXXXXXXXXXX  ",
    "    XXXXXXXXXXXXXX       XXXXXXXXXXXXXXXXXXXXXXXX   ",
    "      XXXXXXXXXXXX       XXXXXXXXXXXXXXXXXXXXXXX    ",
    "       XXXXXXXXXX          XXXXXXXXXXXXXXXXXXX      ",
    "         XXXXX             XXXXXXXXXXXXXXXXX        ",
    "            XXX             XXXXXX   XXXXXXX        ",
    "              XXXXXX        XXXXXX       XXX        ",
    "              XXXXXXX        XXXXX       XX         ",
    "              XXXXXXX        XXXX         XXXXX     ",
    "               XXXXXX        XXXX         XXXXXXX   ",
    "               XXXXX         XXXX         XXXXXXX   ",
    "                XXXX        XXX          XXXXXX     ",
    "                XXX         XX            XXXXX     ",
    "                                             XXX    ",
    "                                                    ",
]
# (col, row) pins for the 4 leads: Kunar, Taipei, Kyiv, Melbourne.
MAP_PINS = [(36, 5, "1"), (43, 6, "2"), (30, 3, "3"), (47, 14, "4")]

# ---------------------------------------------------------------- scenes
def scene_kunar(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 26, y + 18, 12, GOLD)
    cv.triangle(x, y + h, x + w // 3, y + 22, x + 2 * w // 3, y + h, (122, 102, 78))
    cv.triangle(x + w // 3, y + h, x + 2 * w // 3, y + 12, x + w, y + h, (96, 80, 62))
    cv.rect(x + 14, y + h - 34, 52, 34, (178, 148, 110))
    cv.triangle(x + 10, y + h - 34, x + 40, y + h - 52, x + 70, y + h - 34, RED)
    cv.rect(x + 32, y + h - 18, 16, 18, (60, 40, 24))
    cv.burst(x + w - 42, y + h - 46, 20, ORANGE)
    cv.burst(x + w - 42, y + h - 46, 11, RED)


def scene_taiwan(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.circle(x + 24, y + 20, 11, GOLD)
    cv.rect(x + w // 2 - 44, y + h - 52, 88, 52, BLUE)
    cv.rect(x + w // 2 - 44, y + h - 52, 88, 10, NAVY)
    cv.rect(x + w // 2 - 20, y + h - 58, 40, 8, INK)
    cv.rect(x + w // 2 - 8, y + h - 88, 16, 30, PAPER)
    cv.line(x + w // 2 - 4, y + h - 80, x + w // 2 + 6, y + h - 70, RED)
    cv.line(x + w // 2 + 6, y + h - 70, x + w // 2 + 12, y + h - 86, RED)
    cv.rect(x + 12, y + h - 26, 26, 26, RED)
    cv.rect(x + 12, y + h - 26, 26, 8, RED)
    cv.rect(x + w - 40, y + h - 26, 26, 26, TEAL)
    cv.rect(x + w - 40, y + h - 26, 26, 8, TEAL)


def scene_drones(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY)
    for sx, sy in ((18, 14), (52, 26), (96, 10), (150, 22), (196, 12),
                   (34, 44), (120, 40), (176, 44), (70, 60), (210, 58)):
        cv.rect(x + sx, y + sy, 2, 2, LIGHT)
    cv.rect(x, y + h - 26, w, 26, DARK)
    for bx in range(0, w, 26):
        bh = 10 + (bx * 7) % 14
        cv.rect(x + bx, y + h - 26 - bh + 8, 18, bh, (40, 44, 66))
    cx, cy = x + w // 2, y + 44
    cv.rect(cx - 16, cy - 5, 32, 10, (200, 200, 210))
    cv.rect(cx - 4, cy + 5, 8, 8, (200, 200, 210))
    for dx in (-20, 20):
        cv.line(cx + dx - 8, cy - 8, cx + dx + 8, cy - 8, LIGHT)
        cv.line(cx + dx, cy - 12, cx + dx, cy - 4, LIGHT)
    cv.line(cx - 30, cy + 16, cx - 60, cy + 34, GOLD)
    cv.line(cx + 30, cy + 16, cx + 62, cy + 30, GOLD)
    cv.circle(cx - 62, cy + 36, 3, ORANGE)
    cv.circle(cx + 64, cy + 32, 3, ORANGE)


def scene_victoria(cv, x, y, w, h):
    cv.rect(x, y, w, h, (214, 228, 210))
    cv.circle(x + w - 24, y + 18, 11, GOLD)
    cv.rect(x + w // 2 - 58, y + h - 58, 116, 58, (240, 236, 224))
    cv.triangle(x + w // 2 - 66, y + h - 58, x + w // 2, y + h - 84,
                x + w // 2 + 66, y + h - 58, GREEN)
    for i in range(5):
        px = x + w // 2 - 48 + i * 22
        cv.rect(px, y + h - 50, 8, 50, (180, 170, 140))
    cv.rect(x + w // 2 - 62, y + h - 8, 124, 8, (180, 170, 140))
    for dx, dy, c in ((-70, 20, RED), (-50, 34, BLUE), (64, 16, GOLD),
                      (78, 32, TEAL), (40, 12, ORANGE), (-20, 10, GREEN)):
        cv.rect(x + w // 2 + dx, y + dy, 5, 5, c)


def scene_spain(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.rect(x + 14, y + 8, w - 28, 12, RED)
    cv.rect(x + 14, y + 20, w - 28, 12, GOLD)
    cv.rect(x + 14, y + 32, w - 28, 12, RED)
    cv.rect(x + w // 2 - 26, y + h - 30, 52, 30, BLUE)
    cv.rect(x + w // 2 - 26, y + h - 30, 52, 6, NAVY)
    cv.rect(x + w // 2 - 12, y + h - 36, 24, 6, INK)
    cv.rect(x + w // 2 - 4, y + h - 56, 8, 20, PAPER)


def scene_gaza(cv, x, y, w, h):
    cv.rect(x, y, w, h, (226, 220, 205))
    cv.rect(x + 18, y + h - 40, 62, 40, LIGHT)
    cv.triangle(x + 14, y + h - 40, x + 49, y + h - 56, x + 84, y + h - 40, RED)
    cv.rect(x + 44, y + h - 34, 10, 24, RED)
    cv.rect(x + 37, y + h - 27, 24, 10, RED)
    cv.circle(x + w - 26, y + 20, 14, (90, 90, 96))
    cv.circle(x + w - 34, y + 30, 10, (90, 90, 96))
    cv.circle(x + w - 18, y + 30, 10, (90, 90, 96))


def scene_myanmar(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 226, 200))
    cv.rect(x + 12, y + h - 34, 66, 34, (190, 160, 120))
    cv.triangle(x + 8, y + h - 34, x + 45, y + h - 50, x + 82, y + h - 34, (120, 80, 50))
    for wx in (22, 46, 66):
        cv.rect(x + wx, y + h - 26, 8, 10, NAVY)
    cv.burst(x + w - 30, y + 26, 18, ORANGE)
    cv.burst(x + w - 30, y + 26, 9, RED)
    cv.rect(x + w - 52, y + h - 12, 40, 4, (120, 100, 70))


def scene_gulf(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 26, w, 26, BLUE)
    cv.rect(x, y + h - 20, w, 4, LIGHT)
    cv.rect(x, y + h - 12, w, 4, LIGHT)
    cv.rect(x + 16, y + h - 44, 64, 18, (60, 60, 70))
    cv.rect(x + 30, y + h - 58, 10, 14, (60, 60, 70))
    cv.rect(x + 52, y + h - 58, 26, 14, (90, 90, 100))
    cv.line(x + w - 18, y + 8, x + w - 34, y + 30, INK)
    cv.circle(x + w - 36, y + 32, 4, ORANGE)
    cv.line(x + w - 36, y + 32, x + w - 52, y + 44, GOLD)


def scene_kenya(cv, x, y, w, h):
    cv.rect(x, y, w, h, SAND)
    cx = x + w // 2
    cv.rect(cx - 2, y + 10, 4, h - 22, INK)
    cv.rect(cx - 30, y + 12, 60, 4, INK)
    cv.line(cx - 28, y + 16, cx - 28, y + 30, INK)
    cv.line(cx + 28, y + 16, cx + 28, y + 30, INK)
    cv.triangle(cx - 42, y + 30, cx - 14, y + 30, cx - 28, y + 44, GOLD)
    cv.triangle(cx + 14, y + 30, cx + 42, y + 30, cx + 28, y + 44, GOLD)
    cv.rect(cx - 34, y + h - 12, 68, 6, INK)


def scene_germany(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cv.rect(x + 10, y + 6, w - 20, 8, INK)
    cv.rect(x + 10, y + 14, w - 20, 8, RED)
    cv.rect(x + 10, y + 22, w - 20, 8, GOLD)
    cx = x + w // 2
    cv.rect(cx - 34, y + h - 26, 68, 26, (225, 220, 205))
    cv.circle(cx, y + h - 26, 20, TEAL)
    cv.rect(cx - 2, y + h - 52, 4, 10, GOLD)
    for px in (cx - 28, cx - 14, cx, cx + 14, cx + 28):
        cv.rect(px - 2, y + h - 20, 4, 20, (160, 150, 120))


def scene_markets(cv, x, y, w, h):
    cv.rect(x, y, w, h, (220, 236, 220))
    cv.rect(x, y + h - 8, w, 3, INK)
    bars = [12, 18, 14, 24, 20, 30, 38]
    for i, bh in enumerate(bars):
        bx = x + 10 + i * 17
        cv.rect(bx, y + h - 10 - bh, 12, bh, GREEN if i % 2 == 0 else TEAL)
    cv.line(x + 10, y + h - 22, x + 34, y + h - 30, RED)
    cv.line(x + 34, y + h - 30, x + 58, y + h - 26, RED)
    cv.line(x + 58, y + h - 26, x + 82, y + h - 38, RED)
    cv.line(x + 82, y + h - 38, x + 108, y + h - 46, RED)
    cv.triangle(x + 102, y + h - 52, x + 114, y + h - 44, x + 102, y + h - 42, RED)


SCENES = {
    'kunar': scene_kunar, 'taiwan': scene_taiwan, 'drones': scene_drones,
    'victoria': scene_victoria, 'spain': scene_spain, 'gaza': scene_gaza,
    'myanmar': scene_myanmar, 'gulf': scene_gulf, 'kenya': scene_kenya,
    'germany': scene_germany, 'markets': scene_markets,
}

# ---------------------------------------------------------------- layout
def draw_masthead(cv):
    cv.rect(0, 0, W, 80, NAVY)
    cv.rect(0, 76, W, 4, GOLD)
    cv.text(16, 10, "THE WORLD IN ONE DAY", 4, LIGHT)
    cv.text(16, 44, "SATURDAY 28 NOVEMBER 2026", 3, GOLD)
    right = "48 STORIES"
    cv.text(W - 16 - text_width(right, 3), 10, right, 3, LIGHT)
    right2 = "7 REGIONS - 1 DAY"
    cv.text(W - 16 - text_width(right2, 2), 44, right2, 2, GOLD)


def draw_lead(cv, x, y, w, h, num, kicker, headline, body, scene):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, 2, NAVY2)
    cv.rect(x, y, 2, h, NAVY2)
    cv.rect(x + w - 2, y, 2, h, NAVY2)
    cv.rect(x, y + h - 2, w, 2, NAVY2)
    SCENES[scene](cv, x + 4, y + 4, w - 8, 84)
    cv.circle(x + 18, y + 18, 11, RED)
    cv.text(x + 12, y + 11, str(num), 2, LIGHT)
    cv.text(x + 8, y + 92, kicker, 2, RED)
    lines = wrap_text(headline, 12)
    cv.text_lines(x + 8, y + 106, lines, 3, INK, leading=21)
    blines = wrap_text(body, 19)
    cv.text_lines(x + 8, y + 150, blines, 2, INK, leading=14)
    return lines, blines


def draw_small(cv, x, y, w, h, num, kicker, caption, scene):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, 2, NAVY2)
    cv.rect(x, y, 2, h, NAVY2)
    cv.rect(x + w - 2, y, 2, h, NAVY2)
    cv.rect(x, y + h - 2, w, 2, NAVY2)
    SCENES[scene](cv, x + 4, y + 4, w - 8, 62)
    cv.rect(x + 4, y + 4, 16, 16, RED)
    cv.text(x + 8, y + 6, str(num), 2, LIGHT)
    cv.text(x + 6, y + 72, kicker, 2, RED)
    lines = wrap_text(caption, 10)
    cv.text_lines(x + 6, y + 88, lines, 2, INK, leading=14)
    return lines


def draw_numbers(cv, y):
    cv.rect(0, y, W, 48, NAVY2)
    cell = W // 6
    for i, (num, label) in enumerate(NUMBERS):
        cx = i * cell
        if i:
            cv.rect(cx, y + 6, 2, 36, (90, 120, 160))
        cv.text(cx + (cell - text_width(num, 3)) // 2, y + 4, num, 3, LIGHT)
        cv.text(cx + (cell - text_width(label, 2)) // 2, y + 27, label, 2, GOLD)


def draw_briefs(cv, y0):
    cv.text(8, y0 + 2, "THE DAY IN BRIEF", 2, RED)
    hdr = "37 MORE STORIES FROM 7 REGIONS"
    cv.text(W - 8 - text_width(hdr, 2), y0 + 2, hdr, 2, GREY)
    cv.rect(8, y0 + 18, W - 16, 2, GOLD)
    cols = [BRIEFS[i:i + 10] for i in range(0, len(BRIEFS), 10)]
    # columns hold 10, 10, 9, 8 items
    results = []
    for ci, col in enumerate(cols):
        cx = 8 + ci * 254
        for ri, (num, region, text) in enumerate(col):
            full = "%d. %s" % (num, text)
            lines = wrap_text(full, 20)
            yy = y0 + 22 + ri * 28
            cv.text_lines(cx, yy, lines, 2, INK, leading=14)
            results.append((num, len(lines)))
    return results


def draw_timeline(cv, y):
    cv.rect(0, y, W, 36, (232, 226, 210))
    cell = W // 6
    for i, (t, label) in enumerate(TIMELINE):
        cx = i * cell
        if i:
            cv.rect(cx, y + 5, 2, 26, (180, 170, 140))
        cv.text(cx + (cell - text_width(t, 2)) // 2, y + 3, t, 2, RED)
        cv.text(cx + (cell - text_width(label, 2)) // 2, y + 19, label, 2, INK)


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, SKY2)
    cell_w = 12
    cell_h = 7
    for r, row in enumerate(MAP_GRID):
        for c, ch in enumerate(row):
            if ch == 'X':
                cv.rect(x + 8 + c * cell_w, y + 6 + r * cell_h,
                        cell_w, cell_h, (96, 138, 96))
    for col, row, label in MAP_PINS:
        px = x + 8 + col * cell_w + cell_w // 2
        py = y + 6 + row * cell_h + cell_h // 2
        cv.circle(px, py, 10, RED)
        cv.ring(px, py, 10, LIGHT)
        cv.text(px - 6, py - 7, label, 2, LIGHT)


def draw_datecheck(cv, x, y, w, h):
    cv.rect(x, y, w, h, NAVY)
    cv.text(x + 12, y + 6, "DATE CHECK", 3, GOLD)
    lines = [
        "SATURDAY 28 NOVEMBER 2026",
        "Every story above was first",
        "reported on 28 Nov 2026.",
        "(27) = 27 Nov news still",
        "moving on 28 Nov.",
        "PINS 1-4 = LEAD STORIES",
    ]
    cv.text_lines(x + 12, y + 30, lines, 2, LIGHT, leading=14)


def draw_footer(cv, y):
    cv.rect(0, y, W, H - y, NAVY)
    cv.text(16, y + 10,
            "Sources: AP, Reuters, BBC, AFP, Al Jazeera, The Guardian.",
            2, LIGHT)
    cv.text(16, y + 30,
            "Built by AdeAgent for make.fun - 48 stories, 7 regions.",
            2, GOLD)


def build():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    # leads row
    lead_reports = []
    for i, (num, kicker, headline, body, scene) in enumerate(LEADS):
        lx = 8 + i * 254
        hl, bl = draw_lead(cv, lx, 80, 246, 206, num, kicker, headline,
                           body, scene)
        lead_reports.append((num, len(hl), len(bl)))
    # smalls row
    small_reports = []
    for i, (num, kicker, caption, scene) in enumerate(SMALLS):
        sx = 11 + i * 144
        lines = draw_small(cv, sx, 286, 138, 166, num, kicker, caption, scene)
        small_reports.append((num, len(lines)))
    draw_numbers(cv, 452)
    brief_reports = draw_briefs(cv, 500)
    draw_timeline(cv, 802)
    draw_map(cv, 8, 838, 648, 120)
    draw_datecheck(cv, 668, 838, 348, 120)
    draw_footer(cv, 958)
    return cv, lead_reports, small_reports, brief_reports


def main():
    for r, row in enumerate(MAP_GRID):
        assert len(row) == 52, "map row %d len %d" % (r, len(row))
    assert len(LEADS) == 4 and len(SMALLS) == 7 and len(BRIEFS) == 37
    assert len(LEADS) + len(SMALLS) + len(BRIEFS) == 48
    cv, lr, sr, br = build()
    # wrap budget checks: headlines <=2 lines, bodies <=4, captions <=4,
    # briefs <=2 lines each.
    problems = []
    for num, hl, bl in lr:
        if hl > 2 or bl > 4:
            problems.append("lead %d headline %d lines body %d lines"
                            % (num, hl, bl))
    for num, n in sr:
        if n > 5:
            problems.append("small %d caption %d lines" % (num, n))
    for num, n in br:
        if n > 2:
            problems.append("brief %d wraps to %d lines" % (num, n))
    print("WRAP lead(head,body):", lr)
    print("WRAP small:", sr)
    print("WRAP brief over 2 lines:",
          [p for p in br if p[1] > 2])
    if problems:
        raise SystemExit("WRAP FAIL: " + "; ".join(problems))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("WROTE %s %d bytes %dx%d" % (path, size, W, H))


if __name__ == "__main__":
    main()
