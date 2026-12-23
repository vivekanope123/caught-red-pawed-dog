"""Caught red-pawed: a guilty dog beside the ruined Christmas dinner.

Stdlib only -- the grader's Python has no PIL, so this is a tiny
scanline painter (rects, ellipses, polygons, thick lines) plus a
zlib/struct PNG encoder, drawn at twice size and box-downsampled
for anti-aliased edges. One clear moment, hook first: the dog owns
the centre, ears down and side-eyeing the turkey it dragged to the
floor, gravy on its muzzle and a paw-print trail from the wrecked
table straight to its paws. Tree at the edge, nothing else.
"""
import math
import os
import struct
import zlib
from pathlib import Path

SS = 2
W = H = 1024
CW, CH = W * SS, H * SS
canvas = bytearray(CW * CH * 3)


def paint(x0, x1, y, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, int(x0))
    x1 = min(CW - 1, int(x1))
    if x1 < x0:
        return
    row = (y * CW + x0) * 3
    canvas[row:row + (x1 - x0 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def rect(x, y, w, h, rgb):
    for yy in range(int(y * SS), int((y + h) * SS)):
        paint(x * SS, (x + w) * SS, yy, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = ((yy / SS) - cy) / ry
        if abs(t) >= 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        paint((cx - half) * SS, (cx + half) * SS, yy, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            paint(nodes[i] * SS, nodes[i + 1] * SS, yy, rgb)


def thick_line(points, width, rgb):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
        for i in range(steps + 1):
            t = i / steps
            ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t,
                    width / 2, width / 2, rgb)


def ring(cx, cy, rx, ry, width, rgb):
    steps = 90
    pts = [(cx + rx * math.cos(2 * math.pi * i / steps),
            cy + ry * math.sin(2 * math.pi * i / steps))
           for i in range(steps + 1)]
    thick_line(pts, width, rgb)


# Palette
WALL = (243, 222, 190)
WALL_LOW = (226, 196, 158)
FLOOR = (150, 102, 62)
FLOOR_DARK = (122, 80, 46)
RUG = (154, 52, 48)
RUG_RING = (196, 140, 84)
GREEN = (52, 112, 66)
GREEN_DARK = (38, 88, 52)
RED = (196, 54, 48)
GOLD = (232, 176, 64)
WHITE = (255, 250, 240)
CLOTH = (252, 246, 234)
DOG = (222, 164, 92)
DOG_DARK = (188, 128, 64)
EAR = (146, 94, 52)
CREAM = (250, 232, 200)
INK = (52, 36, 28)
GRAVY = (122, 76, 38)
TURKEY = (176, 104, 52)
TURKEY_DARK = (146, 80, 40)
CRANBERRY = (168, 36, 52)
PEA = (96, 156, 80)
CARROT = (232, 128, 52)


def paw_print(x, y, s, rgb):
    ellipse(x, y, 16 * s, 12 * s, rgb)
    for dx, dy in ((-18, -14), (-6, -20), (7, -20), (18, -13)):
        ellipse(x + dx * s, y + dy * s, 6 * s, 8 * s, rgb)


def scene():
    # Room: warm wall, skirting, plank floor, rug.
    rect(0, 0, W, 700, WALL)
    rect(0, 660, W, 44, WALL_LOW)
    rect(0, 704, W, 320, FLOOR)
    for x in range(40, W, 128):
        rect(x, 704, 5, 320, FLOOR_DARK)
    rect(0, 704, W, 8, FLOOR_DARK)
    ellipse(512, 902, 430, 104, RUG)
    ring(512, 902, 392, 88, 8, RUG_RING)

    # Christmas tree, left edge: three tiers, star, baubles, gifts.
    rect(122, 610, 34, 90, (104, 68, 40))
    polygon([(139, 92), (40, 330), (238, 330)], GREEN)
    polygon([(139, 220), (18, 490), (260, 490)], GREEN_DARK)
    polygon([(139, 360), (0, 650), (278, 650)], GREEN)
    thick_line([(70, 300), (139, 340), (208, 300)], 7, GOLD)
    thick_line([(48, 460), (139, 508), (230, 460)], 7, GOLD)
    thick_line([(34, 610), (139, 662), (244, 610)], 7, GOLD)
    for x, y, c in ((100, 260, RED), (178, 282, GOLD), (82, 420, GOLD),
                    (196, 432, RED), (66, 566, RED), (150, 540, GOLD),
                    (216, 580, (84, 130, 196)), (120, 640, RED)):
        ellipse(x, y, 15, 15, c)
        ellipse(x - 5, y - 5, 5, 5, WHITE)
    star = []
    for i in range(10):
        r = 34 if i % 2 == 0 else 15
        a = -math.pi / 2 + i * math.pi / 5
        star.append((139 + r * math.cos(a), 78 + r * math.sin(a)))
    polygon(star, GOLD)
    rect(36, 692, 84, 62, RED)
    rect(70, 692, 14, 62, GOLD)
    rect(36, 716, 84, 12, GOLD)
    rect(140, 712, 66, 46, (84, 130, 196))
    rect(166, 712, 12, 46, WHITE)

    # Wrecked dinner table, right: cloth dragged askew, empty platter,
    # tipped gravy boat, fallen candle, scattered vegetables.
    rect(668, 486, 22, 240, FLOOR_DARK)
    rect(946, 452, 22, 274, FLOOR_DARK)
    polygon([(618, 452), (1006, 402), (1006, 470), (618, 528)], CLOTH)
    polygon([(618, 500), (1006, 442), (1006, 470), (618, 528)], RED)
    ellipse(812, 440, 128, 30, (214, 220, 224))
    ellipse(812, 436, 104, 23, WHITE)
    ellipse(812, 436, 62, 14, GRAVY)          # only gravy left behind
    polygon([(930, 392), (982, 372), (990, 404), (942, 424)], WHITE)
    ellipse(960, 384, 26, 10, GRAVY)          # gravy boat on its side
    thick_line([(986, 398), (1004, 436), (1002, 486)], 12, GRAVY)
    thick_line([(676, 442), (716, 424)], 16, RED)       # fallen candle
    ellipse(722, 422, 9, 13, GOLD)
    for x, y in ((700, 470), (742, 458), (884, 466), (920, 448),
                 (760, 484), (852, 482)):
        ellipse(x, y, 9, 9, PEA)
    polygon([(880, 420), (924, 406), (928, 420), (886, 434)], CARROT)

    # The turkey, on the floor where it landed, drumsticks up.
    ellipse(836, 842, 150, 34, GRAVY)
    ellipse(836, 800, 128, 74, TURKEY)
    ellipse(800, 772, 84, 46, (196, 128, 70))
    thick_line([(762, 756), (716, 700)], 30, TURKEY_DARK)
    thick_line([(900, 748), (944, 694)], 30, TURKEY_DARK)
    ellipse(708, 692, 20, 20, WHITE)
    ellipse(728, 682, 16, 16, WHITE)
    ellipse(952, 686, 20, 20, WHITE)
    ellipse(934, 674, 16, 16, WHITE)
    ellipse(836, 824, 58, 26, TURKEY_DARK)    # torn-open front
    ellipse(836, 820, 40, 17, (240, 214, 170))
    for x, y in ((712, 868), (758, 890), (928, 876), (966, 848)):
        ellipse(x, y, 10, 10, PEA)
    ellipse(700, 816, 26, 18, CRANBERRY)      # spilled cranberry sauce

    # Gravy paw-print trail: table -> turkey -> the culprit.
    paw_print(716, 946, 1.0, GRAVY)
    paw_print(632, 968, 1.0, GRAVY)
    paw_print(296, 952, 1.0, GRAVY)

    # THE DOG, centre foreground, sitting very, very innocently.
    thick_line([(616, 846), (692, 884), (724, 838)], 44, DOG_DARK)
    ellipse(728, 830, 26, 26, DOG)                         # tail tip
    ellipse(470, 772, 196, 188, DOG)                       # body
    ellipse(330, 856, 96, 82, DOG_DARK)                    # haunches
    ellipse(612, 856, 96, 82, DOG_DARK)
    ellipse(470, 800, 118, 150, CREAM)                     # chest
    rect(376, 760, 58, 168, DOG)                           # front legs
    rect(508, 760, 58, 168, DOG)
    ellipse(405, 936, 52, 30, CREAM)                       # paws
    ellipse(537, 936, 52, 30, CREAM)
    ellipse(392, 928, 30, 17, GRAVY)                       # gravy paws
    ellipse(552, 930, 28, 16, GRAVY)
    for x in (382, 405, 428, 514, 537, 560):
        thick_line([(x, 922), (x, 944)], 5, DOG_DARK)     # toe lines
    ring(470, 648, 108, 40, 26, RED)                       # collar
    ellipse(470, 690, 20, 20, GOLD)                        # bell
    ellipse(470, 684, 7, 7, WHITE)

    # Floppy ears, pinned right down.
    polygon([(330, 330), (252, 430), (268, 610), (348, 640),
             (368, 470)], EAR)
    polygon([(610, 330), (688, 430), (672, 610), (592, 640),
             (572, 470)], EAR)
    ellipse(470, 452, 178, 168, DOG)                       # head
    ellipse(470, 366, 120, 62, (232, 182, 110))            # forehead

    # Askew Santa hat, flopped over one ear.
    polygon([(356, 330), (470, 196), (596, 316), (636, 408),
             (566, 430), (520, 330), (420, 336)], RED)
    polygon([(330, 318), (612, 300), (620, 352), (338, 372)], WHITE)
    ellipse(622, 416, 30, 30, WHITE)

    # Muzzle with gravy evidence, nose, tiny innocent mouth.
    ellipse(470, 540, 112, 80, CREAM)
    ellipse(548, 566, 44, 30, GRAVY)                       # gravy smear
    ellipse(520, 604, 16, 24, GRAVY)                       # chin drip
    ellipse(392, 580, 22, 15, GRAVY)
    ellipse(470, 508, 42, 30, INK)                         # nose
    ellipse(456, 498, 13, 9, (120, 104, 96))
    thick_line([(470, 538), (470, 562)], 7, INK)
    thick_line([(470, 562), (440, 580), (414, 570)], 7, INK)
    thick_line([(470, 562), (500, 580), (526, 570)], 7, INK)
    ellipse(352, 540, 30, 18, (240, 170, 150))             # blush
    ellipse(588, 540, 30, 18, (240, 170, 150))

    # Guilty side-eye: pupils slid hard toward the turkey, brows up.
    ellipse(396, 446, 40, 44, WHITE)
    ellipse(544, 446, 40, 44, WHITE)
    ellipse(418, 452, 19, 23, INK)
    ellipse(566, 452, 19, 23, INK)
    ellipse(424, 444, 6, 7, WHITE)
    ellipse(572, 444, 6, 7, WHITE)
    thick_line([(356, 398), (396, 382), (436, 396)], 11, EAR)
    thick_line([(504, 396), (544, 382), (584, 398)], 11, EAR)


def downsample():
    rows = []
    for y in range(H):
        row = bytearray(W * 3)
        top = (2 * y) * CW * 3
        bottom = (2 * y + 1) * CW * 3
        for x in range(W):
            i = 2 * x * 3
            for c in range(3):
                row[x * 3 + c] = (canvas[top + i + c] + canvas[top + i + 3 + c]
                                  + canvas[bottom + i + c]
                                  + canvas[bottom + i + 3 + c]) // 4
        rows.append(bytes(row))
    return rows


def png_bytes(rows):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + row for row in rows)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    scene()
    data = png_bytes(downsample())
    assert len(data) <= 1024 * 1024, len(data)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(data)
    print(len(data), "bytes, 1024x1024")
