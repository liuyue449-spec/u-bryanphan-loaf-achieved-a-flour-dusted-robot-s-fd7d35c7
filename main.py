#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted robot hoists its first lopsided sourdough.

A tiny earnest kitchen robot, apron and cheek dusted white, strains on
tiptoe to hoist a board whose sourdough leans and sags over the low edge.
Pure-stdlib procedural illustration (signed-distance shapes, 1px AA).
Writes entry.png, 1024x1024, to $MAKEFUN_OUTPUT_DIR, else /output,
else ./output. Deterministic, no network, no assets.
"""
import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def mix(c1, c2, t):
    return (c1[0] + (c2[0] - c1[0]) * t,
            c1[1] + (c2[1] - c1[1]) * t,
            c1[2] + (c2[2] - c1[2]) * t)


def shape(bbox, sdf, col, alpha=1.0, grad=None):
    """Fill where sdf(x,y) <= 0 with 1px antialiasing.

    grad=(top_colour, bottom_colour, y_top, y_bottom) shades by row.
    """
    if alpha <= 0:
        return
    x0, y0, x1, y1 = (int(v) for v in bbox)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W - 1, x1), min(H - 1, y1)
    for y in range(y0, y1 + 1):
        if grad:
            c = mix(grad[0], grad[1],
                    clamp((y - grad[2]) / max(1.0, grad[3] - grad[2])))
        else:
            c = col
        cr, cg, cb = c
        base = y * W * 3
        for x in range(x0, x1 + 1):
            d = sdf(x + 0.5, y + 0.5)
            if d < 0.5:
                a = alpha if d <= -0.5 else alpha * (0.5 - d)
                i = base + x * 3
                if a >= 0.999:
                    buf[i], buf[i + 1], buf[i + 2] = int(cr), int(cg), int(cb)
                else:
                    buf[i] = int(buf[i] * (1 - a) + cr * a)
                    buf[i + 1] = int(buf[i + 1] * (1 - a) + cg * a)
                    buf[i + 2] = int(buf[i + 2] * (1 - a) + cb * a)


def ellipse(cx, cy, rx, ry, col, alpha=1.0, grad=None, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = (dx * ca + dy * sa) / rx
        v = (-dx * sa + dy * ca) / ry
        return (math.hypot(u, v) - 1.0) * min(rx, ry)
    ex = math.hypot(rx * ca, ry * sa) + 2
    ey = math.hypot(rx * sa, ry * ca) + 2
    shape((cx - ex, cy - ey, cx + ex, cy + ey), sdf, col, alpha, grad)


def rrect(cx, cy, hw, hh, rad, col, alpha=1.0, grad=None, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = abs(dx * ca + dy * sa) - (hw - rad)
        v = abs(-dx * sa + dy * ca) - (hh - rad)
        return math.hypot(max(u, 0.0), max(v, 0.0)) + min(max(u, v), 0.0) - rad
    ex = abs(hw * ca) + abs(hh * sa) + 2
    ey = abs(hw * sa) + abs(hh * ca) + 2
    shape((cx - ex, cy - ey, cx + ex, cy + ey), sdf, col, alpha, grad)


def capsule(x1, y1, x2, y2, rad, col, alpha=1.0):
    dx, dy = x2 - x1, y2 - y1
    inv = 1.0 / (dx * dx + dy * dy or 1.0)
    def sdf(x, y):
        t = clamp(((x - x1) * dx + (y - y1) * dy) * inv)
        return math.hypot(x - (x1 + dx * t), y - (y1 + dy * t)) - rad
    shape((min(x1, x2) - rad - 2, min(y1, y2) - rad - 2,
           max(x1, x2) + rad + 2, max(y1, y2) + rad + 2), sdf, col, alpha)


def poly(pts, col, alpha=1.0, grad=None):
    n = len(pts)
    def sdf(x, y):
        inside, dmin = False, 1e18
        for i in range(n):
            ax, ay = pts[i]
            bx, by = pts[(i + 1) % n]
            if (ay > y) != (by > y) and x < (bx - ax) * (y - ay) / (by - ay) + ax:
                inside = not inside
            dx, dy = bx - ax, by - ay
            t = clamp(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy or 1.0))
            d = math.hypot(x - (ax + dx * t), y - (ay + dy * t))
            if d < dmin:
                dmin = d
        return -dmin if inside else dmin
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    shape((min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2),
          sdf, col, alpha, grad)


def arc(cx, cy, r, a0, a1, width, col, alpha=1.0):
    steps = max(10, int(abs(a1 - a0) * r / 3))
    prev = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(a), cy + r * math.sin(a))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], width / 2, col, alpha)
        prev = p


def puff(cx, cy, s, alpha=0.85):
    """A soft flour cloud: overlapping pale lobes, flatter than tall."""
    for dx, dy, r in [(-0.72, 0.18, 0.52), (-0.25, -0.28, 0.66),
                      (0.32, -0.22, 0.62), (0.78, 0.16, 0.48), (0.05, 0.3, 0.6)]:
        ellipse(cx + dx * s, cy + dy * s, r * s, r * s * 0.68,
                (255, 252, 244), alpha)


def sparkle(sx, sy, ss, col=(255, 206, 92)):
    poly([(sx, sy - ss), (sx + ss * 0.26, sy - ss * 0.26), (sx + ss, sy),
          (sx + ss * 0.26, sy + ss * 0.26), (sx, sy + ss),
          (sx - ss * 0.26, sy + ss * 0.26), (sx - ss, sy),
          (sx - ss * 0.26, sy - ss * 0.26)], col, 0.95)


def background():
    for y in range(H):
        c = mix((255, 233, 198), (246, 200, 152), y / H)
        buf[y * W * 3:(y + 1) * W * 3] = bytes(
            (int(c[0]), int(c[1]), int(c[2]))) * W
    ellipse(512, 470, 580, 500, (255, 245, 216), 0.5)      # warm halo
    # faint wall tiles behind the counter
    for ty in range(560, 850, 72):
        capsule(30, ty, 994, ty, 2, (238, 196, 152), 0.5)
    for tx in range(90, 1000, 120):
        capsule(tx, 560, tx, 842, 2, (238, 196, 152), 0.35)
    # arched window with morning sun, left
    rrect(168, 330, 112, 178, 88, (255, 250, 232))
    rrect(168, 330, 98, 164, 78, (255, 214, 150),
          grad=((255, 238, 184), (255, 184, 120), 166, 494))
    ellipse(138, 268, 42, 42, (255, 248, 204), 0.95)
    poly([(70, 452), (168, 356), (266, 452), (266, 494), (70, 494)],
         (233, 152, 106), 0.5)
    capsule(168, 170, 168, 490, 6, (198, 124, 80))
    capsule(76, 330, 260, 330, 6, (198, 124, 80))
    rrect(168, 502, 126, 14, 7, (198, 124, 80))            # sill
    # little potted herb on the sill
    poly([(216, 502), (224, 468), (256, 468), (264, 502)], (214, 104, 78))
    for a in (-0.7, -0.25, 0.25, 0.7):
        capsule(240, 470, 240 + 34 * math.sin(a), 470 - 40 * math.cos(a),
                7, (110, 172, 120))
    # shelf with flour jars, right
    rrect(852, 446, 138, 13, 6, (172, 106, 64))
    for jx, jh, jc in [(766, 78, (250, 241, 222)), (838, 100, (246, 216, 172)),
                       (912, 70, (250, 241, 222))]:
        rrect(jx, 446 - jh / 2 - 8, 33, jh / 2, 13, jc)
        rrect(jx, 446 - jh - 14, 35, 10, 5, (198, 124, 80))
        ellipse(jx - 12, 446 - jh / 2 - 14, 8, jh / 3, (255, 255, 255), 0.55)
    # hanging utensils under the shelf
    capsule(798, 460, 798, 512, 5, (150, 98, 64))
    ellipse(798, 530, 17, 22, (226, 170, 110))
    capsule(898, 460, 898, 506, 5, (150, 98, 64))
    arc(898, 532, 24, math.pi * 0.05, math.pi * 0.95, 7, (190, 190, 198))
    # wooden counter
    rrect(512, 942, 560, 118, 28, (186, 118, 72),
          grad=((208, 142, 88), (148, 90, 52), 824, 1024))
    rrect(512, 838, 560, 24, 12, (226, 166, 106))
    for i in range(5):
        capsule(36, 896 + i * 28, 988, 888 + i * 28, 3, (140, 84, 48), 0.32)


def loaf_and_board():
    """Board tilted down to the right; the loaf leans and sags with it."""
    tilt = 0.085
    # board (drawn first, loaf sits on it, hands grip it later)
    rrect(512, 306, 282, 19, 17, (190, 126, 76), rot=tilt)
    rrect(512, 297, 282, 11, 9, (226, 166, 106), rot=tilt)
    capsule(252, 288, 772, 332, 3, (160, 100, 56), 0.5)
    # lopsided sourdough: proud fat shoulder left, long sagging droop right
    ellipse(438, 212, 205, 96, (208, 134, 62),
            grad=((244, 184, 100), (180, 104, 44), 116, 308), rot=0.05)
    ellipse(330, 232, 84, 70, (218, 148, 74),
            grad=((246, 190, 108), (190, 116, 52), 162, 302), rot=-0.25)
    ellipse(622, 240, 118, 74, (198, 122, 54),
            grad=((236, 168, 88), (168, 96, 40), 166, 314), rot=0.32)
    ellipse(716, 296, 58, 54, (188, 112, 50), rot=0.55)    # droop over edge
    ellipse(742, 338, 34, 42, (178, 104, 46), rot=0.3)     # sagging lip
    # glossy crust highlight + dark baked rim underneath
    ellipse(420, 168, 150, 46, (255, 214, 140), 0.45, rot=0.05)
    arc(452, 216, 178, math.pi * 0.18, math.pi * 0.72, 15, (158, 86, 36), 0.5)
    # flour dusting settled on the crown
    puff(396, 138, 46, 0.85)
    puff(540, 156, 36, 0.8)
    puff(652, 200, 27, 0.75)
    # scoring slashes sprung open, pale crumb inside
    for sx, sy, sr in [(348, 182, -0.55), (456, 160, -0.38), (562, 182, -0.2)]:
        ellipse(sx, sy, 48, 14, (252, 233, 198), rot=sr)
        ellipse(sx, sy - 2, 48, 6, (255, 246, 218), rot=sr)
    # a crack where the droop is tearing away, crumbs falling
    arc(668, 262, 44, math.pi * 1.15, math.pi * 1.75, 6, (146, 78, 32), 0.7)
    for cx, cy, cr in [(758, 402, 9), (736, 448, 7), (766, 486, 6), (722, 398, 6)]:
        ellipse(cx, cy, cr, cr * 0.8, (226, 164, 96))
    # steam: three lazy curls
    for sx, ph in [(392, 0.0), (500, 0.5), (606, 1.0)]:
        prev = None
        for i in range(21):
            t = i / 20
            p = (sx + 18 * math.sin(t * 5.2 + ph), 108 - t * 74)
            if prev:
                capsule(prev[0], prev[1], p[0], p[1], 5.5 - 2.5 * t,
                        (255, 255, 255), 0.55 * (1 - t * 0.6))
            prev = p


def robot():
    mint, mint_d, mint_l = (148, 204, 188), (112, 170, 154), (186, 228, 210)
    red, red_l = (214, 98, 76), (230, 118, 92)
    # ground shadow
    ellipse(512, 856, 246, 30, (118, 64, 36), 0.35)
    ellipse(512, 852, 172, 21, (108, 56, 32), 0.35)
    # legs: one planted on tiptoe, one kicked up with the effort
    capsule(470, 764, 456, 832, 25, mint_d)
    capsule(554, 764, 604, 800, 25, mint_d)
    ellipse(448, 844, 47, 20, red)                          # planted shoe
    rrect(448, 858, 47, 8, 4, (250, 241, 222))
    ellipse(632, 806, 47, 20, red, rot=-0.55)               # kicked shoe
    ellipse(632, 806, 30, 12, red_l, rot=-0.55)
    # round tin body
    rrect(512, 676, 126, 112, 56, mint,
          grad=(mint_l, mint_d, 564, 788))
    ellipse(448, 640, 34, 78, (255, 255, 255), 0.28)        # sheen
    # apron over the body, flour-dusted, pocket + handprint
    poly([(440, 622), (584, 622), (604, 776), (420, 776)], (255, 251, 241))
    capsule(440, 622, 584, 622, 9, (233, 152, 106))         # apron strap
    capsule(452, 622, 428, 586, 7, (233, 152, 106))
    capsule(572, 622, 596, 586, 7, (233, 152, 106))
    rrect(512, 724, 45, 35, 10, (250, 239, 216))
    capsule(467, 708, 557, 708, 4, (221, 197, 161))
    puff(466, 668, 27, 0.7)
    puff(568, 748, 22, 0.65)
    ellipse(552, 652, 15, 19, (255, 255, 255), 0.9)         # flour handprint
    for a in (-0.95, -0.48, 0.0, 0.48, 0.95):
        capsule(552, 638, 552 + 25 * math.sin(a), 638 - 25 * math.cos(a),
                5, (255, 255, 255), 0.9)
    # heart light peeking above the apron
    ellipse(512, 600, 15, 15, (255, 150, 118))
    ellipse(499, 591, 10, 10, (255, 150, 118))
    ellipse(525, 591, 10, 10, (255, 150, 118))
    poly([(491, 600), (533, 600), (512, 634)], (255, 150, 118))
    ellipse(505, 594, 5, 5, (255, 220, 200), 0.9)

    # arms straining up; mittens truly grip the board's underside
    capsule(408, 632, 318, 352, 29, mint_d)
    capsule(616, 632, 700, 372, 29, mint_d)
    capsule(408, 632, 326, 368, 13, mint_l)
    capsule(616, 632, 692, 388, 13, mint_l)
    ellipse(310, 338, 40, 31, red, rot=0.2)                 # left mitten
    ellipse(708, 358, 40, 31, red, rot=0.2)                 # right mitten
    for fx in (-20, 0, 20):                                 # fingers over top
        ellipse(310 + fx, 312, 12, 17, red_l)
        ellipse(708 + fx, 332, 12, 17, red_l)
    puff(310, 330, 20, 0.55)                                # flour on mittens
    puff(708, 350, 20, 0.55)

    # head: big cream enamel dome
    ellipse(512, 486, 150, 126, (255, 241, 216),
            grad=((255, 249, 230), (247, 216, 172), 360, 612))
    ellipse(366, 498, 25, 39, red)                          # ear caps
    ellipse(658, 498, 25, 39, red)
    ellipse(366, 498, 11, 21, (246, 192, 98))
    ellipse(658, 498, 11, 21, (246, 192, 98))
    # tiny chef hat tipped to one side, dusted white
    ellipse(404, 392, 58, 46, (255, 253, 246), rot=-0.35)
    ellipse(356, 416, 40, 32, (255, 253, 246), rot=-0.35)
    rrect(414, 424, 62, 24, 11, (250, 241, 224), rot=-0.35)
    puff(392, 384, 20, 0.8)
    capsule(596, 382, 632, 338, 6, mint_d)  # antenna
    ellipse(638, 330, 13, 13, (246, 192, 98))
    ellipse(633, 325, 5, 5, (255, 240, 200))
    # face screen
    rrect(512, 498, 114, 90, 45, (62, 58, 74),
          grad=((86, 80, 100), (44, 42, 58), 408, 588))
    ellipse(462, 452, 40, 20, (255, 255, 255), 0.14, rot=-0.4)  # glass sheen
    # one big glowing eye, squinting with pride: lid low, gaze up at loaf
    ellipse(512, 494, 54, 50, (255, 198, 86))
    ellipse(512, 494, 54, 50, (255, 232, 164), 0.35)
    ellipse(512, 486, 31, 31, (124, 68, 30))                # iris, looking up
    ellipse(512, 486, 17, 17, (50, 32, 24))
    ellipse(498, 472, 11, 11, (255, 252, 242))
    ellipse(530, 500, 6, 6, (255, 242, 204), 0.95)
    # happy squint: thick upper lid arc + lower lid line
    arc(512, 514, 58, math.pi * 1.06, math.pi * 1.94, 30, (62, 58, 74))
    arc(512, 514, 60, math.pi * 1.16, math.pi * 1.84, 6, (255, 216, 132))
    arc(512, 486, 52, math.pi * 0.22, math.pi * 0.78, 5, (255, 216, 132), 0.8)
    # rosy cheeks, the right one flour-dusted; flour splodge on the dome
    ellipse(424, 542, 24, 15, (255, 150, 130), 0.8)
    ellipse(600, 542, 24, 15, (255, 150, 130), 0.8)
    puff(606, 534, 19, 0.85)
    puff(470, 388, 24, 0.9)
    # small proud open smile with one tooth
    poly([(478, 540), (546, 540), (536, 574), (488, 574)], (122, 62, 52))
    ellipse(512, 566, 20, 10, (255, 140, 130))              # tongue
    rrect(500, 548, 13, 11, 4, (255, 252, 245))             # tooth
    arc(512, 536, 36, math.pi * 0.12, math.pi * 0.88, 7, (255, 228, 182))


def foreground():
    # flour clouds bursting at the robot's sides and feet
    puff(228, 620, 50, 0.75)
    puff(802, 600, 54, 0.75)
    puff(292, 806, 42, 0.8)
    puff(736, 822, 46, 0.8)
    puff(512, 856, 44, 0.35)
    # drifting flour motes
    for mx, my, mr in [(262, 452, 7), (306, 520, 5), (742, 470, 7),
                       (700, 540, 5), (352, 300, 5), (676, 262, 6),
                       (240, 700, 6), (790, 706, 6)]:
        ellipse(mx, my, mr, mr, (255, 253, 246), 0.85)
    # triumph sparkles
    sparkle(256, 262, 20)
    sparkle(786, 238, 24)
    sparkle(824, 452, 17)
    sparkle(206, 452, 15)
    # tipped flour sack spilling on the counter, left
    poly([(118, 838), (140, 742), (228, 742), (248, 838)], (241, 223, 193))
    ellipse(184, 742, 46, 16, (255, 252, 245))
    puff(262, 830, 36, 0.9)
    arc(184, 796, 27, math.pi * 0.15, math.pi * 0.85, 6, (198, 132, 80))
    ellipse(184, 782, 8, 8, (198, 132, 80))
    # rolling pin resting right, dusted
    capsule(796, 848, 924, 822, 22, (224, 172, 114))
    capsule(766, 854, 796, 848, 10, (172, 106, 64))
    capsule(924, 822, 956, 816, 10, (172, 106, 64))
    puff(860, 830, 26, 0.6)
    # flour footprints trailing across the counter
    ellipse(356, 884, 21, 10, (255, 252, 245), 0.8, rot=0.35)
    ellipse(430, 902, 21, 10, (255, 252, 245), 0.7, rot=0.2)
    ellipse(612, 896, 21, 10, (255, 252, 245), 0.7, rot=-0.3)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    background()
    loaf_and_board()
    robot()
    foreground()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, "entry.png")
        n = write_png(path)
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.png")
        n = write_png(path)
    print(f"wrote {path} {n} bytes {W}x{H}")


if __name__ == "__main__":
    main()
