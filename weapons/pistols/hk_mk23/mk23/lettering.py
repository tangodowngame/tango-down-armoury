"""The slide's engraved face: plain upright strokes of one width, each letter drawn in a box one unit high."""
import math

import numpy as np

STROKE = 0.135


def _arc(cx, cy, rx, ry, a0, a1, steps=8):
    return [(cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
            for a in (a0 + (a1 - a0) * k / steps for k in range(steps + 1))]


# letter: (width, strokes)
LETTERS = {
    "A": (0.62, ([(0, 0), (0.31, 1), (0.62, 0)], [(0.1, 0.3), (0.52, 0.3)])),
    "C": (0.5, (_arc(0.27, 0.73, 0.27, 0.27, 20, 180) + _arc(0.27, 0.27, 0.27, 0.27, 180, 340),)),
    "H": (0.54, ([(0, 0), (0, 1)], [(0.54, 0), (0.54, 1)], [(0, 0.5), (0.54, 0.5)])),
    "K": (0.56, ([(0, 0), (0, 1)], [(0.54, 1), (0, 0.4)], [(0.18, 0.6), (0.56, 0)])),
    "M": (0.68, ([(0, 0), (0, 1), (0.34, 0.38), (0.68, 1), (0.68, 0)],)),
    "R": (0.52, ([(0, 0), (0, 1), (0.25, 1)] + _arc(0.25, 0.73, 0.25, 0.27, 90, -90) + [(0, 0.46)], [(0.26, 0.46), (0.52, 0)])),
    "a": (0.42, (_arc(0.2, 0.5, 0.22, 0.2, 150, 0, 6) + [(0.42, 0)], [(0.42, 0.4), (0.18, 0.4)] + _arc(0.18, 0.2, 0.18, 0.2, 90, 270) + [(0.42, 0.06)])),
    "l": (0.16, ([(0, 1), (0, 0.14), (0.05, 0.02), (0.16, 0)],)),
    "o": (0.44, (_arc(0.22, 0.35, 0.22, 0.35, 0, 360, 16),)),
    "t": (0.3, ([(0.1, 0.95), (0.1, 0.14), (0.16, 0.02), (0.3, 0)], [(0, 0.7), (0.3, 0.7)])),
    "u": (0.42, ([(0, 0.7), (0, 0.2)] + _arc(0.2, 0.2, 0.2, 0.2, 180, 300, 5) + [(0.42, 0.14)], [(0.42, 0.7), (0.42, 0)])),
    "2": (0.5, (_arc(0.25, 0.75, 0.24, 0.25, 170, -30) + [(0, 0), (0.5, 0)],)),
    "3": (0.5, (_arc(0.24, 0.76, 0.23, 0.24, 160, -90) + _arc(0.24, 0.26, 0.26, 0.26, 90, -160),)),
    "4": (0.54, ([(0.34, 1), (0, 0.24), (0.54, 0.24)], [(0.4, 0.5), (0.4, 0)])),
    "5": (0.5, ([(0.46, 1), (0.05, 1), (0.03, 0.55)] + _arc(0.24, 0.32, 0.26, 0.32, 125, -155),)),
    ".": (0.0, ([(0, 0), (0, 0.03)],)),
}
GAP = 0.27


def _stroke(points, w):
    tris = []
    for a, b in zip(points, points[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        if n < 1e-6:
            continue
        nx, ny = -dy / n * w / 2, dx / n * w / 2
        p = [(a[0] + nx, a[1] + ny), (a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny)]
        tris += [np.array((p[0], p[1], p[2])), np.array((p[0], p[2], p[3]))]
    for x, y in points:
        ring = [(x + w / 2 * math.cos(math.pi * k / 4), y + w / 2 * math.sin(math.pi * k / 4)) for k in range(9)]
        tris += [np.array(((x, y), p, q)) for p, q in zip(ring, ring[1:])]
    return tris


def text_tris(text, weight=1.0):
    """The triangles of a line of text, one unit high between the middles of its strokes."""
    tris, x = [], 0.0
    for letter in text:
        wide, strokes = LETTERS[letter]
        for points in strokes:
            tris += [t + (x, 0.0) for t in _stroke(points, STROKE * weight)]
        x += wide + GAP
    return tris
