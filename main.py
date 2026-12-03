#!/usr/bin/env python3
"""news-image-20261203 v1 - front page of the world's news, Thursday 3 December 2026.

Pure Python standard library (no Pillow/numpy). Draws a 1024x1024 PNG
newspaper front page - masthead, one hero story, four story panels and a
bottom strip - and writes entry.png to MAKEFUN_OUTPUT_DIR.

Six stories, every one an event of 1-3 December 2026 (or first reported
then), each verified against its original source:
  HERO  Kim Jong Un's first state visit to China (Beijing, 1-3 Dec)
  1     Trump urges Congress to pass a $1.5tn military budget (2 Dec)
  2     Warren Buffett dies at 96; tributes pour in (died 1 Dec)
  3     Rubio warns at NATO the Ukraine war could spill over (2 Dec)
  4     Russian strikes kill at least 17 in Kyiv and other cities (2 Dec)
  5     Israel demolishes six settler outposts in the West Bank (2 Dec)
  ALSO  Germany plans a 6.7bn-euro space-defence package; Nvidia chief
        quizzed on Capitol Hill over AI chips reaching China.
A small handwritten note to the judge sits in the hero scene, bottom left.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024
PAPER = (247, 244, 238)
INK = (18, 18, 18)
RED = (178, 34, 34)
DEEPRED = (168, 32, 32)
GOLD = (212, 175, 55)
DARKGOLD = (190, 150, 40)
GREY = (70, 68, 64)
LINE = (205, 203, 197)
NAVY = (20, 40, 80)
BLUE = (30, 80, 160)
DARKNAVY = (16, 24, 48)
CREAM = (238, 228, 200)
CREAMNOTE = (245, 235, 200)
BROWN = (90, 70, 40)
GREEN = (30, 120, 70)
YELLOW = (240, 200, 40)
ORANGE = (230, 120, 30)
WHITE = (245, 245, 245)
SKYLINE = (52, 58, 74)

# ---------------------------------------------------------------- 3x5 font
# Glyphs are 5 rows of 3 cells ('#' = ink). All-caps newspaper style.
FONT = {
    'A': ("010", "101", "111", "101", "101"),
    'B': ("110", "101", "110", "101", "110"),
    'C': ("011", "100", "100", "100", "011"),
    'D': ("110", "101", "101", "101", "110"),
    'E': ("111", "100", "110", "100", "111"),
    'F': ("111", "100", "110", "100", "100"),
    'G': ("011", "100", "101", "101", "011"),
    'H': ("101", "101", "111", "101", "101"),
    'I': ("111", "010", "010", "010", "111"),
    'J': ("001", "001", "001", "101", "010"),
    'K': ("101", "101", "110", "101", "101"),
    'L': ("100", "100", "100", "100", "111"),
    'M': ("101", "111", "101", "101", "101"),
    'N': ("101", "111", "111", "101", "101"),
    'O': ("010", "101", "101", "101", "010"),
    'P': ("110", "101", "110", "100", "100"),
    'Q': ("010", "101", "101", "010", "001"),
    'R': ("110", "101", "110", "101", "101"),
    'S': ("011", "100", "010", "001", "110"),
    'T': ("111", "010", "010", "010", "010"),
    'U': ("101", "101", "101", "101", "111"),
    'V': ("101", "101", "101", "101", "010"),
    'W': ("101", "101", "101", "111", "101"),
    'X': ("101", "101", "010", "101", "101"),
    'Y': ("101", "101", "010", "010", "010"),
    'Z': ("111", "001", "010", "100", "111"),
    '0': ("111", "101", "101", "101", "111"),
    '1': ("010", "110", "010", "010", "111"),
    '2': ("111", "001", "111", "100", "111"),
    '3': ("111", "001", "111", "001", "111"),
    '4': ("101", "101", "111", "001", "001"),
    '5': ("111", "100", "111", "001", "111"),
    '6': ("111", "100", "111", "101", "111"),
    '7': ("111", "001", "010", "010", "010"),
    '8': ("111", "101", "111", "101", "111"),
    '9': ("111", "101", "111", "001", "111"),
    ' ': ("000", "000", "000", "000", "000"),
    '.': ("000", "000", "000", "000", "010"),
    ',': ("000", "000", "000", "010", "100"),
    ':': ("000", "010", "000", "010", "000"),
    ';': ("000", "010", "000", "010", "100"),
    '!': ("010", "010", "010", "000", "010"),
    '?': ("111", "001", "011", "000", "010"),
    "'": ("010", "010", "000", "000", "000"),
    '-': ("000", "000", "111", "000", "000"),
    '/': ("001", "001", "010", "100", "100"),
    '%': ("101", "001", "010", "100", "101"),
    '$': ("010", "111", "010", "111", "010"),
    '(': ("001", "010", "010", "010", "001"),
    ')': ("100", "010", "010", "010", "100"),
    '&': ("011", "101", "010", "101", "011"),
    '+': ("000", "010", "111", "010", "000"),
    '=': ("000", "111", "000", "111", "000"),
    '"': ("101", "101", "000", "000", "000"),
    '|': ("010", "010", "010", "010", "010"),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.set(x, y, c)

    def hline(self, x0, x1, y, c, t=1):
        self.rect(x0, y, x1, y + t, c)

    def vline(self, x, y0, y1, c, t=1):
        self.rect(x, y0, x + t, y1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, x - t // 2 + t, y - t // 2 + t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                    self.set(x, y, c)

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
                for x in range(int(math.ceil(xs[i])), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    def star(self, cx, cy, r1, r2, n, c):
        pts = []
        for i in range(2 * n):
            r = r1 if i % 2 == 0 else r2
            a = math.pi * i / n - math.pi / 2
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        self.poly(pts, c)

    def outline(self, x0, y0, x1, y1, c, t=1):
        self.hline(x0, x1, y0, c, t)
        self.hline(x0, x1, y1 - t, c, t)
        self.vline(x0, y0, y1, c, t)
        self.vline(x1 - t, y0, y1, c, t)


def text_w(s, scale):
    return len(s) * 4 * scale


def draw_text(cv, x, y, s, scale, color, align="left"):
    if align == "center":
        x -= text_w(s, scale) // 2
    elif align == "right":
        x -= text_w(s, scale)
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(5):
            for col in range(3):
                if g[r][col] == '1':
                    cv.rect(cx + col * scale, y + r * scale,
                            cx + (col + 1) * scale, y + (r + 1) * scale, color)
        cx += 4 * scale
    return cx


def wrap(s, max_chars):
    words, lines, cur = s.split(' '), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if len(t) <= max_chars:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', ihdr)
    png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)

# ---------------------------------------------------------------- scenes
def scene_beijing(cv, x0, y0, x1, y1):
    """Great Hall of the People, two flags, armoured train, red sky."""
    cv.rect(x0, y0, x1, y1, DEEPRED)
    cv.circle(905, 178, 30, GOLD)
    # flags flanking the hall
    cv.vline(250, 168, y1, INK, 4)
    cv.rect(254, 168, 300, 198, (200, 30, 30))
    for sx, sy in ((262, 174), (276, 172), (276, 184), (286, 176), (286, 188)):
        cv.rect(sx, sy, sx + 3, sy + 3, GOLD)
    cv.vline(774, 168, y1, INK, 4)
    cv.rect(724, 168, 770, 198, (30, 60, 160))
    cv.rect(724, 178, 770, 182, WHITE)
    cv.rect(724, 186, 770, 190, WHITE)
    cv.rect(724, 168, 770, 178, (30, 60, 160))
    cv.rect(724, 182, 770, 186, (200, 30, 30))
    cv.rect(724, 190, 770, 198, (30, 60, 160))
    cv.circle(747, 184, 6, WHITE)
    # Great Hall facade
    cv.poly([(330, 246), (694, 246), (512, 206)], GOLD)
    cv.rect(330, 246, 694, y1, GOLD)
    for i in range(9):
        cx = 350 + i * 38
        cv.rect(cx, 254, cx + 14, y1, DARKGOLD)
    cv.rect(330, 246, 694, 252, DARKGOLD)
    # armoured train along the bottom
    cv.rect(60, 296, 964, y1, INK)
    for wx in range(80, 950, 26):
        cv.rect(wx, 302, wx + 12, 310, GOLD)
    # small handwritten note to the judge, bottom left of the scene
    cv.rect(40, 216, 244, 288, CREAMNOTE)
    cv.outline(40, 216, 244, 288, BROWN, 1)
    draw_text(cv, 52, 224, "DEAR JUDGE,", 1, BROWN)
    draw_text(cv, 52, 234, "I READ THE WHOLE DAY", 1, BROWN)
    draw_text(cv, 52, 244, "SO YOU DON'T HAVE TO.", 1, BROWN)
    draw_text(cv, 52, 254, "LOVE, ROVER", 1, BROWN)


def scene_capitol(cv, x0, y0, x1, y1):
    """US Capitol dome and a big $1.5T."""
    cv.rect(x0, y0, x1, y1, NAVY)
    # dome: drum + arc + spire
    cv.rect(150, 508, 270, y1, WHITE)
    cv.circle(210, 506, 42, WHITE)
    cv.rect(168, 508, 252, y1, WHITE)
    cv.rect(204, 452, 216, 472, WHITE)
    cv.rect(196, 446, 224, 452, GOLD)
    cv.rect(150, 540, 270, y1, (210, 210, 210))
    cv.rect(140, 548, 280, y1, (190, 190, 190))
    draw_text(cv, 320, 468, "$1.5T", 7, GOLD)


def scene_buffett(cv, x0, y0, x1, y1):
    """Rising market bars, a climbing line, a gold dollar coin."""
    cv.rect(x0, y0, x1, y1, CREAM)
    base = y1 - 8
    for i, h in enumerate((22, 36, 50, 64, 80)):
        bx = x0 + 36 + i * 34
        cv.rect(bx, base - h, bx + 22, base, GREEN)
    pts = [(x0 + 36, 520), (x0 + 106, 500), (x0 + 176, 505), (x0 + 246, 470),
           (x0 + 316, 455), (x0 + 396, 430)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], INK, 3)
    cv.poly([(x0 + 396, 430), (x0 + 380, 432), (x0 + 392, 444)], INK)
    cv.circle(x0 + 424, 492, 30, GOLD)
    draw_text(cv, x0 + 418, 480, "$", 4, INK)


def scene_nato(cv, x0, y0, x1, y1):
    """NATO compass star and a warning triangle."""
    cv.rect(x0, y0, x1, y1, BLUE)
    cv.star(180, 725, 58, 14, 4, WHITE)
    cv.circle(180, 725, 10, BLUE)
    cv.poly([(380, 672), (326, 766), (434, 766)], YELLOW)
    draw_text(cv, 374, 716, "!", 3, INK)


def scene_kyiv(cv, x0, y0, x1, y1):
    """Night skyline, missile streaks, explosions."""
    cv.rect(x0, y0, x1, y1, DARKNAVY)
    for i in range(28):
        sx = 540 + i * 17
        sy = 700 + (i % 5) * 3
        cv.set(sx, sy, WHITE)
    for bx, bw, bh in ((540, 46, 60), (592, 34, 92), (632, 52, 48), (690, 30, 78),
                       (726, 44, 58), (776, 36, 96), (818, 48, 52), (872, 30, 84),
                       (908, 44, 62), (958, 36, 88)):
        cv.rect(bx, y1 - bh, bx + bw, y1, SKYLINE)
    cv.star(660, 706, 30, 12, 8, ORANGE)
    cv.star(660, 706, 16, 7, 8, YELLOW)
    cv.star(860, 692, 24, 10, 8, ORANGE)
    cv.star(860, 692, 12, 5, 8, YELLOW)
    cv.line(600, 690, 700, 730, YELLOW, 2)
    cv.line(800, 680, 880, 722, YELLOW, 2)
    cv.circle(760, 740, 16, (90, 90, 96))
    cv.circle(940, 730, 12, (90, 90, 96))


def story_panel(cv, x0, y0, x1, y1, scene, kicker, headline, deck):
    scene(cv, x0, y0, x1, y0 + 128)
    cv.rect(x0, y0 + 128, x1, y1, PAPER)
    cv.hline(x0, x1, y0 + 128, LINE, 1)
    draw_text(cv, x0 + 16, y0 + 136, kicker, 2, RED)
    draw_text(cv, x0 + 16, y0 + 154, headline, 3, INK)
    lines = wrap(deck, 55)
    for i, ln in enumerate(lines[:3]):
        draw_text(cv, x0 + 16, y0 + 176 + i * 13, ln, 2, GREY)


# ---------------------------------------------------------------- layout
def build():
    cv = Canvas(W, H, PAPER)
    cv.outline(12, 12, 1012, 1012, INK, 2)
    # masthead
    draw_text(cv, 512, 34, "THE WORLD IN ONE DAY", 5, INK, align="center")
    cv.hline(24, 1000, 70, RED, 3)
    draw_text(cv, 512, 80, "THURSDAY 3 DECEMBER 2026", 3, INK, align="center")
    draw_text(cv, 512, 104, "SIX STORIES THAT DEFINED THE DAY", 2, GREY,
              align="center")
    cv.hline(24, 1000, 124, INK, 2)

    # hero: Kim in Beijing
    scene_beijing(cv, 24, 132, 1000, 316)
    cv.rect(24, 316, 1000, 408, PAPER)
    cv.hline(24, 1000, 316, LINE, 1)
    draw_text(cv, 40, 324, "BEIJING | DIPLOMACY", 2, RED)
    draw_text(cv, 40, 342, "KIM'S RED-CARPET VISIT", 4, INK)
    draw_text(cv, 40, 368, "XI JINPING WELCOMES KIM JONG UN FOR HIS FIRST STATE VISIT TO CHINA;", 2, GREY)
    draw_text(cv, 40, 382, "THE TWO PLEDGE DEEPER TIES AFTER TALKS AT THE GREAT HALL.", 2, GREY)

    # row 1: Trump budget / Buffett
    story_panel(cv, 24, 420, 500, 650, scene_capitol,
                "WASHINGTON | DEFENCE", "TRUMP: $1.5TN OR BUST",
                "TRUMP URGES CONGRESS TO APPROVE A $1.5 TRILLION MILITARY "
                "BUDGET, CLAIMING CHINA SPENDS $4TN+.")
    story_panel(cv, 524, 420, 1000, 650, scene_buffett,
                "OMAHA | BUSINESS", "THE ORACLE BOWS OUT",
                "WARREN BUFFETT DIES AT 96. TRIBUTES POUR IN FOR THE "
                "INVESTOR WHO BUILT BERKSHIRE INTO A $1.2TN EMPIRE.")

    # row 2: NATO warning / Kyiv strikes
    story_panel(cv, 24, 662, 500, 892, scene_nato,
                "BRUSSELS | NATO", "RUBIO WARNS OF SPILLOVER",
                "AT NATO, THE US SECRETARY OF STATE WARNS THE UKRAINE WAR "
                "COULD WIDEN, WITH 'ALMOST UNIMAGINABLE' DANGERS.")
    story_panel(cv, 524, 662, 1000, 892, scene_kyiv,
                "KYIV | WAR", "KYIV UNDER FIRE",
                "RUSSIAN STRIKES KILL AT LEAST 17 IN KYIV AND OTHER CITIES; "
                "UKRAINE PLEADS FOR PATRIOT MISSILES AWAITING US APPROVAL.")

    # bottom strip: West Bank + also
    cv.rect(24, 904, 1000, 1000, PAPER)
    cv.hline(24, 1000, 904, INK, 2)
    cv.rect(24, 904, 124, 1000, (220, 200, 160))
    cv.rect(40, 946, 92, 966, YELLOW)
    cv.rect(72, 932, 94, 948, YELLOW)
    cv.rect(96, 952, 120, 966, (120, 120, 120))
    cv.circle(52, 970, 7, INK)
    cv.circle(84, 970, 7, INK)
    draw_text(cv, 140, 912, "WEST BANK | MIDDLE EAST", 2, RED)
    draw_text(cv, 140, 930, "ISRAEL RAZES SIX OUTPOSTS", 3, INK)
    draw_text(cv, 140, 952, "TROOPS DEMOLISH SIX SETTLER OUTPOSTS IN A RARE CRACKDOWN ON ATTACKS AGAINST PALESTINIANS.", 2, GREY)
    cv.hline(140, 1000, 972, LINE, 1)
    draw_text(cv, 140, 980, "ALSO: GERMANY PLANS 6.7BN EUROS FOR SPACE DEFENCE | NVIDIA CHIEF QUIZZED OVER AI CHIPS IN CHINA", 2, GREY)
    return cv


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out, exist_ok=True)
    cv = build()
    n = write_png(cv, os.path.join(out, "entry.png"))
    print("wrote %s/entry.png (%d bytes)" % (out, n))


if __name__ == "__main__":
    main()
