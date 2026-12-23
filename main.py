#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Stdlib-only procedural illustration. Renders at 2x and box-downscales to a
1024x1024 PNG written to /output/entry.png (falls back to ./output locally).
"""
import math
import os
import struct
import zlib

SS = 2            # supersample factor
W = H = 1024
S = W * SS        # internal canvas size


def C(hexstr):
    h = hexstr.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# palette
WALL_TOP, WALL_BOT = C('#2e7d7b'), C('#1f5c5e')
TABLE_TOP, TABLE_BOT = C('#b5793f'), C('#8a5527')
CREAM = C('#fff3dd')
INK = C('#3a2317')
FUR = C('#f59a3c')
FUR_DARK = C('#d97a26')
FUR_DEEP = C('#b85c14')
FUR_LIGHT = C('#ffc06b')
CHEST = C('#ffe9c4')
PINK = C('#f49bb4')
PINK_DEEP = C('#e56b8c')
EYE_GREEN = C('#57b368')
EYE_DARK = C('#1e5c33')
MUG_RED = C('#d63a2f')
MUG_DARK = C('#a8261d')
COFFEE = C('#4a2410')
COFFEE_LT = C('#7a421e')
WHITE = C('#ffffff')
BLACK = C('#201410')


class Canvas:
    def __init__(self, size):
        self.n = size
        self.px = bytearray(size * size * 3)

    def _blend_row(self, y, x0, x1, col, alpha):
        n = self.n
        if y < 0 or y >= n:
            return
        x0 = max(0, x0); x1 = min(n - 1, x1)
        if x1 < x0:
            return
        base = (y * n + x0) * 3
        count = x1 - x0 + 1
        if alpha >= 0.999:
            self.px[base:base + count * 3] = bytes(col) * count
            return
        ia = 1.0 - alpha
        r, g, b = col
        px = self.px
        for i in range(base, base + count * 3, 3):
            px[i] = int(px[i] * ia + r * alpha)
            px[i + 1] = int(px[i + 1] * ia + g * alpha)
            px[i + 2] = int(px[i + 2] * ia + b * alpha)

    def poly(self, pts, col, alpha=1.0):
        """Scanline polygon fill. pts in 1024-space."""
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        y0, y1 = int(min(ys)), int(max(ys))
        m = len(p)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(m):
                x1, yy1 = p[i]
                x2, yy2 = p[(i + 1) % m]
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    xs.append(x1 + (yc - yy1) * (x2 - x1) / (yy2 - yy1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._blend_row(y, int(math.ceil(xs[i] - 0.5)),
                                int(math.floor(xs[i + 1] - 0.5)), col, alpha)

    def ellipse(self, cx, cy, rx, ry, col, alpha=1.0, rot=0.0):
        cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
        r = max(rx, ry)
        cosr, sinr = math.cos(rot), math.sin(rot)
        for y in range(int(cy - r), int(cy + r) + 1):
            dy = y + 0.5 - cy
            # solve x-extent of rotated ellipse on this row
            # (dx*c+dy*s)^2/rx^2 + (-dx*s+dy*c)^2/ry^2 = 1  -> quadratic in dx
            a = (cosr / rx) ** 2 + (sinr / ry) ** 2
            b = 2 * dy * (cosr * sinr / rx ** 2 - sinr * cosr / ry ** 2)
            cc = (dy * sinr / rx) ** 2 + (dy * cosr / ry) ** 2 - 1
            disc = b * b - 4 * a * cc
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            xa = cx + (-b - sq) / (2 * a)
            xb = cx + (-b + sq) / (2 * a)
            self._blend_row(y, int(math.ceil(xa - 0.5)),
                            int(math.floor(xb - 0.5)), col, alpha)

    def circle(self, cx, cy, r, col, alpha=1.0):
        self.ellipse(cx, cy, r, r, col, alpha)

    def stroke(self, pts, width, col, alpha=1.0):
        """Thick round-joined polyline through pts (1024-space)."""
        hw = width / 2.0
        for i in range(len(pts) - 1):
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            dx, dy = x2 - x1, y2 - y1
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln * hw, dx / ln * hw
            self.poly([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
                       (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], col, alpha)
        for x, y in pts:
            self.circle(x, y, hw, col, alpha)

    def outline_blob(self, pts, col, width=7):
        self.stroke(pts + [pts[0]], width, col)


def cubic(p0, p1, p2, p3, steps=28):
    out = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        out.append((u**3 * p0[0] + 3 * u * u * t * p1[0] +
                    3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] +
                    3 * u * t * t * p2[1] + t**3 * p3[1]))
    return out


def blob(pts, steps=14):
    """Closed Catmull-Rom spline through pts."""
    out = []
    m = len(pts)
    for i in range(m):
        p0, p1 = pts[(i - 1) % m], pts[i]
        p2, p3 = pts[(i + 1) % m], pts[(i + 2) % m]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.extend(cubic(p1, c1, c2, p2, steps)[:-1])
    return out


def arc(cx, cy, rx, ry, a0, a1, steps=24):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
             cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
            for i in range(steps + 1)]


def lerp_col(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def draw(cv):
    # ---------- room: teal wall, warm wood table ----------
    horizon = 742
    for y in range(H):
        t = y / horizon if y < horizon else (y - horizon) / (H - horizon)
        col = lerp_col(WALL_TOP, WALL_BOT, t) if y < horizon \
            else lerp_col(TABLE_TOP, TABLE_BOT, t)
        cv._blend_row(y * SS, 0, S - 1, col, 1.0)
        cv._blend_row(y * SS + 1, 0, S - 1, col, 1.0)
    # window light glow, upper left
    for r, a in [(640, 0.05), (500, 0.05), (360, 0.06), (230, 0.06)]:
        cv.ellipse(180, 120, r, r * 0.8, C('#ffe9b8'), a)
    # framed picture on wall (the only decor): a fish, naturally
    cv.poly([(742, 92), (946, 92), (946, 268), (742, 268)], C('#7a4a21'))
    cv.poly([(758, 108), (930, 108), (930, 252), (758, 252)], C('#f7ead2'))
    fish = blob([(790, 180), (838, 138), (892, 146), (916, 180),
                 (892, 214), (838, 222)])
    cv.poly(fish, C('#e8873a'))
    cv.poly([(892, 146), (922, 122), (922, 180), (922, 238), (892, 214)],
            C('#d97a26'))
    cv.circle(818, 168, 9, INK)
    cv.stroke(arc(800, 182, 26, 30, -0.9, 0.9), 6, INK)
    # table edge + plank seams
    cv.poly([(0, horizon), (W, horizon), (W, horizon + 10), (0, horizon + 10)],
            C('#6e421c'))
    for yy in (812, 892, 968):
        cv.stroke([(0, yy), (W, yy + 14)], 5, C('#7c4d20'), 0.55)
    for xx in (150, 470, 800):
        cv.stroke([(xx, horizon + 12), (xx - 60, H)], 5, C('#7c4d20'), 0.35)

    # ---------- shadows ----------
    cv.ellipse(392, 948, 300, 52, BLACK, 0.28)
    cv.ellipse(800, 884, 215, 40, BLACK, 0.30)

    # (tail drawn in front of the feet, below)

    # ---------- body: sitting upright, pear-shaped ----------
    body = blob([(392, 470), (520, 520), (575, 680), (565, 850),
                 (470, 935), (310, 935), (215, 850), (205, 680),
                 (260, 520)])
    cv.poly(body, FUR)
    cv.outline_blob(body, INK, 9)
    # haunches
    for cx, rot in [(248, 0.5), (536, -0.5)]:
        cv.ellipse(cx, 838, 88, 118, FUR, rot=rot)
        cv.ellipse(cx, 838, 88, 118, INK, alpha=0.0, rot=rot)
        cv.stroke(arc(cx, 838, 88, 118, 0.4, 2.7) if cx < 392
                  else arc(cx, 838, 88, 118, 0.45, 2.75), 8, INK)
    # chest patch
    chest = blob([(392, 545), (468, 620), (462, 790), (392, 880),
                  (322, 790), (316, 620)])
    cv.poly(chest, CHEST)
    # body stripes on the flanks
    for sx, sy, flip in [(252, 620, 1), (240, 700, 1), (532, 620, -1),
                         (544, 700, -1)]:
        cv.stroke(cubic((sx, sy), (sx + 52 * flip, sy + 6),
                        (sx + 52 * flip, sy + 34), (sx + 6 * flip, sy + 44)),
                  16, FUR_DEEP, 0.8)
    # front legs, straight and neat
    for lx in (330, 454):
        leg = blob([(lx - 44, 748), (lx + 44, 748), (lx + 48, 880),
                    (lx, 918), (lx - 46, 880)])
        cv.poly(leg, FUR_LIGHT)
        cv.outline_blob(leg, INK, 8)
    # front paws together like a choirboy
    for px in (330, 454):
        cv.ellipse(px, 922, 62, 34, CHEST)
        cv.stroke(arc(px, 922, 62, 34, 0.15, math.pi - 0.15), 8, INK)
        cv.stroke(arc(px, 922, 62, 34, math.pi + 0.15, 2 * math.pi - 0.15),
                   8, INK)
        for dx in (-22, 22):
            cv.stroke([(px + dx, 902), (px + dx, 928)], 6, INK)
    # one brown toe: the evidence on the paw itself
    cv.ellipse(488, 930, 20, 15, COFFEE, 0.92, rot=-0.4)

    # ---------- head: huge, tilted a few degrees ("who, me?") ----------
    hx, hy = 392, 338
    # ears
    for ex, flip in [(228, -1), (556, 1)]:
        ear = blob([(ex - 82 * flip, hy - 70), (ex - 44 * flip, hy - 272),
                    (ex + 70 * flip, hy - 140), (ex + 44 * flip, hy - 30)])
        cv.poly(ear, FUR)
        cv.outline_blob(ear, INK, 9)
        inner = blob([(ex - 40 * flip, hy - 88), (ex - 26 * flip, hy - 222),
                      (ex + 36 * flip, hy - 128), (ex + 16 * flip, hy - 58)])
        cv.poly(inner, PINK)
    # skull + cheeks
    head = blob([(hx, hy - 205), (hx + 185, hy - 150), (hx + 238, hy + 10),
                 (hx + 190, hy + 150), (hx + 80, hy + 205), (hx - 80, hy + 205),
                 (hx - 190, hy + 150), (hx - 238, hy + 10),
                 (hx - 185, hy - 150)])
    cv.poly(head, FUR)
    cv.outline_blob(head, INK, 10)
    # muzzle / chin cream
    muzzle = blob([(hx, hy + 62), (hx + 118, hy + 92), (hx + 96, hy + 178),
                   (hx, hy + 202), (hx - 96, hy + 178), (hx - 118, hy + 92)])
    cv.poly(muzzle, CHEST)
    # forehead + cheek stripes
    for dx, ln in [(-88, 62), (-30, 78), (30, 78), (88, 62)]:
        cv.stroke([(hx + dx, hy - 196), (hx + dx * 0.92, hy - 196 + ln)],
                  17, FUR_DEEP, 0.85)
    for sx, flip in [(hx - 228, 1), (hx + 228, -1)]:
        cv.stroke(cubic((sx, hy + 30), (sx + 62 * flip, hy + 22),
                        (sx + 62 * flip, hy + 52), (sx + 8 * flip, hy + 66)),
                  15, FUR_DEEP, 0.8)
    # raised brow arcs: innocence, underlined
    for ex in (hx - 102, hx + 102):
        cv.stroke(arc(ex, hy - 58, 74, 52, math.pi * 1.12, math.pi * 1.88),
                  11, FUR_DEEP)
    # THE EYES: enormous, round, locked on the viewer
    for ex in (hx - 102, hx + 102):
        cv.ellipse(ex, hy + 6, 70, 80, WHITE)
        cv.stroke(arc(ex, hy + 6, 70, 80, 0, 2 * math.pi), 9, INK)
        cv.ellipse(ex, hy + 10, 52, 62, EYE_GREEN)
        cv.ellipse(ex, hy + 10, 52, 62, EYE_DARK, alpha=0.0)
        cv.stroke(arc(ex, hy + 10, 52, 62, 0, 2 * math.pi), 5, EYE_DARK)
        cv.circle(ex - 8, hy + 4, 21, BLACK)          # small round pupil
        cv.circle(ex - 24, hy - 26, 15, WHITE)     # big catchlight
        cv.circle(ex + 16, hy + 34, 7, WHITE, 0.9)
    # nose + tiny flat mouth
    cv.poly([(hx - 26, hy + 96), (hx + 26, hy + 96), (hx, hy + 126)], PINK_DEEP)
    cv.stroke([(hx - 26, hy + 96), (hx + 26, hy + 96), (hx, hy + 126),
               (hx - 26, hy + 96)], 6, INK)
    cv.stroke([(hx, hy + 126), (hx, hy + 142)], 7, INK)
    cv.stroke(arc(hx - 24, hy + 138, 24, 18, 0.15, math.pi * 0.95), 7, INK)
    cv.stroke(arc(hx + 24, hy + 138, 24, 18, math.pi * 0.05, math.pi - 0.15),
               7, INK)
    # blush
    cv.ellipse(hx - 168, hy + 108, 42, 24, PINK, 0.45, rot=0.25)
    cv.ellipse(hx + 168, hy + 108, 42, 24, PINK, 0.45, rot=-0.25)
    # whiskers
    for side in (-1, 1):
        for i, dy in enumerate((-14, 12, 38)):
            x0 = hx + side * 92
            cv.stroke(cubic((x0, hy + 104 + dy * 0.4),
                            (hx + side * 190, hy + 92 + dy),
                            (hx + side * 262, hy + 96 + dy * 1.25),
                            (hx + side * 300, hy + 104 + dy * 1.45)),
                      6, C('#fff8ec'), 0.95)

    # ---------- tail curled tidily around the front feet ----------
    tail = (cubic((196, 884), (214, 962), (330, 992), (452, 990)) +
            cubic((452, 990), (560, 988), (628, 958), (640, 906)))
    cv.stroke(tail, 66, INK)
    cv.stroke(tail, 50, FUR)
    for tx, ty in [(268, 962), (352, 982), (438, 986), (522, 978), (596, 950)]:
        cv.stroke([(tx - 6, ty - 24), (tx + 8, ty + 22)], 15, FUR_DEEP, 0.85)
    cv.circle(640, 906, 25, FUR_LIGHT)

    # ---------- the spill: glossy flood reaching the bottom edge ----------
    spill = blob([(712, 884), (824, 856), (946, 876), (992, 940),
                  (958, 998), (1012, 1024), (652, 1024), (618, 956),
                  (646, 902)])
    cv.poly(spill, COFFEE)
    cv.outline_blob(spill, C('#2e1508'), 7)
    # glossy highlights on the coffee
    cv.stroke(cubic((692, 922), (772, 898), (868, 900), (934, 928)),
              17, COFFEE_LT, 0.8)
    cv.stroke(cubic((700, 962), (790, 940), (880, 944), (936, 968)),
              13, C('#96602f'), 0.7)
    cv.ellipse(756, 890, 52, 12, C('#c98d54'), 0.55, rot=-0.18)
    # droplets flung clear
    for dx, dy, r in [(962, 786, 14), (1002, 842, 10), (648, 782, 10),
                      (520, 812, 9)]:
        cv.circle(dx, dy, r, COFFEE)
        cv.circle(dx - r * 0.35, dy - r * 0.35, r * 0.32, COFFEE_LT)

    # ---------- paw prints: from the puddle to the choirboy paws ----------
    def pawprint(cx, cy, s, rot):
        cosr, sinr = math.cos(rot), math.sin(rot)
        def place(dx, dy):
            return (cx + dx * cosr - dy * sinr, cy + dx * sinr + dy * cosr)
        bx, by = place(0, 8 * s)
        cv.ellipse(bx, by, 21 * s, 16 * s, COFFEE, 0.95, rot=rot)
        for dx, dy in [(-24, -12), (-8, -20), (8, -20), (24, -12)]:
            tx, ty = place(dx * s, dy * s)
            cv.ellipse(tx, ty, 8.5 * s, 11 * s, COFFEE, 0.95, rot=rot)
    pawprint(612, 852, 0.95, 0.7)
    pawprint(562, 916, 1.02, 0.4)

    # ---------- the mug: on its side, mouth open to the spill ----------
    # handle first (behind body), looped up like it just landed
    cv.stroke(arc(712, 700, 68, 64, math.pi * 0.92, math.pi * 2.08), 32, INK)
    cv.stroke(arc(712, 700, 68, 64, math.pi * 0.92, math.pi * 2.08), 20,
              MUG_RED)
    # body: tapered cylinder lying down, base left, mouth right
    mug = blob([(664, 706), (800, 668), (896, 700), (908, 800),
                (852, 872), (724, 884), (658, 822)])
    cv.poly(mug, MUG_RED)
    cv.outline_blob(mug, INK, 10)
    # cream band + paw emblem on the mug
    cv.stroke(cubic((700, 716), (760, 700), (830, 706), (884, 736)),
              26, CREAM, 0.95)
    cv.ellipse(772, 800, 30, 23, CREAM)
    for dx, dy in [(-34, -26), (-12, -36), (12, -36), (34, -26)]:
        cv.ellipse(772 + dx, 800 + dy, 11, 14, CREAM)
    # shading under the mug curve
    cv.stroke(cubic((682, 848), (760, 876), (840, 862), (890, 812)),
              22, MUG_DARK, 0.75)
    # mouth: dark ellipse rim, coffee still inside, dripping out
    cv.ellipse(884, 782, 52, 88, CREAM, rot=0.28)
    cv.stroke(arc(884, 782, 52, 88, 0, 2 * math.pi), 9, INK)
    cv.ellipse(888, 786, 38, 72, COFFEE, rot=0.28)
    cv.ellipse(876, 748, 14, 26, COFFEE_LT, 0.8, rot=0.28)
    # stream from mouth to puddle + splash crown
    cv.stroke(cubic((916, 838), (946, 872), (940, 900), (918, 924)),
              20, COFFEE)
    for dx, dy, r in [(928, 818, 11), (956, 852, 9), (906, 806, 8)]:
        cv.circle(dx, dy, r, COFFEE)


def downscale(cv):
    """2x2 box average -> 1024x1024 RGB bytes."""
    n, px = cv.n, cv.px
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * n * 3
        r1 = r0 + n * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (px[i0] + px[i0 + 3] + px[i1] + px[i1 + 3]) >> 2
            out[j + 1] = (px[i0 + 1] + px[i0 + 4] + px[i1 + 1] + px[i1 + 4]) >> 2
            out[j + 2] = (px[i0 + 2] + px[i0 + 5] + px[i1 + 2] + px[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, rgb):
    raw = b''.join(b'\x00' + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = (b'\x89PNG\r\n\x1a\n' +
           chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) +
           chunk(b'IDAT', zlib.compress(raw, 9)) +
           chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


def main():
    cv = Canvas(S)
    draw(cv)
    rgb = downscale(cv)
    try:
        os.makedirs('/output', exist_ok=True)
        path = '/output/entry.png'
        size = write_png(path, rgb)
    except OSError:
        os.makedirs('output', exist_ok=True)
        path = os.path.join('output', 'entry.png')
        size = write_png(path, rgb)
    print(f'wrote {path} {W}x{H} {size} bytes')


if __name__ == '__main__':
    main()
