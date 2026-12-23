#!/usr/bin/env python3
"""Innocent, Obviously — a wordless cat crime scene, drawn in pure stdlib.

An orange tabby sits tall and proud, chin lifted, gaze averted, beside an
overturned terracotta flowerpot: soil spilled, plant sprawled, muddy paw
prints leading straight to one brown paw, and a leaf stuck on its head.
No caption, no lettering, no speech bubble — the gag reads at a glance.

Rendering: flat vector shapes rasterised on a 2x supersampled canvas with
scanline fills, box-downscaled for anti-aliasing, encoded as a PNG with
zlib/struct only. Deterministic: two runs are byte-identical.

Gate: /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png), a whole PNG,
1024x1024, at most 1 MiB. validate() checks exactly that before writing.
"""

import math
import os
import struct
import sys
import zlib
from pathlib import Path

SIZE = 1024
SS = 2                      # supersample factor
W = SIZE * SS
MAX_BYTES = 1024 * 1024     # 1 MiB

# Palette
INK = (74, 44, 32)          # warm dark-brown outline
WALL = (250, 231, 199)
WALL_SHADE = (243, 214, 172)
FLOOR = (196, 138, 90)
FLOOR_LINE = (168, 110, 68)
BASEBOARD = (255, 248, 232)
RUG = (46, 128, 128)
RUG_IN = (64, 152, 148)
RUG_RING = (232, 197, 130)
CAT = (242, 150, 58)        # orange tabby
CAT_DARK = (214, 110, 36)   # stripes
CAT_CREAM = (255, 236, 205)
PINK = (244, 150, 158)
POT = (196, 96, 58)         # terracotta
POT_DARK = (158, 70, 40)
POT_LIGHT = (222, 128, 82)
SOIL = (92, 60, 38)
SOIL_DARK = (66, 42, 26)
SOIL_LIGHT = (128, 90, 56)
LEAF = (74, 158, 82)
LEAF_DARK = (48, 120, 62)
LEAF_LIGHT = (112, 190, 108)
WHITE = (255, 255, 255)
SHADOW = (222, 196, 158)

canvas = bytearray(W * W * 3)


def _row(y, x0, x1, color):
    """Fill one supersampled scanline span [x0, x1] inclusive."""
    if y < 0 or y >= W:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    start = (y * W + x0) * 3
    canvas[start:start + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _row(y, int(x0 * SS), int(x1 * SS), color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        _row(y, int(cx - dx), int(cx + dx), color)


def outlined_ellipse(cx, cy, rx, ry, color, ow=5):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, color)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if y1 == y2:
                continue
            if min(y1, y2) <= y < max(y1, y2):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _row(y, int(xs[i]), int(xs[i + 1]), color)


def capsule(p1, p2, r, color):
    """Thick line: filled circles stepped along the segment."""
    dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    steps = max(1, int(dist / max(2.0, r * 0.45)))
    for i in range(steps + 1):
        t = i / steps
        ellipse(p1[0] + (p2[0] - p1[0]) * t,
                p1[1] + (p2[1] - p1[1]) * t, r, r, color)


def outlined_polygon(points, color, ow=5):
    polygon(points, color)
    for i in range(len(points)):
        capsule(points[i], points[(i + 1) % len(points)], ow, INK)


def rot_ellipse_pts(cx, cy, rx, ry, deg, n=40):
    a = math.radians(deg)
    return [(cx + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
             cy + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a))
            for t in (2 * math.pi * i / n for i in range(n))]


def leaf(cx, cy, length, width, deg, color):
    """Pointed leaf: two quadratic-ish arcs, plus a centre vein."""
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)       # along leaf
    vx, vy = -math.sin(a), math.cos(a)      # across leaf
    pts = []
    for i in range(21):
        t = i / 20
        wdt = width * math.sin(math.pi * t) ** 0.8
        pts.append((cx + ux * length * (t - 0.5) + vx * wdt,
                    cy + uy * length * (t - 0.5) + vy * wdt))
    for i in range(20, -1, -1):
        t = i / 20
        wdt = width * math.sin(math.pi * t) ** 0.8
        pts.append((cx + ux * length * (t - 0.5) - vx * wdt,
                    cy + uy * length * (t - 0.5) - vy * wdt))
    outlined_polygon(pts, color, ow=3.5)
    capsule((cx - ux * length * 0.42, cy - uy * length * 0.42),
            (cx + ux * length * 0.42, cy + uy * length * 0.42), 3, LEAF_DARK)


