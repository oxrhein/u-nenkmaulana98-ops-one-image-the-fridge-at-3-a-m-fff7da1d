#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

Draws a single PNG with the standard library only: a dark kitchen, a wall
clock reading three, a moonlit window, and an open fridge whose food has
just been caught mid-party -- the milk throws its arms up, the cheese is
still wearing its party hat, an egg has partied too hard, and one slice
of cake is already missing, fork still in it.
Rendered at 2x and box-downsampled to 1024x1024 for smooth edges.
"""
import math
import os
import struct
import zlib

OUT = 1024
SS = 2
W = OUT * SS
H = OUT * SS
buf = bytearray(W * H * 3)

INK = (38, 42, 66)


def span(y, x0, x1, color, alpha=1.0):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    r, g, b = color
    base = y * W * 3
    if alpha >= 1.0:
        row = bytes((r, g, b)) * (x1 - x0 + 1)
        buf[base + x0 * 3: base + (x1 + 1) * 3] = row
    else:
        ia = 1.0 - alpha
        for x in range(x0, x1 + 1):
            i = base + x * 3
            buf[i] = int(r * alpha + buf[i] * ia)
            buf[i + 1] = int(g * alpha + buf[i + 1] * ia)
            buf[i + 2] = int(b * alpha + buf[i + 2] * ia)


def rect(x, y, w, h, color, alpha=1.0):
    for yy in range(int(y * SS), int((y + h) * SS)):
        span(yy, x * SS, (x + w) * SS - 1, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
        t = (yy / SS - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, (cx - dx) * SS, (cx + dx) * SS, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def poly(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        y = yy / SS
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(yy, nodes[i] * SS, nodes[i + 1] * SS, color, alpha)


def line(x1, y1, x2, y2, width, color, alpha=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, alpha)


def rrect(x, y, w, h, r, color, alpha=1.0):
    rect(x + r, y, w - 2 * r, h, color, alpha)
    rect(x, y + r, w, h - 2 * r, color, alpha)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, color, alpha)


def outlined_rrect(x, y, w, h, r, fill, lw=7):
    rrect(x - lw, y - lw, w + 2 * lw, h + 2 * lw, r + lw, INK)
    rrect(x, y, w, h, r, fill)


def eyes(cx, cy, gap, r, look=0.45):
    for sgn in (-1, 1):
        ex = cx + sgn * gap
        circle(ex, cy, r + 3, INK)
        circle(ex, cy, r, (255, 255, 255))
        circle(ex + r * look, cy + r * 0.15, r * 0.48, INK)
        circle(ex + r * look + r * 0.18, cy - r * 0.12, r * 0.16, (255, 255, 255))


def mouth_o(cx, cy, r):
    circle(cx, cy, r + 3, INK)
    circle(cx, cy, r, (120, 45, 55))


def party_hat(cx, cy, w, h, color):
    poly([(cx - w / 2, cy), (cx + w / 2, cy), (cx + w * 0.18, cy - h)], INK)
    poly([(cx - w / 2 + 5, cy - 4), (cx + w / 2 - 5, cy - 4),
          (cx + w * 0.18, cy - h + 7)], color)
    circle(cx + w * 0.18, cy - h, 15, INK)
    circle(cx + w * 0.18, cy - h, 12, (255, 214, 90))


def arm(x1, y1, x2, y2, color=INK):
    line(x1, y1, x2, y2, 13, color)
    circle(x2, y2, 11, color)


def scene():
    # Night kitchen wall and floor.
    for y in range(OUT):
        t = y / OUT
        rect(0, y, OUT, 1, (int(16 + 22 * t), int(20 + 26 * t), int(44 + 34 * t)))
    rect(0, 884, OUT, 140, (24, 26, 48))
    line(0, 884, OUT, 884, 5, (52, 58, 92))

    # Moonlit window, top left.
    outlined_rrect(56, 64, 196, 252, 14, (24, 34, 74))
    line(154, 64, 154, 316, 9, INK)
    line(56, 190, 252, 190, 9, INK)
    circle(108, 126, 34, (245, 240, 205))
    circle(126, 114, 30, (24, 34, 74))
    for sx, sy in ((205, 105), (222, 158), (84, 252), (198, 262), (120, 288)):
        circle(sx, sy, 4, (235, 238, 255))

    # Wall clock reading exactly three.
    circle(884, 132, 66, INK)
    circle(884, 132, 58, (246, 244, 236))
    for k in range(12):
        a = k * math.pi / 6
        line(884 + 46 * math.sin(a), 132 - 46 * math.cos(a),
             884 + 53 * math.sin(a), 132 - 53 * math.cos(a), 5, INK)
    line(884, 132, 884, 92, 9, INK)          # minute hand up
    line(884, 132, 922, 132, 11, INK)        # hour hand on three
    circle(884, 132, 8, (214, 69, 84))

    # Light spilling from the fridge onto the floor.
    poly([(330, 884), (730, 884), (880, 1010), (150, 1010)],
         (255, 226, 150), alpha=0.30)

    # Fridge body and warm interior.
    outlined_rrect(300, 148, 462, 756, 26, (196, 208, 226))
    for y in range(182, 872):
        t = (y - 182) / 690
        rect(332, y, 398, 1, (255, int(244 - 26 * t), int(204 - 52 * t)))
    # Interior back-wall vents and the little lamp.
    for i in range(4):
        rect(648, 204 + i * 16, 58, 7, (232, 204, 150))
    circle(531, 208, 13, (255, 214, 90))
    circle(531, 208, 26, (255, 226, 140), alpha=0.45)

    # Shelves.
    for sy in (404, 594, 784):
        rect(332, sy, 398, 13, (250, 252, 255))
        rect(332, sy + 13, 398, 7, (226, 205, 164))

    # --- Top shelf: the milk, caught, arms in the air. ---
    arm(372, 322, 330, 262)
    arm(466, 322, 508, 262)
    poly([(366, 268), (472, 268), (472, 404), (366, 404)], INK)
    poly([(373, 275), (465, 275), (465, 397), (373, 397)], (252, 252, 250))
    poly([(366, 268), (419, 222), (472, 268)], INK)
    poly([(376, 264), (419, 230), (462, 264)], (88, 140, 214))
    rect(373, 352, 92, 45, (88, 140, 214))
    circle(419, 374, 15, (255, 255, 255))
    eyes(419, 312, 24, 15)
    mouth_o(419, 340, 9)

    # --- Top shelf: cheese wedge still wearing its party hat. ---
    poly([(536, 404), (708, 404), (708, 276)], INK)
    poly([(547, 396), (700, 396), (700, 291)], (255, 196, 64))
    for hx, hy, hr in ((652, 378, 15), (612, 390, 10), (676, 344, 11)):
        circle(hx, hy, hr, (232, 158, 40))
    party_hat(672, 294, 62, 78, (240, 101, 149))
    arm(700, 372, 742, 330)
    eyes(632, 372, 20, 13, look=0.55)
    mouth_o(632, 394, 7)

    # --- Middle shelf: the cake, one slice already gone. ---
    ellipse(478, 590, 128, 17, (214, 220, 232))
    rect(372, 498, 212, 88, INK)
    rect(379, 505, 198, 74, (250, 226, 196))
    rect(379, 505, 198, 26, (244, 130, 165))
    for dx in (398, 438, 478, 518, 552):
        circle(dx, 531, 13, (244, 130, 165))
    # The cut face where the slice used to be.
    poly([(584, 505), (640, 534), (640, 586), (584, 586)], INK)
    poly([(584, 512), (632, 536), (632, 579), (584, 579)], (255, 240, 214))
    for cx in (414, 478, 540):
        circle(cx, 492, 15, (206, 44, 68))
        circle(cx - 5, 486, 5, (255, 170, 185))
    eyes(462, 552, 23, 14, look=0.8)   # guilty sideways glance
    line(446, 578, 478, 574, 6, INK)

    # The missing slice on a plate, fork still in it, crumbs behind.
    ellipse(688, 590, 52, 12, (214, 220, 232))
    poly([(644, 584), (728, 584), (728, 508)], INK)
    poly([(653, 578), (720, 578), (720, 521)], (250, 226, 196))
    poly([(702, 578), (720, 578), (720, 521)], (244, 130, 165))
    circle(712, 510, 13, (206, 44, 68))
    line(726, 448, 702, 532, 8, (150, 158, 176))
    for fx in (-9, 0, 9):
        line(700 + fx, 540, 698 + fx, 562, 5, (150, 158, 176))
    for cx, cy in ((622, 592), (604, 598), (640, 600)):
        circle(cx, cy, 5, (214, 164, 104))

    # --- Bottom shelf: pickle jar, pickles pressed to the glass. ---
    outlined_rrect(358, 648, 122, 136, 16, (206, 232, 220))
    rect(358, 648, 122, 20, (214, 69, 84))
    for px, tilt in ((392, 0), (424, 0), (452, 0)):
        ellipse(px, 728, 17, 52, (86, 160, 74))
        ellipse(px - 6, 712, 6, 30, (124, 196, 104))
    eyes(424, 700, 26, 12)
    mouth_o(424, 726, 7)

    # Egg carton: one egg partied too hard, hat over one eye.
    poly([(520, 784), (724, 784), (706, 716), (538, 716)], INK)
    poly([(530, 777), (714, 777), (699, 724), (545, 724)], (196, 172, 148))
    for ex in (572, 622, 672):
        ellipse(ex, 706, 27, 34, INK)
        ellipse(ex, 706, 23, 30, (252, 246, 232))
    eyes(622, 700, 12, 9, look=-0.5)
    party_hat(676, 678, 48, 58, (88, 190, 214))
    eyes(672, 712, 12, 9, look=0.2)
    for bx, by, br in ((548, 648, 7), (532, 626, 10), (512, 600, 14)):
        circle(bx, by, br, (255, 255, 255), alpha=0.75)

    # Crisper drawer with greens peeking out.
    for gx in (400, 470, 545, 625):
        circle(gx, 808, 22, (96, 178, 96))
        circle(gx - 8, 800, 9, (140, 210, 130))
    rect(344, 814, 374, 48, (188, 214, 196))
    rect(344, 814, 374, 10, (150, 190, 164))
    rect(486, 826, 90, 12, (120, 150, 140))

    # Open door on the right, bottles in its shelves.
    poly([(762, 176), (948, 258), (948, 852), (762, 896)], INK)
    poly([(770, 186), (939, 264), (939, 843), (770, 886)], (178, 194, 216))
    poly([(788, 232), (920, 296), (920, 806), (788, 846)], (206, 218, 234))
    for top in (512, 697):
        poly([(792, top), (916, top - 45), (916, top - 9), (792, top + 36)],
             (240, 246, 252))
    # Ketchup and mustard, also staring.
    rect(822, 372, 40, 108, (206, 52, 60))
    poly([(822, 372), (862, 372), (850, 338), (834, 338)], (206, 52, 60))
    rect(836, 322, 12, 18, (250, 244, 230))
    eyes(842, 420, 11, 8, look=-0.6)
    rect(880, 392, 36, 92, (244, 178, 44))
    poly([(880, 392), (916, 392), (906, 362), (890, 362)], (244, 178, 44))
    eyes(898, 432, 10, 8, look=-0.6)
    # A soda can on the lower door shelf.
    rect(838, 596, 44, 84, (70, 150, 200))
    rect(838, 596, 44, 12, (206, 216, 228))
    eyes(860, 636, 11, 8, look=-0.6)

    # Fridge feet and a soft shadow.
    ellipse(540, 918, 270, 22, (10, 12, 28), alpha=0.55)
    rect(352, 904, 34, 22, INK)
    rect(676, 904, 34, 22, INK)


def downsample():
    out = bytearray(OUT * OUT * 3)
    for y in range(OUT):
        for x in range(OUT):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            o = (y * OUT + x) * 3
            n = SS * SS
            out[o] = r // n
            out[o + 1] = g // n
            out[o + 2] = b // n
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = OUT * 3
    for y in range(OUT):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", OUT, OUT, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    scene()
    pixels = downsample()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, pixels)
    with open(path, "rb") as fh:
        head = fh.read(24)
    assert head[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    width, height = struct.unpack(">II", head[16:24])
    assert (width, height) == (1024, 1024), (width, height)
    assert size <= 1024 * 1024, size
    print(f"entry.png {width}x{height} {size} bytes -> {path}")


if __name__ == "__main__":
    main()
