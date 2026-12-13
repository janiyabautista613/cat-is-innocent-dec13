#!/usr/bin/env python3
"""Draw entry.png: an angelic cat, a bitten birthday cake, and a frosting
pawprint trail that leads straight to the suspect.

Pure standard library. The scene is rasterised at 2x with simple scanline
shapes, box-downsampled for anti-aliasing, and encoded as a PNG with zlib.
Run once to (re)create the committed entry.png; main.py only copies it.
"""
import math
import random
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024 * S

# Palette: warm party wall, teal table, orange cat, pink frosting.
INK = (74, 44, 42)
WALL_TOP = (255, 244, 214)
WALL_BOT = (255, 224, 178)
TABLE = (24, 122, 128)
TABLE_DARK = (16, 92, 99)
TABLE_EDGE = (255, 209, 102)
SHADOW = (13, 80, 87)
ORANGE = (245, 146, 52)
ORANGE_DARK = (205, 102, 28)
CREAM = (255, 240, 214)
PINK = (244, 114, 182)
PINK_DARK = (219, 39, 119)
PINK_LIGHT = (251, 207, 232)
MINT = (110, 231, 183)
CHOCO = (120, 72, 48)
SPONGE = (253, 224, 150)
RED = (220, 38, 38)
GOLD = (250, 204, 21)
WHITE = (255, 255, 255)
BLUSH = (253, 164, 175)


