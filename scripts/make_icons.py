# -*- coding: utf-8 -*-
"""Генератор PNG-иконок PWA из геометрии assets/img/favicon.svg (без внешних библиотек).

Запуск: python3 scripts/make_icons.py
"""

import math
import os
import struct
import zlib

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "img")

BG = (20, 18, 24)
C1 = (208, 188, 255)   # #D0BCFF
C2 = (125, 211, 252)   # #7DD3FC

A_OUTER = [(10, 22), (14.2, 10), (17.1, 10), (21.3, 22),
           (18.1, 22), (17.25, 19.6), (14.0, 19.6), (13.15, 22)]
A_HOLE = [(14.7, 17.2), (16.55, 17.2), (15.65, 14.2)]


def grad(x, y):
    t = max(0.0, min(1.0, ((x - 4) + (y - 4)) / 48.0))
    return tuple(int(round(C1[i] + (C2[i] - C1[i]) * t)) for i in range(3))


def blend(dst, src, alpha):
    if alpha >= 1.0:
        return src
    return tuple(int(round(dst[i] * (1 - alpha) + src[i] * alpha)) for i in range(3))


def paint_span(pixels, size, a, b, color, alpha=1.0):
    """Заливает отрезок [a, b] в координатах viewBox 0..32 с горизонтальным AA."""
    u = 32.0 / size
    i0 = max(0, int(a / u))
    i1 = min(size - 1, int(b / u))
    for i in range(i0, i1 + 1):
        cov = min((i + 1) * u, b) - max(i * u, a)
        if cov > 0:
            pixels[i] = blend(pixels[i], color, alpha * min(1.0, cov / u))


def poly_spans(y, pts):
    xs = []
    j = len(pts) - 1
    for i in range(len(pts)):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if (yi > y) != (yj > y):
            xs.append((xj - xi) * (y - yi) / (yj - yi) + xi)
        j = i
    xs.sort()
    return list(zip(xs[0::2], xs[1::2]))


def row_pixels(y, size, maskable):
    px = [BG] * size
    g = grad(16, y)

    if maskable:
        paint_span(px, size, 0, 32, blend(BG, g, 0.10))
    else:
        # скруглённый квадрат радиуса 10 и внутренняя область радиуса 8.5
        def round_bounds(yy, r):
            if yy < r:
                dy = r - yy
            elif yy > 32 - r:
                dy = yy - (32 - r)
            else:
                dy = 0
            if dy >= r:
                return None
            dx = math.sqrt(r * r - dy * dy)
            return (r - dx, 32 - r + dx)

        outer = round_bounds(y, 10)
        if outer:
            paint_span(px, size, outer[0], outer[1], g)
            inner = round_bounds(y, 8.5)
            if inner:
                paint_span(px, size, inner[0], inner[1], blend(BG, g, 0.18))

    for a, b in poly_spans(y, A_OUTER):
        paint_span(px, size, a, b, grad((a + b) / 2, y))
    for a, b in poly_spans(y, A_HOLE):
        paint_span(px, size, a, b, BG)

    cy, cx, r = 11.2, 22.2, 1.6
    if abs(y - cy) < r:
        dx = math.sqrt(r * r - (y - cy) ** 2)
        paint_span(px, size, cx - dx, cx + dx, C2)

    return px


def make_png(size, maskable=False):
    u = 32.0 / size
    rows = []
    for py in range(size):
        top = row_pixels((py + 0.25) * u, size, maskable)
        bot = row_pixels((py + 0.75) * u, size, maskable)
        row = bytearray([0])  # filter type 0
        for a, b in zip(top, bot):
            row.extend([(a[0] + b[0]) // 2, (a[1] + b[1]) // 2,
                        (a[2] + b[2]) // 2, 255])
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9))
            + chunk(b"IEND", b""))


def main():
    os.makedirs(OUT, exist_ok=True)
    for name, size, maskable in [
        ("icon-192.png", 192, False),
        ("icon-512.png", 512, False),
        ("icon-maskable-512.png", 512, True),
    ]:
        path = os.path.join(OUT, name)
        with open(path, "wb") as f:
            f.write(make_png(size, maskable))
        print("generated", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