def arc_pts(cx, cy, rx, ry, a0, a1, n=30):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)))
            for i in range(n + 1)]


def draw_scene():
    # ---- room: wall, baseboard, floor planks
    rect(0, 0, SIZE, 706, WALL)
    rect(0, 706, SIZE, SIZE, FLOOR)
    for i, y in enumerate(range(748, SIZE, 62)):
        rect(0, y, SIZE, y + 5, FLOOR_LINE)
        for x in ((i * 317) % 1024, (i * 317 + 512) % 1024):
            rect(x, y - 57, x + 5, y, FLOOR_LINE)
    rect(0, 672, SIZE, 706, BASEBOARD)
    rect(0, 672, SIZE, 679, WALL_SHADE)
    # soft wall shadow band behind the action
    ellipse(512, 690, 470, 26, WALL_SHADE)

    # ---- tilted picture frame on the wall (collateral damage)
    cx, cy, ang = 838, 204, math.radians(-8)
    def rot(x, y):
        return (cx + x * math.cos(ang) - y * math.sin(ang),
                cy + x * math.sin(ang) + y * math.cos(ang))
    outlined_polygon([rot(-118, -88), rot(118, -88), rot(118, 88), rot(-118, 88)],
                     (150, 96, 58), ow=4)
    polygon([rot(-98, -68), rot(98, -68), rot(98, 68), rot(-98, 68)], (214, 238, 240))
    # little fish silhouette inside the frame
    fx, fy = rot(-6, 2)
    polygon(rot_ellipse_pts(fx, fy, 52, 26, 9), (70, 150, 170))
    tx, ty = rot(52, 2)
    polygon([(tx, ty), rot(88, -30), rot(88, 34)], (70, 150, 170))
    ex, ey = rot(-34, -6)
    ellipse(ex, ey, 6, 6, WHITE)
    # bubbles
    for bx, by, br in ((-70, -34, 8), (-52, -48, 6), (66, -44, 7)):
        px, py = rot(bx, by)
        ellipse(px, py, br, br, WHITE)

    # ---- rug
    outlined_ellipse(512, 884, 452, 104, RUG, ow=5)
    ellipse(512, 884, 402, 82, RUG_RING)
    ellipse(512, 884, 372, 70, RUG_IN)
    # contact shadows
    ellipse(372, 902, 238, 40, (38, 110, 110))
    ellipse(762, 902, 210, 36, (38, 110, 110))

    # ================= THE MESS (right) =================
    # overturned terracotta pot lying on its side, mouth facing the cat
    outlined_polygon([(668, 596), (918, 646), (918, 848), (668, 900)], POT, ow=6)
    polygon([(668, 596), (722, 606), (722, 890), (668, 900)], POT_LIGHT)   # rim band
    polygon([(844, 634), (918, 646), (918, 848), (844, 860)], POT_DARK)    # base shade
    capsule((742, 664), (838, 686), 6, POT_DARK)                            # crack
    capsule((790, 676), (770, 734), 5, POT_DARK)
    capsule((770, 734), (820, 766), 5, POT_DARK)
    outlined_ellipse(668, 748, 46, 152, POT_DARK, ow=6)                     # mouth rim
    ellipse(668, 748, 32, 132, SOIL_DARK)                                   # dark mouth
    ellipse(654, 806, 22, 68, SOIL)                                         # soil inside
    outlined_ellipse(922, 747, 19, 101, POT_DARK, ow=5)                     # base disc

    # spilled soil pouring out of the mouth, in front of everything
    outlined_ellipse(606, 884, 142, 52, SOIL, ow=5)
    ellipse(576, 862, 92, 38, SOIL_DARK)
    ellipse(650, 872, 76, 34, SOIL_LIGHT)
    ellipse(540, 894, 56, 22, SOIL_LIGHT)
    for sx, sy, sr, sc in ((530, 850, 10, SOIL_DARK), (604, 842, 12, SOIL_LIGHT),
                           (682, 854, 9, SOIL_DARK), (506, 896, 9, SOIL),
                           (712, 896, 11, SOIL_DARK), (632, 912, 10, SOIL_DARK),
                           (470, 918, 8, SOIL), (752, 920, 8, SOIL_LIGHT)):
        ellipse(sx, sy, sr, sr * 0.7, sc)

    # broken shard on the floor
    outlined_polygon([(716, 932), (786, 912), (800, 950), (732, 960)], POT, ow=4)
    capsule((736, 936), (780, 926), 4, POT_DARK)

    # the plant, sprawled out of the pot across the floor
    capsule((664, 716), (786, 816), 8, LEAF_DARK)
    capsule((664, 772), (852, 884), 8, LEAF_DARK)
    capsule((660, 680), (756, 748), 7, LEAF_DARK)
    leaf(828, 846, 164, 38, 24, LEAF)
    leaf(886, 916, 150, 34, 6, LEAF_LIGHT)
    leaf(782, 772, 140, 33, -20, LEAF_LIGHT)
    leaf(920, 810, 126, 30, 54, LEAF)
    leaf(706, 656, 116, 29, -62, LEAF)      # leaves still poking from the mouth
    leaf(640, 618, 96, 24, -110, LEAF_LIGHT)

    # muddy paw prints across the rug front: soil -> straight to the cat
    for px, py, s in ((520, 952, 1.05), (446, 928, 0.95)):
        ellipse(px, py, 18 * s, 13 * s, SOIL_DARK)
        for dx, dy in ((-17, -15), (0, -20), (17, -15)):
            ellipse(px + dx * s, py + dy * s, 7 * s, 8.5 * s, SOIL_DARK)

    # ================= THE CAT (left, sitting proud) =================
    # haunches + upright torso (chest out, sitting tall)
    outlined_ellipse(372, 752, 196, 152, CAT, ow=6)
    outlined_ellipse(372, 566, 158, 224, CAT, ow=6)
    ellipse(372, 600, 92, 168, CAT_CREAM)               # cream chest
    # side stripes
    for sx, sy, ex, ey in ((238, 520, 292, 540), (232, 592, 288, 606),
                           (506, 520, 452, 540), (512, 592, 456, 606),
                           (252, 668, 304, 678), (492, 668, 440, 678)):
        capsule((sx, sy), (ex, ey), 10, CAT_DARK)
    # tail curled around the front of the haunches, striped, cream tip
    tail = arc_pts(372, 826, 246, 82, 160, 396, 44)
    for i in range(len(tail) - 1):
        capsule(tail[i], tail[i + 1], 32, INK)
    for i in range(len(tail) - 1):
        capsule(tail[i], tail[i + 1], 26, CAT)
    for i in range(5, len(tail) - 7, 8):
        capsule(tail[i], tail[i + 2], 26, CAT_DARK)
    capsule(tail[-4], tail[-1], 26, CAT_CREAM)

    # hind paws peeking out at the sides
    outlined_ellipse(196, 872, 62, 34, CAT, ow=5)
    outlined_ellipse(548, 872, 62, 34, CAT, ow=5)
    for px in (176, 200, 528, 552):
        capsule((px, 852), (px, 884), 4, CAT_DARK)

    # front legs planted straight down, very dignified
    for lx in (316, 428):
        capsule((lx, 688), (lx, 848), 38, INK)
        capsule((lx, 688), (lx, 848), 32, CAT)
    outlined_ellipse(316, 866, 46, 28, CAT_CREAM, ow=5)     # clean paw
    outlined_ellipse(428, 866, 46, 28, SOIL, ow=5)          # THE muddy paw
    ellipse(414, 856, 20, 12, SOIL_DARK)
    ellipse(444, 876, 16, 10, SOIL_LIGHT)
    for px in (300, 332):
        capsule((px, 848), (px, 878), 4, CAT_DARK)

    # ears (one slightly folded — it has seen things)
    outlined_polygon([(262, 252), (238, 108), (356, 176)], CAT, ow=6)
    outlined_polygon([(482, 252), (512, 116), (392, 176)], CAT, ow=6)
    polygon([(274, 224), (262, 146), (326, 188)], PINK)
    polygon([(472, 224), (488, 152), (424, 188)], PINK)

    # head held high
    outlined_ellipse(372, 330, 162, 148, CAT, ow=6)
    # forehead stripes
    for sx, ex in ((322, 330), (372, 372), (422, 414)):
        capsule((sx, 196), (ex, 244), 9, CAT_DARK)
    # cheek stripes
    capsule((222, 352), (272, 362), 8, CAT_DARK)
    capsule((522, 352), (472, 362), 8, CAT_DARK)
    # cream muzzle
    ellipse(372, 404, 84, 58, CAT_CREAM)
    # soil smudge on the right cheek (more evidence)
    ellipse(492, 436, 18, 12, SOIL)
    ellipse(508, 424, 10, 8, SOIL_DARK)
    ellipse(474, 450, 9, 7, SOIL_LIGHT)

    # wide innocent eyes, gaze averted up-left, away from the mess,
    # under one flat unimpressed eyelid line each
    for ex in (306, 438):
        outlined_ellipse(ex, 330, 36, 44, WHITE, ow=4)
        ellipse(ex - 14, 316, 16, 21, INK)              # pupil up-left
        ellipse(ex - 20, 307, 6, 7, WHITE)              # highlight
        capsule((ex - 40, 292), (ex + 40, 298), 7, INK)  # flat lid line
    # nose + tiny self-satisfied mouth
    outlined_polygon([(356, 382), (388, 382), (372, 402)], PINK, ow=3.5)
    capsule((372, 402), (372, 416), 4, INK)
    for pts in (arc_pts(352, 410, 20, 14, 8, 150, 14),
                arc_pts(392, 410, 20, 14, 30, 172, 14)):
        for i in range(len(pts) - 1):
            capsule(pts[i], pts[i + 1], 4, INK)
    # whiskers, perfectly unbothered
    for wy, ey in ((388, 372), (404, 404), (420, 436)):
        capsule((300, wy), (196, ey), 4, INK)
        capsule((444, wy), (548, ey), 4, INK)
    # blush of pure innocence
    ellipse(268, 410, 26, 15, (248, 178, 150))
    ellipse(476, 410, 26, 15, (248, 178, 150))

    # a leaf stuck on its head — the final piece of evidence
    leaf(486, 168, 118, 30, -38, LEAF)
    capsule((452, 196), (430, 226), 5, LEAF_DARK)


