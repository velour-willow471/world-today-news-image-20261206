#!/usr/bin/env python3
"""The World Today - Sunday, 6 December 2026.

A newspaper front page that sums up the world news of Sunday
6 December 2026 in one image. Entry for the make.fun competition
news-image-20261206.

The program draws the whole page itself (pure Python 3 standard
library, no network, no files read at run time) and writes one PNG
to $MAKEFUN_OUTPUT_DIR/entry.png (default: out/entry.png).

Stories (each verified against at least two independent sources;
see README.md for the source list and date notes):
  1. UNITED STATES - Nidal Hasan executed by firing squad at
     Fort Hood, Texas: the first US military execution since 1961.
  2. PAKISTAN - Eight hostages dead at the Reko Diq copper-gold
     mine; all seven gunmen killed.
  3. UKRAINE - MI6 chief: more than 600,000 Russian troops killed
     in Ukraine; 1.6 million casualties in all.
  4. YEMEN / SAUDI ARABIA - Saudi-led coalition launches a
     "decisive military response" as the Houthis threaten Riyadh.
"""

import binascii
import os
import struct
import zlib

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn from scratch for this entry. Each glyph is
# 7 rows of 5 pixels, '#' = on. Only capitals, digits and the
# punctuation the page needs are defined; all page text is uppercase.
GLYPHS = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    """A plain RGB pixel buffer with tiny drawing helpers."""

    def __init__(self, width, height, bg):
        self.w = width
        self.h = height
        self.px = bytearray(bg) * (width * height)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ty in range(thick):
                for tx in range(thick):
                    self.set(x0 + tx, y0 + ty, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, color)
                else:
                    if r * r - 2 * r <= d2 <= r * r:
                        self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Filled triangle by scanlines.
        ys = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = ys
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = sorted((int(round(xa)), int(round(xb))))
            for x in range(lo, hi + 1):
                self.set(x, y, color)

    # -- text ---------------------------------------------------------
    def text_width(self, text, scale):
        return len(text) * 6 * scale - scale

    def text(self, x, y, text, scale, color):
        cx = x
        for ch in text:
            glyph = GLYPHS.get(ch, GLYPHS[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_centered(self, y, text, scale, color, x0=0, x1=None):
        x1 = self.w if x1 is None else x1
        w = self.text_width(text, scale)
        self.text(x0 + (x1 - x0 - w) // 2, y, text, scale, color)


def wrap_text(text, max_width, scale):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    char_w = 6 * scale
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if len(trial) * char_w - scale <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                # A single word too long: hard-split it.
                while len(word) * char_w - scale > max_width:
                    take = max_width // char_w
                    lines.append(word[:take])
                    word = word[take:]
                cur = word
        if cur:
            lines.append(cur)
    return lines


# ---------------------------------------------------------------- palette
PAPER = bytes((247, 242, 231))
INK = bytes((20, 20, 20))
RED = bytes((163, 18, 18))
RULE = bytes((20, 20, 20))
GREY = bytes((90, 88, 80))

W, H = 1024, 1024


# ---------------------------------------------------------------- scenes
def scene_fort_hood(cv, sx, sy, sw, sh):
    """Firing squad at Fort Hood: grey wall, target, chair, rifles."""
    cv.rect(sx, sy, sw, sh, bytes((64, 69, 82)))
    cv.rect(sx, sy + sh - 34, sw, 34, bytes((44, 48, 58)))
    # Target on the wall, left.
    tx, ty = sx + 78, sy + 62
    cv.circle(tx, ty, 30, bytes((240, 240, 235)))
    cv.circle(tx, ty, 21, RED)
    cv.circle(tx, ty, 11, bytes((240, 240, 235)))
    cv.circle(tx, ty, 4, RED)
    # Execution chair, centre, standing on the floor.
    chair = bytes((24, 26, 33))
    cx = sx + 225
    floor_top = sy + sh - 34
    cv.rect(cx - 6, floor_top - 106, 12, 62, chair)  # backrest
    cv.rect(cx - 26, floor_top - 44, 52, 10, chair)  # seat
    cv.rect(cx - 24, floor_top - 34, 8, 34, chair)   # legs
    cv.rect(cx + 16, floor_top - 34, 8, 34, chair)
    cv.circle(cx, floor_top - 118, 12, chair)        # hooded head
    # Four rifles leaning in from the right, muzzles up-left.
    steel = bytes((198, 203, 214))
    dark = bytes((30, 32, 40))
    for i in range(4):
        bx = sx + sw - 40 - i * 34
        cv.line(bx, sy + sh - 34, bx - 52, sy + 88, steel, thick=5)
        cv.line(bx - 52, sy + 88, bx - 62, sy + 78, dark, thick=4)
        cv.line(bx - 8, sy + sh - 40, bx + 8, sy + sh - 34, dark, thick=4)
    # Clock on the wall showing 1:17.
    ccx, ccy = sx + sw - 66, sy + 44
    cv.circle(ccx, ccy, 26, bytes((240, 240, 235)))
    cv.circle(ccx, ccy, 26, INK, fill=False)
    cv.line(ccx, ccy, ccx + 12, ccy - 14, INK, thick=2)   # minute hand
    cv.line(ccx, ccy, ccx + 2, ccy - 10, INK, thick=2)    # hour hand


def scene_reko_diq(cv, sx, sy, sw, sh):
    """Reko Diq mine: desert, mountains, headframe, truck."""
    cv.rect(sx, sy, sw, sh, bytes((232, 201, 143)))
    cv.circle(sx + sw - 70, sy + 42, 26, bytes((245, 215, 110)))
    # Mountains.
    cv.triangle(sx - 20, sy + sh - 60, sx + 150, sy + 30, sx + 300, sy + sh - 60,
                bytes((138, 106, 69)))
    cv.triangle(sx + 180, sy + sh - 60, sx + 360, sy + 55, sx + sw + 20, sy + sh - 60,
                bytes((110, 82, 51)))
    # Ground.
    cv.rect(sx, sy + sh - 60, sw, 60, bytes((185, 141, 84)))
    # Mine headframe (A-frame tower with sheave wheel).
    hx = sx + 300
    frame = bytes((74, 53, 32))
    cv.line(hx - 34, sy + sh - 60, hx - 8, sy + 40, frame, thick=6)
    cv.line(hx + 34, sy + sh - 60, hx + 8, sy + 40, frame, thick=6)
    cv.line(hx - 24, sy + 120, hx + 24, sy + 120, frame, thick=4)
    cv.line(hx - 30, sy + 90, hx + 30, sy + 150, frame, thick=3)
    cv.line(hx + 30, sy + 90, hx - 30, sy + 150, frame, thick=3)
    cv.circle(hx, sy + 34, 14, frame)
    cv.circle(hx, sy + 34, 6, bytes((232, 201, 143)))
    # Haul truck, bottom left.
    truck = bytes((60, 48, 30))
    cv.rect(sx + 36, sy + sh - 96, 84, 26, truck)
    cv.rect(sx + 96, sy + sh - 112, 34, 42, truck)
    cv.rect(sx + 102, sy + sh - 106, 22, 16, bytes((180, 220, 235)))
    cv.circle(sx + 56, sy + sh - 66, 11, bytes((20, 20, 20)))
    cv.circle(sx + 104, sy + sh - 66, 11, bytes((20, 20, 20)))


def scene_ukraine(cv, sx, sy, sw, sh):
    """Ukraine toll: ruined buildings, smoke, embers."""
    cv.rect(sx, sy, sw, sh, bytes((35, 41, 54)))
    # Ruined skyline.
    bld = bytes((16, 19, 26))
    cv.rect(sx + 20, sy + 110, 90, sh - 110, bld)
    cv.rect(sx + 40, sy + 92, 50, 18, bld)
    cv.rect(sx + 130, sy + 140, 110, sh - 140, bld)
    cv.rect(sx + 150, sy + 122, 40, 18, bld)
    cv.rect(sx + 260, sy + 90, 80, sh - 90, bld)
    cv.rect(sx + 280, sy + 74, 40, 16, bld)
    cv.rect(sx + 360, sy + 150, 96, sh - 150, bld)
    # Lit windows.
    win = bytes((242, 193, 78))
    for wx, wy in ((sx + 38, sy + 130), (sx + 70, sy + 160), (sx + 150, sy + 165),
                   (sx + 200, sy + 190), (sx + 280, sy + 120), (sx + 310, sy + 170),
                   (sx + 380, sy + 180)):
        cv.rect(wx, wy, 10, 12, win)
    # Smoke columns rising from the ruins.
    smoke = bytes((107, 114, 128))
    for cx, cy, r in ((sx + 80, sy + 70, 16), (sx + 100, sy + 42, 12),
                      (sx + 300, sy + 52, 18), (sx + 322, sy + 26, 12),
                      (sx + 410, sy + 110, 14)):
        cv.circle(cx, cy, r, smoke)
    # Embers.
    ember = bytes((226, 110, 40))
    for ex, ey in ((sx + 60, sy + 200), (sx + 170, sy + 220), (sx + 290, sy + 205),
                   (sx + 400, sy + 225), (sx + 240, sy + 240)):
        cv.circle(ex, ey, 4, ember)


def scene_riyadh(cv, sx, sy, sw, sh):
    """Riyadh under threat: night skyline, Al Faisaliah tower, missile."""
    cv.rect(sx, sy, sw, sh, bytes((20, 26, 51)))
    # Stars.
    star = bytes((220, 225, 240))
    for px, py in ((sx + 30, sy + 22), (sx + 90, sy + 40), (sx + 180, sy + 18),
                   (sx + 250, sy + 34), (sx + 330, sy + 20), (sx + 420, sy + 44)):
        cv.rect(px, py, 3, 3, star)
    # Skyline blocks with lit windows.
    blk = bytes((10, 14, 28))
    lit = bytes((242, 200, 90))
    for bx, bw, bh in ((sx + 10, 70, 90), (sx + 95, 56, 120), (sx + 165, 64, 80),
                       (sx + 380, 66, 110), (sx + 320, 48, 70)):
        cv.rect(bx, sy + sh - bh, bw, bh, blk)
        for wy in range(sy + sh - bh + 12, sy + sh - 10, 22):
            for wx in range(bx + 10, bx + bw - 8, 20):
                if (wx + wy) % 3 == 0:
                    cv.rect(wx, wy, 6, 8, lit)
    # Al Faisaliah tower: tall tapered tower with a globe on top.
    tx = sx + 250
    tower = bytes((42, 51, 82))
    cv.triangle(tx - 26, sy + sh, tx - 8, sy + 40, tx + 8, sy + 40, tower)
    cv.triangle(tx + 26, sy + sh, tx + 8, sy + 40, tx - 8, sy + 40, tower)
    cv.rect(tx - 8, sy + 40, 16, 14, tower)
    cv.circle(tx, sy + 28, 15, bytes((217, 179, 108)))
    cv.circle(tx, sy + 28, 15, bytes((160, 120, 50)), fill=False)
    # Missile arc coming in from the upper left, dashed.
    arc = bytes((240, 240, 235))
    for t in range(0, 21):
        f = t / 20.0
        ax = sx + 20 + int(190 * f)
        ay = sy + 18 + int(70 * f * f) + int(30 * f)
        if t % 2 == 0:
            cv.circle(ax, ay, 3, arc)
    # Explosion starburst at the tower top.
    ex, ey = tx + 6, sy + 24
    burst = bytes((255, 190, 60))
    for dx, dy in ((0, -18), (13, -13), (18, 0), (13, 13), (0, 18),
                   (-13, 13), (-18, 0), (-13, -13)):
        cv.line(ex, ey, ex + dx, ey + dy, burst, thick=3)
    cv.circle(ex, ey, 7, bytes((255, 230, 140)))
    # Warning triangle, bottom left.
    wx, wy = sx + 34, sy + sh - 66
    cv.triangle(wx, wy, wx + 44, wy, wx + 22, wy - 40, bytes((240, 200, 40)))
    cv.text(wx + 15, wy - 32, "!", 2, bytes((20, 20, 20)))


# ---------------------------------------------------------------- page
STORIES = [
    {
        "kicker": "UNITED STATES",
        "headline": "HASAN EXECUTED BY FIRING SQUAD",
        "sub": "FORT HOOD KILLER PUT TO DEATH AT 1:17 PM; FIRST US MILITARY EXECUTION SINCE 1961",
        "scene": scene_fort_hood,
    },
    {
        "kicker": "PAKISTAN",
        "headline": "EIGHT HOSTAGES DEAD AT REKO DIQ",
        "sub": "ALL SEVEN GUNMEN KILLED AT BARRICK MINE; AUSTRALIAN AND TWO SOUTH AFRICANS AMONG DEAD",
        "scene": scene_reko_diq,
    },
    {
        "kicker": "UKRAINE",
        "headline": "600,000 RUSSIAN TROOPS KILLED",
        "sub": "MI6 CHIEF AT DOHA FORUM: 1.6 MILLION CASUALTIES IN ALL; 50,000 A MONTH",
        "scene": scene_ukraine,
    },
    {
        "kicker": "YEMEN / SAUDI ARABIA",
        "headline": "COALITION STRIKES AS HOUTHIS THREATEN RIYADH",
        "sub": "HOUTHIS WARN SAUDI AIRSPACE UNSAFE AND NAME AL FAISALIAH TOWER AND ARAMCO HQ",
        "scene": scene_riyadh,
    },
]


def build_page():
    cv = Canvas(W, H, PAPER)
    # Masthead.
    cv.text_centered(26, "THE WORLD TODAY", 6, INK)
    cv.text_centered(84, "SUNDAY, 6 DECEMBER 2026", 3, INK)
    cv.rect(28, 116, W - 56, 4, RULE)
    cv.rect(28, 124, W - 56, 1, RULE)

    # Two-by-two story grid.
    gx, gy = 28, 140
    cell_w = (W - 2 * gx - 16) // 2
    cell_h = (H - 24 - gy - 16) // 2
    scene_h = 255
    for idx, story in enumerate(STORIES):
        col, row = idx % 2, idx // 2
        x = gx + col * (cell_w + 16)
        y = gy + row * (cell_h + 16)
        # Scene box with a thin ink border.
        cv.rect(x - 2, y - 2, cell_w + 4, scene_h + 4, INK)
        story["scene"](cv, x, y, cell_w, scene_h)
        ty = y + scene_h + 12
        cv.text(x, ty, story["kicker"], 2, RED)
        ty += 20
        for line in wrap_text(story["headline"], cell_w, 3):
            cv.text(x, ty, line, 3, INK)
            ty += 26
        ty += 4
        for line in wrap_text(story["sub"], cell_w, 2):
            cv.text(x, ty, line, 2, GREY)
            ty += 18
        # Thin divider under each cell except the last row.
        if row == 0:
            cv.rect(x, y + cell_h - 2, cell_w, 1, RULE)

    # Footer.
    cv.rect(28, H - 44, W - 56, 1, RULE)
    cv.text_centered(H - 34, "FOUR STORIES, VERIFIED FROM MULTIPLE SOURCES - THE WORLD TODAY",
                     2, GREY)
    return cv


# ---------------------------------------------------------------- png
def png_bytes(cv):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        start = y * cv.w * 3
        raw += cv.px[start:start + cv.w * 3]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(build_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
