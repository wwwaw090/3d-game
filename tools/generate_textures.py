#!/usr/bin/env python3
"""Generate original tileable PNG textures for the Godot demo.

Run before generate_models.py so the PNGs can be embedded in the GLB files.
Only Python's standard library is required.
"""

import math
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "textures"
SIZE = 256


def clamp(value):
    return max(0, min(255, int(value)))


def noise(x, y, seed):
    value = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    value = ((value ^ (value >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((value ^ (value >> 16)) & 0xFFFF) / 65535.0


def png_chunk(kind, data):
    checksum = zlib.crc32(kind + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", checksum)


def save_png(filename, width, height, pixel_function, alpha=False):
    rows = []
    for y in range(height):
        row = bytearray([0])  # PNG filter type: None
        for x in range(width):
            row.extend(pixel_function(x, y))
        rows.append(bytes(row))
    color_type = 6 if alpha else 2
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += png_chunk(b"IHDR", header)
    data += png_chunk(b"IDAT", zlib.compress(b"".join(rows), 9))
    data += png_chunk(b"IEND", b"")
    path = OUTPUT / filename
    path.write_bytes(data)
    print(f"{path.relative_to(ROOT)} ({len(data)} bytes)")


def explorer_pixel(x, y):
    grain = noise(x, y, 17)
    weave = -18 if x % 4 == 0 or y % 4 == 0 else 0
    stitch = 16 if (x + y) % 32 in (0, 1) else 0
    scratch = -24 if (x * 3 + y * 5) % 113 < 2 else 0
    value = clamp(220 + grain * 35 + weave + stitch + scratch)
    return value, clamp(value + 2), clamp(value + 5)


def stone_pixel(x, y):
    row = y // 64
    offset = 32 if row % 2 else 0
    block_x = (x + offset) % 128
    block_y = y % 64
    grain = noise(x, y, 29)
    if block_x < 4 or block_y < 4:
        value = 72 + grain * 28
    elif block_x < 8 or block_y < 8:
        value = 178 + grain * 32
    else:
        value = 142 + grain * 58
    crack = (x * 2 + y * 3) % 127 < 2 and grain > 0.55
    if crack:
        value -= 45
    return clamp(value * 0.94), clamp(value), clamp(value * 1.06)


def wood_pixel(x, y):
    plank = y // 64
    offset = plank * 37
    grain = math.sin((x + offset) * 0.18 + math.sin(y * 0.07) * 2.0)
    grain += 0.35 * math.sin((x + offset) * 0.51)
    variation = noise(x, y, 43) - 0.5
    if y % 64 < 4:
        value = 70 + variation * 20
        return clamp(value * 1.4), clamp(value), clamp(value * 0.55)
    red = 137 + grain * 28 + variation * 30
    green = 84 + grain * 20 + variation * 18
    blue = 39 + grain * 12 + variation * 10
    return clamp(red), clamp(green), clamp(blue)


def ground_pixel(x, y):
    grain = noise(x, y, 61)
    patch = math.sin(x * 0.051) + math.cos(y * 0.067)
    if grain > 0.90:
        return clamp(105 + grain * 35), clamp(82 + grain * 25), clamp(42 + grain * 18)
    red = 65 + patch * 12 + grain * 35
    green = 145 + patch * 20 + grain * 45
    blue = 55 + patch * 8 + grain * 25
    return clamp(red), clamp(green), clamp(blue)


def foliage_pixel(x, y):
    grain = noise(x, y, 73)
    needles = 20 if (x + 2 * y) % 11 < 2 else -12
    red = 45 + grain * 35 + needles * 0.25
    green = 140 + grain * 65 + needles
    blue = 48 + grain * 30 + needles * 0.35
    return clamp(red), clamp(green), clamp(blue)


def bark_pixel(x, y):
    grain = math.sin(x * 0.24 + math.sin(y * 0.035) * 2.0)
    variation = noise(x, y, 83) - 0.5
    red = 82 + grain * 20 + variation * 24
    green = 48 + grain * 13 + variation * 16
    blue = 26 + grain * 8 + variation * 10
    return clamp(red), clamp(green), clamp(blue)


def sandstone_pixel(x, y):
    grain = noise(x, y, 97)
    strata = math.sin(y * 0.11 + math.sin(x * 0.025) * 2.0) * 14
    red = 188 + strata + grain * 30
    green = 105 + strata * 0.55 + grain * 22
    blue = 55 + strata * 0.25 + grain * 14
    return clamp(red), clamp(green), clamp(blue)


def robot_armor_pixel(x, y):
    grain = noise(x, y, 107)
    panel = -28 if x % 64 < 2 or y % 64 < 2 else 0
    highlight = 18 if x % 64 in (3, 4) or y % 64 in (3, 4) else 0
    scratch = -22 if (x * 5 + y * 2) % 149 < 2 else 0
    value = clamp(218 + grain * 30 + panel + highlight + scratch)
    return value, clamp(value + 2), clamp(value + 5)


def point_in_polygon(x, y, polygon):
    inside = False
    previous = polygon[-1]
    for current in polygon:
        x1, y1 = previous
        x2, y2 = current
        if (y1 > y) != (y2 > y):
            intersection = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < intersection:
                inside = not inside
        previous = current
    return inside


def scaled_polygon(polygon, center, scale):
    return [
        (center[0] + (x - center[0]) * scale, center[1] + (y - center[1]) * scale)
        for x, y in polygon
    ]


def make_emblem_polygons():
    outer = [(64, 8), (108, 24), (108, 62), (88, 100), (64, 120), (40, 100), (20, 62), (20, 24)]
    inner = scaled_polygon(outer, (64, 64), 0.80)
    star = []
    for index in range(10):
        angle = -math.pi * 0.5 + index * math.pi / 5
        radius = 38 if index % 2 == 0 else 17
        star.append((64 + math.cos(angle) * radius, 62 + math.sin(angle) * radius))
    return outer, inner, star


EMBLEM_OUTER, EMBLEM_INNER, EMBLEM_STAR = make_emblem_polygons()


def emblem_pixel(x, y):
    px, py = x + 0.5, y + 0.5
    if not point_in_polygon(px, py, EMBLEM_OUTER):
        return 0, 0, 0, 0
    color = (244, 196, 94, 255)
    if point_in_polygon(px, py, EMBLEM_INNER):
        color = (23, 59, 94, 255)
    if point_in_polygon(px, py, EMBLEM_STAR):
        color = (244, 196, 94, 255)
    if (px - 64) ** 2 + (py - 62) ** 2 < 100:
        color = (255, 241, 184, 255)
    return color


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    save_png("explorer_surface.png", SIZE, SIZE, explorer_pixel)
    save_png("robot_armor.png", SIZE, SIZE, robot_armor_pixel)
    save_png("stone.png", SIZE, SIZE, stone_pixel)
    save_png("wood.png", SIZE, SIZE, wood_pixel)
    save_png("ground.png", SIZE, SIZE, ground_pixel)
    save_png("foliage.png", SIZE, SIZE, foliage_pixel)
    save_png("bark.png", SIZE, SIZE, bark_pixel)
    save_png("sandstone.png", SIZE, SIZE, sandstone_pixel)
    save_png("explorer_emblem.png", 128, 128, emblem_pixel, alpha=True)


if __name__ == "__main__":
    main()