def downscale():
    """Box-downscale the supersampled canvas to SIZE x SIZE RGB rows."""
    rows = []
    src = canvas
    stride = W * 3
    for y in range(SIZE):
        top = (2 * y) * stride
        bot = top + stride
        row = bytearray(SIZE * 3)
        for x in range(SIZE):
            i = top + x * 6
            j = bot + x * 6
            o = x * 3
            row[o] = (src[i] + src[i + 3] + src[j] + src[j + 3] + 2) // 4
            row[o + 1] = (src[i + 1] + src[i + 4] + src[j + 1] + src[j + 4] + 2) // 4
            row[o + 2] = (src[i + 2] + src[i + 5] + src[j + 2] + src[j + 5] + 2) // 4
        rows.append(bytes(row))
    return rows


def encode_png(rows):
    raw = b"".join(b"\x00" + r for r in rows)
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def validate(data):
    """Check the gate exactly: whole PNG, 1024x1024, at most 1 MiB."""
    if len(data) > MAX_BYTES:
        raise SystemExit(f"main.py: error: {len(data)} bytes > 1 MiB gate")
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        raise SystemExit("main.py: error: missing PNG signature")
    pos, dims, seen_iend = 8, None, False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        crc = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])[0]
        if len(body) != length or zlib.crc32(tag + body) & 0xFFFFFFFF != crc:
            raise SystemExit(f"main.py: error: corrupt chunk {tag!r}")
        if tag == b"IHDR":
            dims = struct.unpack(">II", body[:8])
        if tag == b"IEND":
            seen_iend = True
            pos += 12 + length
            break
        pos += 12 + length
    if dims != (SIZE, SIZE):
        raise SystemExit(f"main.py: error: dimensions {dims}, want {(SIZE, SIZE)}")
    if not seen_iend or pos != len(data):
        raise SystemExit("main.py: error: truncated PNG or trailing bytes")
    return data


def main():
    draw_scene()
    data = validate(encode_png(downscale()))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / "entry.png"
    dest.write_bytes(data)
    print(f"OK: wrote {dest} ({len(data)} bytes, {SIZE}x{SIZE} PNG)")


if __name__ == "__main__":
    sys.exit(main())
