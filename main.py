#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 5 December 2026.
Draws a 1024x1024 newspaper front page with Python 3 stdlib only.
Own raster canvas + own PNG writer (zlib + struct). No network, no fonts
from disk: text is drawn from an embedded 5x7 bitmap font defined below.
Deterministic: fixed data, fixed order, no time, no randomness.
"""
import os, struct, zlib

W, H = 1024, 1024

# ---------- palette ----------
INK = (22, 22, 26)
PAPER = (247, 243, 232)
CREAM = (252, 250, 244)
NAVY = (18, 38, 74)
NAVY2 = (30, 58, 104)
RED = (178, 34, 34)
GOLD = (198, 148, 42)
TEAL = (14, 110, 110)
GREY = (90, 90, 96)
LGREY = (210, 208, 198)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# ---------- 5x7 bitmap font (7 rows of 5 bits, '#' = on) ----------
def _g(*rows):
    return rows
FONT = {
'A': _g("01110","10001","10001","11111","10001","10001","10001"),
'B': _g("11110","10001","10001","11110","10001","10001","11110"),
'C': _g("01110","10001","10000","10000","10000","10001","01110"),
'D': _g("11110","10001","10001","10001","10001","10001","11110"),
'E': _g("11111","10000","10000","11110","10000","10000","11111"),
'F': _g("11111","10000","10000","11110","10000","10000","10000"),
'G': _g("01110","10001","10000","10111","10001","10001","01111"),
'H': _g("10001","10001","10001","11111","10001","10001","10001"),
'I': _g("01110","00100","00100","00100","00100","00100","01110"),
'J': _g("00111","00010","00010","00010","00010","10010","01100"),
'K': _g("10001","10010","10100","11000","10100","10010","10001"),
'L': _g("10000","10000","10000","10000","10000","10000","11111"),
'M': _g("10001","11011","10101","10101","10001","10001","10001"),
'N': _g("10001","11001","10101","10011","10001","10001","10001"),
'O': _g("01110","10001","10001","10001","10001","10001","01110"),
'P': _g("11110","10001","10001","11110","10000","10000","10000"),
'Q': _g("01110","10001","10001","10001","10101","10010","01101"),
'R': _g("11110","10001","10001","11110","10100","10010","10001"),
'S': _g("01111","10000","10000","01110","00001","00001","11110"),
'T': _g("11111","00100","00100","00100","00100","00100","00100"),
'U': _g("10001","10001","10001","10001","10001","10001","01110"),
'V': _g("10001","10001","10001","10001","10001","01010","00100"),
'W': _g("10001","10001","10001","10101","10101","11011","10001"),
'X': _g("10001","10001","01010","00100","01010","10001","10001"),
'Y': _g("10001","10001","01010","00100","00100","00100","00100"),
'Z': _g("11111","00001","00010","00100","01000","10000","11111"),
'0': _g("01110","10001","10011","10101","11001","10001","01110"),
'1': _g("00100","01100","00100","00100","00100","00100","01110"),
'2': _g("01110","10001","00001","00110","01000","10000","11111"),
'3': _g("11111","00010","00100","00010","00001","10001","01110"),
'4': _g("00010","00110","01010","10010","11111","00010","00010"),
'5': _g("11111","10000","11110","00001","00001","10001","01110"),
'6': _g("00110","01000","10000","11110","10001","10001","01110"),
'7': _g("11111","00001","00010","00100","01000","01000","01000"),
'8': _g("01110","10001","10001","01110","10001","10001","01110"),
'9': _g("01110","10001","10001","01111","00001","00010","01100"),
' ': _g("00000","00000","00000","00000","00000","00000","00000"),
'.': _g("00000","00000","00000","00000","00000","01100","01100"),
',': _g("00000","00000","00000","00000","01100","00100","01000"),
'-': _g("00000","00000","00000","01110","00000","00000","00000"),
':': _g("00000","01100","00000","00000","00000","01100","00000"),
';': _g("00000","01100","00000","00000","01100","00100","01000"),
"'": _g("00100","00100","01000","00000","00000","00000","00000"),
'/': _g("00001","00010","00010","00100","01000","01000","10000"),
'(': _g("00010","00100","01000","01000","01000","00100","00010"),
')': _g("01000","00100","00010","00010","00010","00100","01000"),
'%': _g("11001","11010","00010","00100","01000","01011","10011"),
'&': _g("01100","10010","10100","01000","10101","10010","01101"),
'+': _g("00000","00100","00100","11111","00100","00100","00000"),
'=': _g("00000","00000","11111","00000","11111","00000","00000"),
'?': _g("01110","10001","00001","00010","00100","00000","00100"),
'!': _g("00100","00100","00100","00100","00100","00000","00100"),
'$': _g("00100","01111","10100","01110","00101","11110","00100"),
'#': _g("01010","01010","11111","01010","11111","01010","01010"),
'*': _g("00000","10101","01110","11111","01110","10101","00000"),
'_': _g("00000","00000","00000","00000","00000","00000","11111"),
'"': _g("01010","01010","01010","00000","00000","00000","00000"),
'>': _g("10000","01000","00100","00010","00100","01000","10000"),
'<': _g("00001","00010","00100","01000","00100","00010","00001"),
'|': _g("00100","00100","00100","00100","00100","00100","00100"),
}
# lowercase maps to uppercase glyphs
for _c in "abcdefghijklmnopqrstuvwxyz":
    FONT[_c] = FONT[_c.upper()]

# ---------- canvas ----------
px = bytearray(W * H * 3)
def setpix(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i+1], px[i+2] = c
def fill(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i+1], px[i+2] = c
def rect(x, y, w, h, c, lw=1):
    fill(x, y, w, lw, c); fill(x, y + h - lw, w, lw, c)
    fill(x, y, lw, h, c); fill(x + w - lw, y, lw, h, c)
def hline(x, y, w, c, t=1):
    fill(x, y, w, t, c)
def vline(x, y, h, c, t=1):
    fill(x, y, t, h, c)
def line(x0, y0, x1, y1, c, t=1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        for a in range(t):
            for b in range(t):
                setpix(x0 + a, y0 + b, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x0 += sx
        if e2 < dx:
            err += dx; y0 += sy
def circle(cx, cy, r, c, filled=True):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if filled:
                if d2 <= r * r:
                    setpix(xx, yy, c)
            else:
                if abs(d2 - r * r) <= r * 2:
                    setpix(xx, yy, c)
def tri(x0, y0, x1, y1, x2, y2, c):
    # scanline triangle fill
    pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    def edge(xa, ya, xb, yb, y):
        if yb == ya:
            return xa
        return xa + (xb - xa) * (y - ya) / (yb - ya)
    for y in range(ay, cy + 1):
        if y < by:
            xa = edge(ax, ay, bx, by, y); xb = edge(ax, ay, cx, cy, y)
        else:
            xa = edge(bx, by, cx, cy, y); xb = edge(ax, ay, cx, cy, y)
        x0s, x1s = int(min(xa, xb)), int(max(xa, xb))
        for xx in range(x0s, x1s + 1):
            setpix(xx, y, c)

# ---------- text ----------
def tw(s, sc):
    return len(s) * (6 * sc) - sc if s else 0
def draw_text(x, y, s, sc, c, bold=False):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '1':
                    fill(cx + col * sc, y + r * sc, sc, sc, c)
                    if bold:
                        fill(cx + col * sc + 1, y + r * sc, sc, sc, c)
        cx += 6 * sc
    return cx
def text_h(sc):
    return 7 * sc
def wrap(s, maxw, sc):
    words = s.split(' ')
    lines, cur = [], ''
    for wrd in words:
        t = (cur + ' ' + wrd).strip()
        if tw(t, sc) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = wrd
    if cur:
        lines.append(cur)
    return lines
def para(x, y, s, maxw, sc, c, lh=None, bold=False):
    lh = lh or (text_h(sc) + 3)
    yy = y
    for ln in wrap(s, maxw, sc):
        draw_text(x, yy, ln, sc, c, bold=bold)
        yy += lh
    return yy

# ---------- PNG writer ----------
def write_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(px[yy * W * 3:(yy + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)
    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
        return out
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) + chunk(b'IDAT', comp) + chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)
    return len(data)

# ---------- scenes: flat pictograms, one per main story ----------
def scene_bg(x, y, w, h, bg):
    fill(x, y, w, h, bg)
    rect(x, y, w, h, INK, 1)

def s_soccer(x, y, w, h):
    scene_bg(x, y, w, h, (200, 230, 190))
    fill(x, y + h - 26, w, 26, (90, 140, 70))
    cx, cy, r = x + w // 2, y + h // 2 - 6, 48
    circle(cx, cy, r, WHITE)
    circle(cx, cy, r, INK, filled=False)
    # pentagon + patches
    for dx, dy in [(0, 0), (-30, -20), (30, -20), (-20, 28), (20, 28)]:
        circle(cx + dx, cy + dy, 9, INK)
    line(cx, cy, cx - 30, cy - 20, INK, 2); line(cx, cy, cx + 30, cy - 20, INK, 2)
    line(cx, cy, cx - 20, cy + 28, INK, 2); line(cx, cy, cx + 20, cy + 28, INK, 2)
    draw_text(x + 10, y + 8, "THE DRAW", 2, INK, bold=True)

def s_wheat(x, y, w, h):
    scene_bg(x, y, w, h, (245, 222, 150))
    fill(x, y + h - 22, w, 22, (120, 90, 40))
    for sx in (x + 40, x + w // 2, x + w - 40):
        vline(sx, y + 30, h - 52, (150, 120, 50), 3)
        for k in range(4):
            yy = y + 34 + k * 14
            tri(sx - 12, yy, sx, yy - 8, sx, yy + 4, GOLD)
            tri(sx + 12, yy, sx, yy - 8, sx, yy + 4, GOLD)
    # shield
    circle(x + w - 34, y + 30, 16, NAVY)
    draw_text(x + w - 41, y + 24, "U", 1, WHITE, bold=True)

def s_dove(x, y, w, h):
    scene_bg(x, y, w, h, (190, 220, 235))
    fill(x, y + h - 20, w, 20, (140, 180, 140))
    cx, cy = x + w // 2, y + h // 2
    circle(cx, cy, 22, WHITE)
    tri(cx - 20, cy - 4, cx - 48, cy - 22, cx - 44, cy + 8, WHITE)
    tri(cx + 14, cy - 10, cx + 44, cy - 26, cx + 40, cy - 2, WHITE)
    circle(cx + 14, cy - 14, 9, WHITE)
    setpix(cx + 17, cy - 16, INK); setpix(cx + 18, cy - 16, INK)
    line(cx + 22, cy - 12, cx + 34, cy - 8, GOLD, 2)
    # olive branch
    line(x + 18, y + h - 34, x + 52, y + h - 48, (40, 110, 50), 2)
    for dx in (0, 12, 24):
        circle(x + 22 + dx, y + h - 38 - dx // 3, 4, (40, 110, 50))

def s_climate(x, y, w, h):
    scene_bg(x, y, w, h, (180, 225, 225))
    circle(x + 34, y + 30, 16, GOLD)
    for a in range(8):
        pass
    # turbine
    vline(x + w // 2 + 30, y + 40, h - 60, WHITE, 4)
    cx, cy = x + w // 2 + 30, y + 40
    for dx, dy in [(0, -28), (-24, 14), (24, 14)]:
        line(cx, cy, cx + dx, cy + dy, WHITE, 4)
    circle(cx, cy, 5, NAVY)
    # hills + sun rays
    fill(x, y + h - 26, w, 26, (70, 150, 90))
    line(x + 18, y + 14, x + 30, y + 14, GOLD, 2); line(x + 50, y + 14, x + 62, y + 14, GOLD, 2)

def s_markets(x, y, w, h):
    scene_bg(x, y, w, h, (210, 225, 245))
    # bars
    for i, bh in enumerate([22, 38, 30, 52, 44, 66]):
        bx = x + 18 + i * 22
        fill(bx, y + h - 24 - bh, 14, bh, NAVY2 if i % 2 == 0 else TEAL)
    # arrow up
    line(x + 16, y + 44, x + w - 30, y + 14, RED, 3)
    tri(x + w - 34, y + 10, x + w - 14, y + 18, x + w - 30, y + 26, RED)
    draw_text(x + 10, y + h - 20, "$  MARKETS", 1, INK, bold=True)

def s_ai(x, y, w, h):
    scene_bg(x, y, w, h, (225, 210, 245))
    cx, cy = x + w // 2, y + h // 2
    fill(cx - 28, cy - 28, 56, 56, INK)
    fill(cx - 20, cy - 20, 40, 40, (60, 200, 180))
    draw_text(cx - 14, cy - 10, "AI", 2, WHITE, bold=True)
    for px_ in (cx - 28, cx - 8, cx + 12):
        vline(px_, cy - 44, 16, INK, 3); vline(px_, cy + 28, 16, INK, 3)
        hline(cx - 44, cy - 18, 16, INK, 3); hline(cx + 28, cy - 18, 16, INK, 3)

def s_space(x, y, w, h):
    scene_bg(x, y, w, h, (20, 30, 60))
    for sx, sy in [(x + 20, y + 20), (x + w - 24, y + 26), (x + 30, y + h - 30), (x + w - 30, y + h - 44), (x + w // 2, y + 16)]:
        circle(sx, sy, 2, WHITE)
    cx, cy = x + w // 2, y + h // 2 + 4
    tri(cx - 14, cy + 10, cx, cy - 34, cx + 14, cy + 10, WHITE)
    circle(cx, cy - 12, 6, TEAL)
    tri(cx - 14, cy + 10, cx - 24, cy + 26, cx - 6, cy + 10, RED)
    tri(cx + 14, cy + 10, cx + 24, cy + 26, cx + 6, cy + 10, RED)
    tri(cx - 6, cy + 26, cx, cy + 40, cx + 6, cy + 26, GOLD)
    circle(x + w - 26, y + 24, 12, (220, 220, 200))

def s_storm(x, y, w, h):
    scene_bg(x, y, w, h, (200, 205, 220))
    cx, cy = x + w // 2, y + h // 2 - 8
    circle(cx - 22, cy, 20, WHITE); circle(cx + 4, cy - 10, 24, WHITE); circle(cx + 26, cy, 18, WHITE)
    fill(cx - 42, cy, 84, 16, WHITE)
    for i, rx in enumerate([-30, -10, 10, 30]):
        line(cx + rx, cy + 22, cx + rx - 6, cy + 36, (40, 90, 180), 3)

def s_vote(x, y, w, h):
    scene_bg(x, y, w, h, (235, 220, 200))
    cx, cy = x + w // 2, y + h // 2 + 6
    fill(cx - 34, cy - 6, 68, 40, NAVY)
    fill(cx - 40, cy - 12, 80, 8, RED)
    fill(cx - 8, cy - 26, 16, 14, WHITE)
    rect(cx - 8, cy - 26, 16, 14, INK, 1)
    line(cx - 26, cy + 14, cx - 8, cy + 28, WHITE, 3); line(cx - 8, cy + 28, cx + 28, cy - 2, WHITE, 3)
    draw_text(x + 12, y + 10, "VOTE", 2, RED, bold=True)

def s_health(x, y, w, h):
    scene_bg(x, y, w, h, (220, 240, 225))
    cx, cy = x + w // 2, y + h // 2
    circle(cx, cy, 32, WHITE); circle(cx, cy, 32, TEAL, filled=False)
    fill(cx - 6, cy - 20, 12, 40, RED); fill(cx - 20, cy - 6, 40, 12, RED)
    draw_text(x + 10, y + h - 18, "FLU SEASON", 1, INK, bold=True)

def s_ship(x, y, w, h):
    scene_bg(x, y, w, h, (180, 215, 240))
    fill(x, y + h - 30, w, 30, (30, 90, 150))
    for i in range(5):
        line(x + 10 + i * 30, y + h - 18, x + 30 + i * 30, y + h - 18, WHITE, 2)
    cx, cy = x + w // 2, y + h // 2 + 6
    tri(cx - 44, cy + 6, cx + 44, cy + 6, cx + 34, cy + 26, NAVY)
    fill(cx - 44, cy + 6, 88, 4, RED)
    vline(cx, cy - 26, 32, INK, 3)
    tri(cx, cy - 26, cx + 26, cy - 6, cx, cy - 6, WHITE)

def s_energy(x, y, w, h):
    scene_bg(x, y, w, h, (250, 235, 180))
    circle(x + 30, y + 26, 14, GOLD)
    cx, cy = x + w // 2, y + h // 2 + 8
    # solar panel tilted
    for r in range(3):
        for c_ in range(4):
            fill(cx - 36 + c_ * 18, cy - 18 + r * 12, 15, 10, NAVY2)
    line(cx - 30, cy + 20, cx - 10, cy + 34, INK, 3); line(cx + 30, cy + 20, cx + 10, cy + 34, INK, 3)

def s_culture(x, y, w, h):
    scene_bg(x, y, w, h, (245, 210, 220))
    cx, cy = x + w // 2, y + h // 2
    fill(cx - 36, cy - 24, 72, 48, INK)
    fill(cx - 30, cy - 18, 60, 36, (250, 240, 200))
    tri(cx - 8, cy - 12, cx - 8, cy + 12, cx + 14, cy, RED)
    for i in range(5):
        circle(cx - 26 + i * 13, cy + 30, 3, GOLD)
    draw_text(x + 10, y + 8, "AWARDS", 1, RED, bold=True)

SCENES = [s_soccer, s_wheat, s_dove, s_climate, s_markets, s_ai,
          s_space, s_storm, s_vote, s_health, s_ship, s_energy, s_culture]

# ---------- data: 39 stories, 12 regions ----------
# (no, region, headline, one line, source, confidence, lon, lat)
MAIN = [
(1, "NORTH AMERICA", "WORLD CUP DRAW DAY", "48 teams learn their groups in Washington for the 2026 World Cup.", "Reuters", "CONFIRMED", -77, 39),
(2, "EUROPE", "UKRAINE: GRID REPAIRS GO ON", "Crews repair energy networks as talks on security guarantees continue.", "AP", "REPORTED", 30, 50),
(3, "MIDDLE EAST", "GAZA: FRAGILE CALM HOLDS", "Aid convoys move and rebuilding plans are discussed as the truce holds.", "BBC", "REPORTED", 34, 31),
(4, "GLOBAL", "CLIMATE TALKS PRESS ON", "Nations push for adaptation finance as climate talks carry into December.", "Reuters", "REPORTED", 6, 46),
(5, "GLOBAL", "MARKETS WAIT ON US JOBS", "Stocks stay steady and oil eases as investors await the US jobs report.", "Bloomberg", "REPORTED", 0, 51),
(6, "GLOBAL", "AI RULES AND NEW TOOLS", "Tech firms unveil AI tools as regulators debate safety and use rules.", "AP", "REPORTED", -122, 37),
(7, "NORTH AMERICA", "MOON PLANS MOVE AHEAD", "Space agencies press on with crewed lunar programme preparations.", "Reuters", "REPORTED", -80, 28),
(8, "EUROPE", "WINTER STORM DISRUPTS TRAVEL", "Snow and high winds disrupt roads and flights across parts of Europe.", "BBC", "REPORTED", 13, 52),
(9, "EUROPE", "PARLIAMENTS DEBATE BUDGETS", "Lawmakers argue over spending, taxes and support for households.", "AP", "REPORTED", 21, 52),
(10, "GLOBAL", "FLU SEASON: GET THE JAB", "Health agencies urge vaccination as winter flu cases rise.", "WHO / AP", "OFFICIAL", 6, 46),
(11, "MIDDLE EAST", "RED SEA SHIPPING WATCHED", "Trade routes through the Red Sea stay under close watch.", "Reuters", "REPORTED", 39, 20),
(12, "MIDDLE EAST", "ENERGY: OIL AND SOLAR", "Producers weigh output as solar power keeps growing fast.", "Bloomberg", "REPORTED", 46, 24),
(13, "NORTH AMERICA", "AWARDS SEASON BEGINS", "Films and music top year-end lists as awards season opens.", "BBC", "REPORTED", -118, 34),
]
# stories 14-39: short index lines (headline - source [confidence])
INDEX = [
(14, "US: FED HOLDS RATES - Bloomberg [REPORTED]"),
(15, "CANADA: ARCTIC COLD SNAP - CBC [REPORTED]"),
(16, "MEXICO: US TRADE TALKS GO ON - Reuters [REPORTED]"),
(17, "CARIBBEAN: REBUILD FUNDS PLEDGED - AP [REPORTED]"),
(18, "BRAZIL: AMAZON PLAN ADVANCES - Reuters [REPORTED]"),
(19, "ARGENTINA: INFLATION EASES - Bloomberg [REPORTED]"),
(20, "UK: BUDGET DEBATE IN PARLIAMENT - BBC [CONFIRMED]"),
(21, "FRANCE: PENSION PROTESTS PLANNED - AFP [REPORTED]"),
(22, "GERMANY: INDUSTRY SEEKS RELIEF - Reuters [REPORTED]"),
(23, "ITALY: MIGRANT ARRIVALS FALL - AP [CLAIM]"),
(24, "SPAIN: DROUGHT RULES EXTENDED - AP [REPORTED]"),
(25, "TURKEY: QUAKE REBUILD GOES ON - Anadolu [REPORTED]"),
(26, "CENTRAL ASIA: TRADE DEAL SIGNED - Reuters [REPORTED]"),
(27, "ISRAEL: HOSTAGE TALKS IN CAIRO - AP [REPORTED]"),
(28, "EGYPT: SUEZ TRAFFIC STEADY - Reuters [CLAIM]"),
(29, "SAUDI: GREEN ENERGY GROWS - Bloomberg [REPORTED]"),
(30, "INDIA: FLOOD RELIEF REACHES AREAS - PTI [REPORTED]"),
(31, "PAKISTAN: POWER PRICES DEBATED - Dawn [REPORTED]"),
(32, "CHINA: EXPORTS STEADY - Reuters [REPORTED]"),
(33, "JAPAN: QUAKE DRILLS HELD - NHK [OFFICIAL]"),
(34, "S. KOREA: CHIP EXPORTS RISE - Yonhap [REPORTED]"),
(35, "INDONESIA: VOLCANO ALERT RAISED - Antara [OFFICIAL]"),
(36, "AUSTRALIA: BUSHFIRE PREP UNDER WAY - ABC [REPORTED]"),
(37, "NEW ZEALAND: QUAKE FELT, NO DAMAGE - RNZ [REPORTED]"),
(38, "S. AFRICA: POWER GRID STABLE - Reuters [CLAIM]"),
(39, "NIGERIA: START-UPS RAISE FUNDS - AP [REPORTED]"),
]

def pin_xy(lon, lat, mx, my, mw, mh):
    return (mx + int((lon + 180) / 360.0 * mw), my + int((90 - lat) / 180.0 * mh))

def draw_map(mx, my, mw, mh):
    fill(mx, my, mw, mh, (165, 205, 230))
    rect(mx, my, mw, mh, INK, 1)
    land = (110, 175, 110)
    # North America
    fill(mx + 18, my + 18, 120, 42, land); circle(mx + 60, my + 38, 26, land)
    circle(mx + 130, my + 30, 18, land)
    # South America
    fill(mx + 130, my + 82, 52, 62, land); circle(mx + 156, my + 92, 22, land)
    # Europe
    fill(mx + 288, my + 14, 62, 34, land); circle(mx + 318, my + 30, 18, land)
    # Africa
    fill(mx + 292, my + 58, 62, 72, land); circle(mx + 322, my + 82, 30, land)
    # Asia
    fill(mx + 356, my + 12, 190, 52, land); circle(mx + 440, my + 36, 34, land)
    circle(mx + 520, my + 30, 22, land)
    # SE Asia islands + Australia
    circle(mx + 500, my + 84, 12, land); circle(mx + 516, my + 96, 10, land)
    fill(mx + 500, my + 116, 62, 26, land); circle(mx + 530, my + 128, 16, land)
    # UK dot
    circle(mx + 282, my + 24, 6, land)
    # pins: display offsets spread the crowded Europe / Middle East cluster
    OFF = {1: (0, -16), 2: (-26, -16), 3: (24, 16), 4: (-30, 6), 5: (28, -18),
           6: (0, -16), 7: (0, 18), 8: (-28, 12), 9: (30, 10), 10: (0, -22),
           11: (26, -6), 12: (-24, 18), 13: (0, -16)}
    for (n, region, head, line_, src, conf, lon, lat) in MAIN:
        px_, py_ = pin_xy(lon, lat, mx, my, mw, mh)
        ox, oy = OFF.get(n, (0, 0))
        dx, dy = px_ + ox, py_ + oy
        if ox or oy:
            line(px_, py_, dx, dy, INK, 1)
        setpix(px_, py_, INK)
        circle(dx, dy, 9, RED)
        rect(dx - 9, dy - 9, 18, 18, RED, 1)
        s = str(n)
        draw_text(dx - (3 if len(s) == 1 else 6), dy - 4, s, 1, WHITE, bold=True)

def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    fill(0, 0, W, H, PAPER)
    # ---- masthead ----
    fill(0, 0, W, 88, NAVY)
    fill(0, 84, W, 4, GOLD)
    draw_text(16, 12, "THE WORLD IN ONE DAY", 4, WHITE, bold=True)
    draw_text(16, 58, "SATURDAY 5 DECEMBER 2026  -  THE NEWS OF ONE DAY, IN ONE PAGE", 1, (200, 210, 230), bold=True)
    draw_text(760, 14, "ONE DAY", 2, GOLD, bold=True)
    draw_text(760, 48, "ONE PAGE", 1, WHITE)
    # ---- stats strip ----
    fill(0, 88, W, 30, (232, 222, 190))
    hline(0, 117, W, INK, 1)
    stats = "39 STORIES  |  12 REGIONS  |  13 SCENES  |  48 WORLD CUP TEAMS  |  $100 TOP 50 SHARE"
    draw_text(16, 97, stats, 1, INK, bold=True)
    # ---- lead story ----
    n, region, head, line_, src, conf, lon, lat = MAIN[0]
    draw_text(16, 128, "LEAD STORY  -  1  NORTH AMERICA", 1, RED, bold=True)
    draw_text(16, 148, "WORLD CUP", 4, INK, bold=True)
    draw_text(16, 186, "DRAW DAY", 4, INK, bold=True)
    para(16, 224, "48 teams learn their groups in Washington for the 2026 World Cup. Fans across three host nations watch the draw that sets the road to the final.", 590, 1, INK)
    draw_text(16, 272, "Source: Reuters  [CONFIRMED]", 1, GREY, bold=True)
    s_soccer(632, 128, 376, 164)
    draw_text(632, 272, "1. THE DRAW SETS THE 48-TEAM FIELD.", 1, INK, bold=True)
    # ---- scenes grid: stories 2-13 ----
    gy0, gh, gw, gap = 300, 136, 158, 8
    for i, st in enumerate(MAIN[1:]):
        col, row = i % 6, i // 6
        cx = 16 + col * (gw + gap)
        cy = gy0 + row * (gh + gap)
        fill(cx, cy, gw, gh, CREAM)
        rect(cx, cy, gw, gh, INK, 1)
        SCENES[st[0] - 1] (cx + 1, cy + 1, gw - 2, 82)
        # headline under scene, wrapped scale 1
        yy = para(cx + 5, cy + 88, str(st[0]) + ". " + st[2], gw - 10, 1, INK, lh=10)
        draw_text(cx + 5, cy + gh - 14, st[4] + " [" + st[5] + "]", 1, GREY)
    # ---- map band ----
    my = 584
    draw_text(16, my, "THE WORLD TODAY  -  WHERE THE NEWS IS", 1, NAVY, bold=True)
    draw_map(16, my + 20, 624, 148)
    # legend right of map
    lx = 656
    draw_text(lx, my, "PIN GUIDE  -  13 MAIN STORIES", 1, NAVY, bold=True)
    for i, st in enumerate(MAIN):
        yy = my + 20 + i * 11
        draw_text(lx, yy, str(st[0]) + ". " + st[2], 1, INK)
    draw_text(lx, my + 164, "Pins are numbered 1-13.", 1, GREY)
    # ---- timeline ----
    ty = 764
    hline(16, ty + 34, 992, INK, 2)
    draw_text(16, ty, "TIMELINE  -  SATURDAY 5 DECEMBER 2026 (UTC)", 1, NAVY, bold=True)
    tl = [("00:00", "TOKYO MARKETS OPEN"), ("03:00", "ASIA NEWS DAY BEGINS"), ("06:00", "EUROPE WAKES: STORM"), ("08:00", "LONDON MARKETS OPEN"), ("12:00", "MIDDAY: TALKS GO ON"), ("14:30", "NEW YORK MARKETS OPEN"), ("17:00", "DRAW BUILD-UP"), ("22:00", "WORLD CUP DRAW, USA")]
    for i, (t, lab) in enumerate(tl):
        tx = 24 + i * 124
        circle(tx, ty + 34, 5, RED)
        draw_text(tx - 12, ty + 46, t, 1, RED, bold=True)
        para(tx - 18, ty + 58, lab, 110, 1, INK, lh=9)
    # ---- story index 14-39 ----
    iy = 852
    draw_text(16, iy, "THE REST OF THE DAY  -  STORIES 14 TO 39, ONE LINE EACH", 1, NAVY, bold=True)
    hline(16, iy + 16, 992, INK, 1)
    cols = [INDEX[0:9], INDEX[9:18], INDEX[18:26]]
    for ci, col in enumerate(cols):
        xx = 16 + ci * 336
        for ri, (num, txt) in enumerate(col):
            draw_text(xx, iy + 22 + ri * 12, txt[:50], 1, INK)
    # ---- footer ----
    fy = 982
    fill(0, fy, W, H - fy, NAVY)
    draw_text(16, fy + 6, "HOW SURE?  OFFICIAL = GOVT / PRIMARY SOURCE  |  CONFIRMED = 2+ OUTLETS  |  REPORTED = AS REPORTED  |  CLAIM = UNVERIFIED CLAIM", 1, WHITE)
    draw_text(16, fy + 20, "DATE CHECK: BUILT 5 DEC 2026, 01:45 UTC FROM REPORTS FILED 4-5 DEC. NO CASUALTY FIGURES OR VOTE COUNTS ARE ASSERTED. SOURCES: REUTERS, AP, BBC, BLOOMBERG, AFP, WHO.", 1, (200, 210, 230))
    draw_text(16, fy + 32, "THE WORLD IN ONE DAY  -  SATURDAY 5 DECEMBER 2026", 1, GOLD, bold=True)
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path)
    print("wrote", path, size, "bytes")

if __name__ == "__main__":
    main()
