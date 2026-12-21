#!/usr/bin/env python3
"""One Image: Rain Starts the Second the Laundry Goes Out.

A single 1024x1024 PNG drawn with the Python standard library only.
Scene: a sunny backyard split in two — bright sun on the left half, one
small dark rain cloud parked directly over the clothesline on the right.
Fresh laundry hangs on the line; the first fat raindrops are falling,
one shirt is already spotted wet, and the owner steps out of the back
door with the empty basket, face in disbelief: the sky waited for this
exact moment.

Deterministic: no randomness at all. Writes entry.png to
MAKEFUN_OUTPUT_DIR (default ".").
"""

import binascii
import os
import struct
import zlib
from math import cos, pi, sin, sqrt

W = 1024
H = 1024


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)

    def span(self, y, x0, x1, c):
        """Fill a horizontal run on row y with colour tuple c."""
        if y < 0 or y >= self.h:
            return
        x0 = max(0, x0)
        x1 = min(self.w, x1)
        if x1 <= x0:
            return
        n = x1 - x0
        i = (y * self.w + x0) * 3
        self.buf[i:i + n * 3] = bytes(c) * n

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def disc(self, cx, cy, r, c):
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int(sqrt(max(0, r * r - dy * dy)))
            self.span(cy + dy, cx - dx, cx + dx + 1, c)

    def ellipse(self, cx, cy, rx, ry, c):
        rx = int(rx)
        ry = int(ry)
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * sqrt(max(0.0, t)))
            self.span(cy + dy, cx - dx, cx + dx + 1, c)

    def poly(self, pts, c):
        """Scanline polygon fill (pts: list of (x, y))."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        y0 = max(0, min(ys))
        y1 = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if y1p == y2p:
                    continue
                if (y >= min(y1p, y2p)) and (y < max(y1p, y2p)):
                    t = (y - y1p) / float(y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            if len(xs) >= 2:
                xs.sort()
                for k in range(0, len(xs) - 1, 2):
                    self.span(y, int(xs[k]), int(xs[k + 1]) + 1, c)

    def line(self, x0, y0, x1, y1, w, c):
        """Thick line drawn as a chain of discs."""
        dx = x1 - x0
        dy = y1 - y0
        steps = int(max(abs(dx), abs(dy))) + 1
        r = max(1, w // 2)
        for s in range(steps + 1):
            t = s / float(steps)
            self.disc(int(x0 + dx * t), int(y0 + dy * t), r, c)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- palette
SKY_SUN_TOP = (110, 196, 245)
SKY_SUN_BOT = (205, 238, 252)
SKY_RAIN_TOP = (96, 106, 124)
SKY_RAIN_BOT = (146, 156, 172)
SUN = (255, 214, 64)
SUN_CORE = (255, 236, 150)
CLOUD_DARK = (62, 70, 88)
CLOUD_MID = (88, 98, 120)
CLOUD_LITE = (120, 130, 152)
FENCE = (176, 138, 92)
FENCE_DARK = (150, 114, 72)
GRASS_SUN = (116, 196, 92)
GRASS_SUN_BOT = (74, 158, 66)
GRASS_RAIN = (66, 112, 70)
GRASS_RAIN_BOT = (48, 88, 56)
POLE = (122, 88, 52)
LINE_C = (58, 48, 40)
SHEET = (252, 252, 248)
SHEET_SHADE = (214, 222, 232)
SHIRT_YELLOW = (250, 200, 60)
SHIRT_RED = (226, 74, 66)
SHIRT_BLUE = (66, 130, 226)
WET = (70, 96, 130)
DROP = (120, 190, 245)
DROP_LITE = (190, 228, 252)
SKIN = (238, 196, 158)
HAIR = (52, 38, 28)
TEAL = (36, 148, 138)
PANTS = (58, 74, 110)
WALL = (232, 204, 164)
DOOR = (128, 74, 44)
BASKET = (198, 150, 84)
BASKET_DARK = (158, 112, 56)
PUDDLE = (150, 186, 214)


# ---------------------------------------------------------------- scene
def draw():
    cv = Canvas(W, H)

    # --- sky: sunny left, rainy right, soft blend band x 500..640
    for y in range(0, 690):
        t = y / 689.0
        left = lerp(SKY_SUN_TOP, SKY_SUN_BOT, t)
        right = lerp(SKY_RAIN_TOP, SKY_RAIN_BOT, t)
        cv.span(y, 0, 500, left)
        cv.span(y, 640, W, right)
        for x in range(500, 640):
            cv.px(x, y, lerp(left, right, (x - 500) / 140.0))

    # --- sun, top left, with 8 rays
    sx, sy = 168, 148
    for k in range(8):
        a = k * pi / 4.0
        x0 = int(sx + 102 * sin(a))
        y0 = int(sy - 102 * cos(a))
        x1 = int(sx + 152 * sin(a))
        y1 = int(sy - 152 * cos(a))
        cv.line(x0, y0, x1, y1, 12, SUN)
    cv.disc(sx, sy, 88, SUN)
    cv.disc(sx, sy, 70, SUN_CORE)

    # --- dark rain cloud parked over the line, right side
    for (cx, cy, rx, ry, col) in [
        (700, 170, 150, 78, CLOUD_DARK),
        (820, 150, 130, 88, CLOUD_DARK),
        (920, 190, 110, 66, CLOUD_DARK),
        (620, 200, 100, 56, CLOUD_MID),
        (760, 120, 110, 60, CLOUD_MID),
        (700, 140, 90, 48, CLOUD_LITE),
        (840, 130, 80, 42, CLOUD_LITE),
    ]:
        cv.ellipse(cx, cy, rx, ry, col)
    # flat dark belly of the cloud
    cv.poly([(560, 210), (960, 210), (940, 250), (580, 250)], CLOUD_DARK)

    # --- fence behind the line
    for y in range(560, 690):
        t = (y - 560) / 130.0
        col = lerp(FENCE, FENCE_DARK, t)
        cv.span(y, 0, W, col)
    # fence posts
    for px0 in (60, 300, 540, 780, 980):
        for y in range(548, 690):
            cv.span(y, px0, px0 + 16, FENCE_DARK)
    # plank seams
    for y in (596, 632, 668):
        cv.span(y, 0, W, FENCE_DARK)

    # --- grass with the sun/shade split (bright left, dark right)
    for y in range(690, H):
        t = (y - 690) / 334.0
        left = lerp(GRASS_SUN, GRASS_SUN_BOT, t)
        right = lerp(GRASS_RAIN, GRASS_RAIN_BOT, t)
        cv.span(y, 0, 620, left)
        cv.span(y, 620, W, right)
    # slanted shade edge: a darker wedge creeping from the rain side
    cv.poly([(640, 690), (1024, 690), (1024, 1024), (760, 1024)], (58, 100, 62))

    # --- house wall + back door, bottom right
    cv.poly([(806, 470), (1024, 470), (1024, 1024), (806, 1024)], WALL)
    cv.poly([(806, 470), (1024, 470), (1024, 500), (806, 500)], (210, 178, 134))
    # door, ajar-open dark frame with warm light inside
    cv.poly([(862, 540), (976, 540), (976, 940), (862, 940)], (96, 58, 36))
    cv.poly([(876, 556), (962, 556), (962, 940), (876, 940)], (250, 214, 140))
    cv.poly([(890, 580), (948, 580), (948, 700), (890, 700)], DOOR)
    cv.poly([(890, 730), (948, 730), (948, 900), (890, 900)], DOOR)
    cv.disc(940, 740, 7, (255, 220, 120))

    # --- puddle under the line, right side, with ripples
    cv.ellipse(700, 962, 150, 30, PUDDLE)
    cv.ellipse(700, 962, 118, 22, (132, 172, 204))
    cv.ellipse(700, 962, 84, 15, PUDDLE)
    cv.ellipse(760, 950, 46, 10, (132, 172, 204))
    cv.ellipse(760, 950, 30, 6, PUDDLE)

    # --- clothesline poles + sagging line
    for px0 in (86, 936):
        for y in range(330, 700):
            cv.span(y, px0, px0 + 14, POLE)
        cv.disc(px0 + 7, 326, 11, POLE)
    # sagging line: y = 352 + 52*sin(pi*u)
    prev = None
    for x in range(93, 944, 6):
        u = (x - 93) / 851.0
        y = int(352 + 52 * sin(pi * u))
        if prev is not None:
            cv.line(prev[0], prev[1], x, y, 5, LINE_C)
        prev = (x, y)

    def line_y(x):
        u = (x - 93) / 851.0
        return int(352 + 52 * sin(pi * u))

    # --- laundry on the line
    # yellow shirt, sunny side
    cv.poly([(140, line_y(150)), (268, line_y(258)), (268, 520), (140, 520)],
            SHIRT_YELLOW)
    cv.poly([(140, line_y(150)), (104, 470), (140, 480)], SHIRT_YELLOW)
    cv.poly([(268, line_y(258)), (304, 470), (268, 480)], SHIRT_YELLOW)
    cv.line(150, 420, 258, 420, 4, (214, 168, 40))
    # pegs on the yellow shirt
    cv.span(line_y(150) - 8, 148, 160, (120, 84, 48))
    cv.span(line_y(258) - 8, 250, 262, (120, 84, 48))

    # big white sheet, billowing, centre
    cv.poly([(322, line_y(330)), (566, line_y(558)), (578, 606), (540, 622),
             (478, 604), (428, 622), (380, 604), (332, 620), (306, 592)],
            SHEET)
    # sheet shading: soft fold shadows
    cv.poly([(520, line_y(530)), (566, line_y(558)), (578, 606), (540, 622),
             (520, 560)], SHEET_SHADE)
    cv.poly([(330, line_y(340)), (360, line_y(360)), (352, 600), (332, 620),
             (306, 592)], SHEET_SHADE)
    cv.line(360, 420, 352, 600, 5, (226, 232, 240))
    cv.line(480, 430, 478, 604, 5, (226, 232, 240))
    # a fat drop splashing on the sheet + wet spots
    cv.disc(500, 520, 12, DROP)
    cv.disc(496, 516, 5, DROP_LITE)
    cv.disc(430, 560, 9, (170, 200, 224))
    cv.disc(545, 470, 8, (170, 200, 224))

    # red shirt, under the cloud — already spotted wet
    cv.poly([(604, line_y(612)), (726, line_y(718)), (726, 540), (604, 540)],
            SHIRT_RED)
    cv.poly([(604, line_y(612)), (572, 480), (604, 490)], SHIRT_RED)
    cv.poly([(726, line_y(718)), (758, 480), (726, 490)], SHIRT_RED)
    for (sx2, sy2, r2) in [(640, 430, 14), (690, 470, 18), (660, 500, 11),
                           (710, 420, 9), (620, 490, 10)]:
        cv.disc(sx2, sy2, r2, WET)
        cv.disc(sx2 - 3, sy2 - 3, max(2, r2 // 3), (110, 140, 172))
    cv.span(line_y(612) - 8, 612, 624, (120, 84, 48))
    cv.span(line_y(718) - 8, 708, 720, (120, 84, 48))

    # blue shirt, far right
    cv.poly([(776, line_y(784)), (872, line_y(864)), (872, 520), (776, 520)],
            SHIRT_BLUE)
    cv.poly([(776, line_y(784)), (744, 460), (776, 470)], SHIRT_BLUE)
    cv.poly([(872, line_y(864)), (904, 460), (872, 470)], SHIRT_BLUE)
    cv.line(786, 420, 862, 420, 4, (48, 102, 190))

    # socks on pegs between the sheet and the red shirt
    cv.poly([(584, line_y(588)), (606, line_y(600)), (606, 470), (584, 470)],
            (240, 120, 150))
    cv.poly([(742, line_y(746)), (764, line_y(758)), (764, 470), (742, 470)],
            (250, 240, 220))
    cv.span(line_y(588) - 8, 588, 602, (120, 84, 48))
    cv.span(line_y(746) - 8, 746, 760, (120, 84, 48))

    # --- the first fat raindrops, slanting under the cloud
    def drop(cx, cy, s):
        # fat teardrop: round body + pointed tip, slanted right
        cv.ellipse(cx + 2, cy, int(s * 0.62), int(s * 0.85), DROP)
        cv.poly([(cx - int(s * 0.5), cy - int(s * 0.4)),
                 (cx + int(s * 0.5), cy - int(s * 0.4)),
                 (cx + int(s * 0.9), cy - int(s * 1.5))], DROP)
        cv.disc(cx - 2, cy - 2, max(2, int(s * 0.28)), DROP_LITE)

    drops = [
        (640, 300, 19), (720, 330, 24), (800, 300, 18), (880, 340, 23),
        (680, 400, 22), (760, 430, 26), (840, 400, 19), (920, 430, 24),
        (620, 500, 18), (700, 540, 23), (790, 520, 19), (870, 540, 22),
        (660, 620, 17), (740, 650, 20), (830, 630, 18), (910, 660, 20),
        (600, 350, 16), (950, 300, 17), (700, 700, 18), (820, 720, 19),
        (580, 450, 15), (960, 500, 16), (640, 760, 17), (780, 780, 16),
        # two extra fat drops landing right on the sheet's edge
        (560, 380, 24), (330, 420, 22),
    ]
    for (dx, dy, ds) in drops:
        drop(dx, dy, ds)
    # a few drops bouncing off the puddle
    cv.line(700, 930, 706, 912, 5, DROP)
    cv.disc(706, 908, 6, DROP)
    cv.line(760, 922, 766, 906, 5, DROP)
    cv.disc(766, 902, 6, DROP)

    # --- the owner at the back door, mid-step, empty basket, disbelief
    # legs, mid-stride
    cv.poly([(884, 800), (908, 800), (922, 930), (900, 930)], PANTS)
    cv.poly([(884, 800), (908, 800), (868, 920), (848, 912)], PANTS)
    # shoes
    cv.ellipse(912, 936, 16, 8, (40, 32, 26))
    cv.ellipse(852, 918, 16, 8, (40, 32, 26))
    # body, teal shirt
    cv.poly([(868, 690), (924, 690), (936, 806), (856, 806)], TEAL)
    # apron strap
    cv.line(884, 692, 880, 760, 6, (240, 240, 235))
    cv.line(908, 692, 912, 760, 6, (240, 240, 235))
    # raised arm, hand open to the sky
    cv.line(920, 700, 972, 622, 16, TEAL)
    cv.disc(976, 616, 12, SKIN)
    # other arm down, holding the empty basket
    cv.line(872, 700, 830, 800, 16, TEAL)
    cv.disc(828, 806, 11, SKIN)
    # head
    cv.disc(896, 640, 36, SKIN)
    # hair
    cv.ellipse(896, 612, 36, 20, HAIR)
    cv.poly([(860, 622), (932, 622), (928, 600), (864, 600)], HAIR)
    # wide disbelieving eyes
    cv.disc(882, 636, 12, (255, 255, 255))
    cv.disc(912, 636, 12, (255, 255, 255))
    cv.disc(882, 638, 6, (30, 24, 20))
    cv.disc(912, 638, 6, (30, 24, 20))
    # eyebrows shot up
    cv.line(872, 614, 892, 608, 5, HAIR)
    cv.line(902, 608, 922, 614, 5, HAIR)
    # open mouth, small O
    cv.ellipse(897, 666, 11, 14, (90, 30, 26))
    # empty laundry basket, open top showing nothing inside
    cv.poly([(770, 850), (856, 850), (842, 930), (784, 930)], BASKET)
    cv.ellipse(813, 850, 43, 10, BASKET_DARK)
    cv.line(778, 872, 848, 872, 4, BASKET_DARK)
    cv.line(782, 896, 844, 896, 4, BASKET_DARK)
    cv.line(800, 852, 796, 928, 4, BASKET_DARK)
    cv.line(826, 852, 828, 930, 4, BASKET_DARK)

    return cv.buf


# ---------------------------------------------------------------- png out
def write_png(path, buf, w, h):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = w * 3
    for y in range(h):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out_dir, exist_ok=True)
    buf = draw()
    size = write_png(os.path.join(out_dir, "entry.png"), buf, W, H)
    print("wrote entry.png: %d bytes, %dx%d" % (size, W, H))


if __name__ == "__main__":
    main()