class Canvas:
    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def span(self, y, x0, x1, color):
        if y < 0 or y >= H:
            return
        x0 = max(0, int(x0))
        x1 = min(W - 1, int(x1))
        if x1 < x0:
            return
        row = (y * W + x0) * 3
        self.buf[row:row + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)

    def rect(self, x, y, w, h, color):
        for yy in range(int(y * S), int((y + h) * S)):
            self.span(yy, x * S, (x + w) * S - 1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            t = (yy - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * math.sqrt(1 - t * t)
            self.span(yy, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def ring(self, cx, cy, rx, ry, width, color):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        w = width * S
        for yy in range(int(cy - ry - w), int(cy + ry + w) + 1):
            for xx in range(int(cx - rx - w), int(cx + rx + w) + 1):
                if 0 <= xx < W and 0 <= yy < H:
                    d = math.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
                    if abs(d - 1.0) * rx <= w / 2:
                        i = (yy * W + xx) * 3
                        self.buf[i:i + 3] = bytes(color)

    def poly(self, pts, color):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    nodes.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.span(yy, nodes[i], nodes[i + 1], color)

    def line(self, x0, y0, x1, y1, width, color):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(2, int(dist * S / 3))
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)

    def rrect(self, x, y, w, h, r, color):
        self.rect(x + r, y, w - 2 * r, h, color)
        self.rect(x, y + r, w, h - 2 * r, color)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, color)

    def blob(self, cx, cy, r, color, rng, n=9):
        """A lumpy frosting dollop: overlapping circles around a centre."""
        self.circle(cx, cy, r, color)
        for i in range(n):
            a = 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
            d = r * rng.uniform(0.55, 0.85)
            self.circle(cx + d * math.cos(a), cy + d * math.sin(a) * 0.8,
                        r * rng.uniform(0.42, 0.6), color)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def pawprint(c, cx, cy, scale, angle):
    """One frosting pawprint: main pad plus four toes, rotated by angle."""
    ca, sa = math.cos(angle), math.sin(angle)

    def place(dx, dy, rx, ry):
        c.ellipse(cx + (dx * ca - dy * sa) * scale,
                  cy + (dx * sa + dy * ca) * scale,
                  rx * scale, ry * scale, PINK)

    place(0, 12, 26, 19)
    for dx, dy in ((-30, -13), (-10, -24), (10, -24), (30, -13)):
        place(dx, dy, 10.5, 13.5)


def sprinkle(c, cx, cy, rng, spread_x, spread_y, count):
    colors = [RED, (37, 99, 235), (22, 163, 74), GOLD, (147, 51, 234), WHITE]
    for _ in range(count):
        x = cx + rng.uniform(-spread_x, spread_x)
        y = cy + rng.uniform(-spread_y, spread_y)
        a = rng.uniform(0, math.pi)
        c.line(x, y, x + 16 * math.cos(a), y + 16 * math.sin(a),
               6, rng.choice(colors))


def draw():
    c = Canvas()
    rng = random.Random(20261213)

    # --- room -------------------------------------------------------------
    for y in range(720):
        c.rect(0, y, 1024, 1, lerp(WALL_TOP, WALL_BOT, y / 720))
    c.rect(0, 720, 1024, 304, TABLE)
    c.rect(0, 720, 1024, 14, TABLE_EDGE)
    c.rect(0, 734, 1024, 8, TABLE_DARK)

    # party bunting across the top corners
    bunt = [PINK, MINT, GOLD, (96, 165, 250), PINK]
    for side in (0, 1):
        x_start = 0 if side == 0 else 1024
        x_end = 430 if side == 0 else 594
        pts = []
        for i in range(21):
            t = i / 20
            pts.append((x_start + (x_end - x_start) * t,
                        6 + 78 * math.sin(math.pi * t)))
        for i in range(len(pts) - 1):
            c.line(*pts[i], *pts[i + 1], 5, INK)
        for i in range(5):
            t = 0.1 + 0.2 * i
            x = x_start + (x_end - x_start) * t
            y = 6 + 78 * math.sin(math.pi * t)
            c.poly([(x - 34, y), (x + 34, y), (x, y + 62)], bunt[i])

    # sparse confetti on the wall
    for _ in range(46):
        x, y = rng.uniform(20, 1004), rng.uniform(110, 690)
        if 500 < x < 960 and 180 < y < 720:      # keep the cat's halo clean
            continue
        a = rng.uniform(0, math.pi)
        c.line(x, y, x + 18 * math.cos(a), y + 18 * math.sin(a), 7,
               rng.choice(bunt))

    # soft shadows on the table
    c.ellipse(272, 838, 230, 34, SHADOW)
    c.ellipse(722, 940, 235, 36, SHADOW)

    # --- the cake (left), with bite scallops eaten out of its right side --
    # stand
    c.ellipse(272, 812, 205, 26, INK)
    c.ellipse(272, 806, 205, 26, WHITE)
    c.poly([(252, 806), (292, 806), (306, 856), (238, 856)], WHITE)
    c.ellipse(272, 858, 86, 16, INK)
    c.ellipse(272, 854, 86, 16, WHITE)

    tiers = [  # x, y, w, h, body colour, frosting colour
        (82, 612, 380, 178, CHOCO, PINK),
        (122, 492, 300, 132, (253, 186, 116), MINT),
        (162, 382, 220, 122, (253, 205, 211), PINK_LIGHT),
    ]
    for x, y, w, h, body, frost in tiers:
        c.rrect(x - 6, y - 6, w + 12, h + 12, 30, INK)
        c.rrect(x, y, w, h, 26, body)
        # frosting cap with drips
        c.rrect(x, y, w, 44, 22, frost)
        for i in range(7):
            dx = x + 26 + i * (w - 52) / 6
            c.circle(dx, y + 42, rng.uniform(13, 20), frost)
        sprinkle(c, x + w / 2, y + 20, rng, w / 2 - 34, 9, 16)

    # one big bite cut into the right edge of each tier: exposed sponge,
    # a wall-coloured scoop carving the concave notch, ink along the curve
    for bx, by, br in ((456, 672, 46), (416, 554, 40), (376, 446, 34)):
        c.circle(bx - br * 0.45, by, br * 0.85, SPONGE)
        c.circle(bx + br * 0.45, by, br * 0.95,
                 lerp(WALL_TOP, WALL_BOT, min(1.0, by / 720)))
        for i in range(17):
            a = math.radians(112 + i * 8.5)
            c.circle(bx + br * 0.45 + br * 0.95 * math.cos(a),
                     by + br * 0.95 * math.sin(a), 3.5, INK)
    # crumbs under the bites
    for _ in range(14):
        c.circle(rng.uniform(430, 540), rng.uniform(800, 860),
                 rng.uniform(4, 9), SPONGE)

    # candles: two leaning, flames lit; one knocked flat on the table
    for cx, tilt in ((222, -14), (322, 12)):
        c.line(cx, 392, cx + tilt, 316, 17, INK)
        c.line(cx, 392, cx + tilt, 316, 12, (96, 165, 250))
        c.ellipse(cx + tilt, 296, 13, 22, GOLD)
        c.ellipse(cx + tilt, 300, 6, 11, (249, 115, 22))
    c.line(120, 852, 196, 838, 17, INK)
    c.line(120, 852, 196, 838, 12, PINK)
    # cherries that survived
    for cx, cy in ((196, 368), (272, 358)):
        c.circle(cx, cy, 24, INK)
        c.circle(cx, cy, 20, RED)
        c.circle(cx - 7, cy - 7, 6, WHITE)

    # --- frosting pawprint trail across the table front: cake -> cat ------
    for cx, cy, ang in ((292, 930, 0.95), (392, 962, 1.25),
                        (488, 928, 0.9), (566, 966, 1.2)):
        pawprint(c, cx, cy, 0.9, ang)

    # --- the suspect (right) ----------------------------------------------
    cat_x = 724
    # body: a prim pear, cream belly
    c.ellipse(cat_x, 688, 198, 252, INK)
    c.ellipse(cat_x, 688, 190, 244, ORANGE)
    c.ellipse(cat_x, 738, 118, 168, CREAM)
    for sx, sy in ((560, 640), (556, 716), (888, 640), (892, 716)):
        c.line(sx, sy, sx + (26 if sx < cat_x else -26), sy + 12, 15, ORANGE_DARK)

    # tail curled around the front of the belly, tip dipped in frosting
    tail_pts = []
    for i in range(25):
        a = math.radians(168 - i * 6.5)
        tail_pts.append((cat_x + 212 * math.cos(a), 800 + 118 * math.sin(a)))
    for i in range(len(tail_pts) - 1):
        c.line(*tail_pts[i], *tail_pts[i + 1], 56, INK)
    for i in range(len(tail_pts) - 1):
        c.line(*tail_pts[i], *tail_pts[i + 1], 42, ORANGE)
    for i in (5, 11, 17):
        x, y = tail_pts[i]
        c.line(x, y - 16, x + 8, y + 16, 13, ORANGE_DARK)

    # feet, one frosted
    for fx, frosted in ((618, True), (830, False)):
        c.ellipse(fx, 918, 72, 40, INK)
        c.ellipse(fx, 918, 65, 34, ORANGE)
        for tx in (-24, 0, 24):
            c.line(fx + tx, 896, fx + tx, 916, 6, ORANGE_DARK)
        if frosted:
            c.blob(fx - 18, 902, 30, PINK, rng)

    # lowered front paw, primly centred and coated in frosting
    c.line(668, 640, 686, 776, 76, INK)
    c.line(668, 640, 686, 776, 62, ORANGE)
    c.ellipse(688, 794, 48, 40, INK)
    c.blob(688, 788, 42, PINK, rng)

    # ears
    for ex, flip in ((592, -1), (856, 1)):
        c.poly([(ex, 300), (ex + flip * 44, 128), (ex + flip * 128, 238)], INK)
        c.poly([(ex + flip * 14, 282), (ex + flip * 46, 166),
                (ex + flip * 104, 240)], ORANGE)
        c.poly([(ex + flip * 30, 262), (ex + flip * 48, 196),
                (ex + flip * 84, 244)], PINK_LIGHT)

    # head
    c.circle(cat_x, 392, 184, INK)
    c.circle(cat_x, 392, 176, ORANGE)
    # forehead stripes
    for dx in (-56, 0, 56):
        c.line(cat_x + dx, 232, cat_x + dx, 282, 16, ORANGE_DARK)
    for sx, sy, ex, ey in ((566, 400, 606, 412), (882, 400, 842, 412)):
        c.line(sx, sy, ex, ey, 14, ORANGE_DARK)

    # halo, floating a little too proudly
    c.ring(cat_x, 168, 118, 30, 26, (254, 240, 138))
    c.ring(cat_x, 168, 118, 30, 15, GOLD)

    # the missing cherry, worn as a hat
    c.line(806, 226, 838, 178, 7, (22, 101, 52))
    c.circle(798, 238, 36, INK)
    c.circle(798, 238, 31, RED)
    c.circle(786, 226, 9, WHITE)

    # innocent face: huge eyes glancing up and away, brows raised
    for ex in (656, 792):
        c.ellipse(ex, 386, 47, 58, INK)
        c.ellipse(ex, 386, 42, 53, WHITE)
        c.circle(ex - 16, 364, 24, INK)          # pupil, looking away
        c.circle(ex - 24, 354, 8, WHITE)
    # pleading brows: inner ends raised, the picture of innocence
    c.line(610, 316, 700, 294, 11, INK)
    c.line(748, 294, 838, 316, 11, INK)
    c.ellipse(612, 470, 34, 20, BLUSH)
    c.ellipse(836, 470, 34, 20, BLUSH)

    # frosting beard and moustache, with sprinkles caught in it
    c.blob(cat_x, 512, 74, PINK, rng, n=12)
    c.blob(cat_x - 72, 486, 42, PINK, rng)
    c.blob(cat_x + 72, 486, 42, PINK, rng)
    c.blob(cat_x - 30, 578, 34, PINK, rng)       # drips onto the chest
    c.blob(cat_x + 38, 596, 28, PINK, rng)
    sprinkle(c, cat_x, 512, rng, 84, 44, 22)
    c.blob(cat_x + 118, 430, 24, PINK, rng)      # dollop on one cheek

    # nose and a tiny whistling mouth poking through the frosting
    c.poly([(cat_x - 19, 458), (cat_x + 19, 458), (cat_x, 482)], PINK_DARK)
    c.circle(cat_x, 502, 13, INK)
    c.circle(cat_x, 502, 8, (120, 53, 15))

    # whiskers, one carrying a sprinkle
    for wx, wy, ex, ey in ((618, 462, 512, 438), (616, 492, 516, 500),
                           (830, 462, 902, 442), (832, 492, 900, 498)):
        c.line(wx, wy, ex, ey, 6, INK)
    c.line(548, 446, 564, 434, 8, RED)

    # raised paw last, in front of the cheek: taking the oath, pink pad
    # to the viewer, frosting smeared on the wrist
    c.line(848, 636, 924, 482, 80, INK)
    c.line(848, 636, 924, 482, 66, ORANGE)
    c.ellipse(934, 444, 58, 66, INK)
    c.ellipse(934, 444, 51, 59, CREAM)
    c.ellipse(934, 464, 27, 21, PINK_DARK)
    for tx, ty in ((900, 418), (922, 404), (948, 404), (966, 420)):
        c.ellipse(tx, ty, 12, 15, PINK_DARK)
    c.blob(912, 492, 22, PINK, rng)

    return c


def encode_png(c):
    """Box-downsample 2x -> 1024x1024 and write a truecolour PNG."""
    out = bytearray(1024 * 1024 * 3)
    src = c.buf
    for y in range(1024):
        r0 = (2 * y) * W * 3
        r1 = r0 + W * 3
        base = y * 1024 * 3
        for x in range(1024):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = base + 3 * x
            out[j] = (src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2
            out[j + 1] = (src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2
            out[j + 2] = (src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2
    raw = b"".join(b"\x00" + bytes(out[y * 3072:(y + 1) * 3072])
                   for y in range(1024))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


if __name__ == "__main__":
    png = encode_png(draw())
    with open("entry.png", "wb") as fh:
        fh.write(png)
    print(f"entry.png: 1024x1024, {len(png)} bytes")
