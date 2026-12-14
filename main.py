#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Pure standard library: a tiny scanline rasteriser paints the scene and a
zlib PNG encoder writes /output/entry.png (1024x1024). No assets, no fonts,
no network -- every shape below is drawn from coordinates in this file.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def put(x, y, col, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = col
        else:
            buf[i] = int(buf[i] * (1 - a) + col[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + col[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + col[2] * a)


def rect(x0, y0, x1, y1, col, a=1.0):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    for y in range(max(0, int(y0)), min(H, int(y1))):
        for x in range(x0, x1):
            put(x, y, col, a)


def ellipse(cx, cy, rx, ry, col, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - dx), int(cx + dx) + 1):
            put(x, y, col, a)


def circle(cx, cy, r, col, a=1.0):
    ellipse(cx, cy, r, r, col, a)


def rrect(x0, y0, x1, y1, r, col, a=1.0):
    rect(x0 + r, y0, x1 - r, y1, col, a)
    rect(x0, y0 + r, x1, y1 - r, col, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, col, a)


def polygon(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, col, a)


def line(p, q, width, col, a=1.0):
    steps = max(2, int(math.hypot(q[0] - p[0], q[1] - p[1]) * 1.5))
    for i in range(steps + 1):
        t = i / steps
        circle(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
               width / 2, col, a)


def arc(cx, cy, rx, ry, a0, a1, width, col, alpha=1.0):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            line(prev, p, width, col, alpha)
        prev = p


def star(cx, cy, r, col):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((cx + rad * math.cos(ang), cy - rad * math.sin(ang)))
    polygon(pts, col)


def heart(cx, cy, s, col, a=1.0):
    circle(cx - s * 0.45, cy - s * 0.25, s * 0.52, col, a)
    circle(cx + s * 0.45, cy - s * 0.25, s * 0.52, col, a)
    polygon([(cx - s * 0.92, cy - s * 0.05), (cx + s * 0.92, cy - s * 0.05),
             (cx, cy + s)], col, a)


def puff(cx, cy, r, a=0.85):
    for dx, dy, rr in ((-0.55, 0.15, 0.62), (0.0, -0.25, 0.8),
                       (0.55, 0.15, 0.62), (0.0, 0.3, 0.7)):
        circle(cx + dx * r, cy + dy * r, rr * r, (255, 252, 246), a)


def speckle(rng, cx, cy, rx, ry, n, rmax, col=(255, 253, 248), a=0.9):
    for _ in range(n):
        ang = rng.uniform(0, 2 * math.pi)
        d = math.sqrt(rng.uniform(0, 1))
        circle(cx + rx * d * math.cos(ang), cy + ry * d * math.sin(ang),
               rng.uniform(2, rmax), col, a)


# ---------------------------------------------------------------- palette
CREAM = (255, 243, 222)
TEAL = (64, 145, 140)
TEAL_D = (38, 96, 96)
MINT = (196, 232, 214)
SCREEN = (34, 66, 70)
AMBER = (255, 190, 64)
PINK = (255, 138, 150)
CRUST = (196, 116, 44)
CRUST_D = (150, 76, 28)
CRUMB = (246, 205, 140)
WOOD = (168, 106, 62)
WOOD_D = (128, 76, 42)
FLOUR = (255, 253, 248)


def kitchen():
    for y in range(H):  # warm wall gradient
        t = y / H
        rect(0, y, W, y + 1, (int(255 - 18 * t), int(222 - 44 * t),
                              int(178 - 52 * t)))
    # sunlit window, left
    rrect(52, 84, 308, 446, 26, (255, 250, 238))
    rrect(72, 104, 288, 426, 18, (255, 232, 178))
    circle(238, 168, 42, (255, 205, 92))
    ellipse(150, 408, 78, 30, (255, 196, 130))
    ellipse(238, 414, 52, 24, (248, 176, 112))
    rect(172, 104, 188, 426, (255, 250, 238))
    rect(72, 256, 288, 272, (255, 250, 238))
    polygon([(308, 446), (560, 800), (300, 800), (90, 446)],
            (255, 240, 200), 0.16)  # light shaft
    # shelf with jars, right
    rect(700, 196, 982, 216, WOOD)
    rect(700, 216, 982, 226, WOOD_D)
    for x, h, col in ((724, 74, (240, 170, 110)), (792, 96, (170, 205, 190)),
                      (868, 66, (246, 214, 160)), (922, 86, (225, 150, 130))):
        rrect(x, 196 - h, x + 48, 196, 10, col)
        rect(x + 4, 196 - h - 12, x + 44, 196 - h, WOOD_D)
    # bunting across the top
    cols = [(255, 138, 150), (255, 196, 92), (140, 205, 180), (255, 170, 120)]
    prev = (330, 46)
    for i in range(9):
        x = 330 + i * 46
        y = 46 + 26 * math.sin(i / 8 * math.pi)
        line(prev, (x, y), 4, (150, 96, 64))
        polygon([(x - 16, y + 2), (x + 16, y + 2), (x, y + 40)], cols[i % 4])
        prev = (x, y)
    # hanging pan, far right
    line((946, 250), (946, 300), 8, (110, 110, 116))
    circle(946, 348, 52, (120, 124, 132))
    circle(946, 348, 40, (96, 100, 108))
    # counter
    rect(0, 806, W, H, (146, 90, 54))
    rect(0, 788, W, 822, (196, 134, 80))
    rect(0, 822, W, 836, WOOD_D)
    for x in range(40, W, 128):
        rect(x, 850, x + 6, 1000, (132, 80, 48), 0.6)
    ellipse(512, 884, 330, 34, (110, 64, 36), 0.35)  # robot shadow


def loaf_and_board():
    # arms first (behind board): sleeves up and out, straining
    line((372, 696), (262, 400), 60, TEAL)
    line((652, 696), (762, 364), 60, TEAL)
    # tremble marks: this loaf is HEAVY
    for tx, ty in ((212, 470), (812, 438)):
        arc(tx, ty, 26, 40, math.pi * 0.65, math.pi * 1.35, 7, TEAL_D, 0.55)
        arc(tx + (18 if tx < 512 else -18), ty, 26, 40,
            math.pi * 0.65, math.pi * 1.35, 7, TEAL_D, 0.35)
    # tilted board, sagging to the right, ends clear of the loaf
    polygon([(150, 374), (862, 292), (890, 342), (178, 430)], WOOD_D)
    polygon([(150, 360), (862, 278), (890, 328), (178, 416)], WOOD)
    line((205, 378), (845, 302), 5, (196, 140, 86))
    line((225, 398), (852, 320), 5, (146, 92, 52))
    # the loaf: tall proud dome, right side slumping off the board
    ellipse(452, 252, 232, 128, CRUST_D)
    ellipse(452, 240, 224, 122, CRUST)
    ellipse(452, 316, 224, 52, CRUST)           # flat baked base
    ellipse(706, 300, 92, 96, CRUST_D)          # sagging overhang
    ellipse(700, 292, 84, 90, CRUST)
    ellipse(716, 386, 40, 42, CRUST)            # drip of dough below board
    ellipse(724, 420, 20, 24, CRUST)
    ellipse(420, 206, 178, 84, (222, 150, 76))
    ellipse(388, 178, 126, 54, (238, 178, 102))
    ellipse(676, 262, 56, 62, (222, 150, 76))
    # scoring slashes opening pale, diagonal like a real boule
    for cx, cy, s in ((330, 222, 1.0), (462, 184, 1.15), (584, 204, 0.9)):
        arc(cx, cy, 46 * s, 26 * s, math.pi * 1.1, math.pi * 1.75, 16, CRUMB)
        arc(cx, cy + 6, 46 * s, 26 * s, math.pi * 1.18, math.pi * 1.68, 6,
             (255, 236, 196))
    # hands gripping under the board edge
    for hx, hy in ((262, 398), (762, 362)):
        circle(hx, hy, 34, MINT)
        for dx in (-18, 0, 18):
            circle(hx + dx, hy - 28, 11, MINT)
    # flour dusting on the crust: soft patches, not polka dots
    rng = random.Random(7)
    for cx, cy in ((360, 180), (540, 160), (650, 240)):
        ellipse(cx, cy, 52, 20, FLOUR, 0.18)
    speckle(rng, 470, 220, 200, 66, 42, 5)
    speckle(rng, 700, 300, 62, 60, 20, 5)


def robot():
    # feet peeking under the apron
    ellipse(448, 878, 52, 22, TEAL_D)
    ellipse(580, 878, 52, 22, TEAL_D)
    # body + apron
    rrect(372, 668, 652, 872, 58, TEAL)
    polygon([(452, 690), (572, 690), (606, 862), (418, 862)], CREAM)
    rect(452, 690, 572, 716, (255, 250, 238))
    rrect(472, 786, 552, 846, 14, (250, 238, 214))
    heart(512, 752, 26, PINK)
    line((452, 692), (420, 650), 14, CREAM)   # apron straps
    line((572, 692), (604, 650), 14, CREAM)
    # ears / side dials
    circle(292, 552, 40, TEAL)
    circle(292, 552, 24, AMBER)
    circle(732, 552, 40, TEAL)
    circle(732, 552, 24, AMBER)
    # head
    rrect(306, 414, 718, 702, 104, TEAL_D)
    rrect(296, 402, 708, 690, 104, MINT)
    ellipse(420, 452, 150, 40, (226, 246, 232), 0.8)  # sheen
    # tiny chef hat, knocked sideways by the flour fight
    polygon([(356, 428), (452, 404), (462, 448), (366, 468)], (255, 252, 244))
    puff(408, 398, 44, 0.98)
    ellipse(408, 424, 58, 20, FLOUR, 0.55)
    # face screen
    rrect(348, 452, 656, 648, 78, SCREEN)
    ellipse(440, 492, 120, 30, (90, 140, 140), 0.35)
    # left eye: squinting with pride; right eye: big, glowing, hopeful
    arc(446, 556, 44, 34, math.pi * 1.12, math.pi * 1.88, 17, AMBER)
    circle(572, 540, 40, AMBER, 0.28)
    circle(572, 540, 30, AMBER)
    circle(562, 529, 11, (255, 246, 214))
    circle(584, 552, 5, (255, 246, 214))
    # blush + open delighted mouth
    ellipse(408, 600, 36, 20, PINK, 0.75)
    ellipse(606, 600, 36, 20, PINK, 0.75)
    ellipse(512, 604, 36, 30, (122, 44, 52))
    ellipse(512, 622, 25, 13, (255, 130, 140))
    ellipse(512, 582, 36, 12, SCREEN)  # flatten the top into a grin
    # flour: white smears on head, screen corner and apron
    rng = random.Random(11)
    speckle(rng, 560, 430, 110, 26, 30, 9)
    speckle(rng, 640, 470, 52, 40, 22, 8)
    ellipse(470, 800, 44, 34, FLOUR, 0.55)
    speckle(rng, 512, 790, 78, 62, 30, 7)
    ellipse(636, 640, 34, 20, FLOUR, 0.85)   # cheek smear
    ellipse(372, 500, 26, 44, FLOUR, 0.7)


def props():
    # tipped flour sack, right, spilling
    polygon([(782, 884), (806, 714), (902, 690), (950, 884)], (214, 178, 128))
    polygon([(806, 714), (902, 690), (922, 744), (826, 766)], (196, 158, 108))
    ellipse(866, 800, 44, 44, CREAM)
    heart(866, 798, 20, (214, 140, 90))
    ellipse(790, 892, 110, 24, FLOUR)
    ellipse(740, 884, 60, 18, FLOUR, 0.9)
    puff(812, 700, 46, 0.8)
    # mixing bowl + eggs, left
    polygon([(96, 796), (292, 796), (258, 876), (130, 876)], (222, 120, 110))
    ellipse(194, 796, 98, 20, (246, 170, 150))
    ellipse(194, 792, 84, 15, FLOUR)
    line((252, 792), (316, 716), 13, WOOD)
    circle(322, 710, 17, WOOD)
    for ex, ey in ((86, 884), (132, 896)):
        ellipse(ex, ey, 24, 30, (255, 246, 230))
    # rolling pin resting front-left
    line((120, 946), (330, 918), 34, (226, 188, 140))
    line((92, 950), (122, 946), 16, WOOD_D)
    line((328, 918), (360, 914), 16, WOOD_D)
    # flour footprints + cloud puffs + sparkles: the punchline air
    rng = random.Random(23)
    speckle(rng, 512, 900, 300, 26, 70, 6)
    puff(238, 330, 52, 0.75)
    puff(806, 238, 44, 0.7)
    puff(668, 428, 36, 0.65)
    for sx, sy, sr in ((176, 210, 26), (858, 452, 22), (700, 128, 20),
                       (120, 560, 18), (902, 600, 16)):
        star(sx, sy, sr, (255, 205, 92))
    heart(238, 470, 18, PINK, 0.9)
    heart(800, 540, 15, PINK, 0.85)


def save_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    kitchen()
    loaf_and_board()
    robot()
    props()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        size = save_png(out)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        size = save_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
