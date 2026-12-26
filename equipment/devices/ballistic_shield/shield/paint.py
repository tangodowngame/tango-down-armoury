"""Scratches, scrapes, dust, stitching and moulded lines, drawn flat in millimetres and laid on by `loc`."""
import math

import bpy
import numpy as np

from . import frame as F


class Sheet:
    """Three grey layers over a rectangle of flat millimetres, read by a finish as red, green and blue."""

    def __init__(self, x0, y0, x1, y1, ppm):
        self.x0, self.y0, self.ppm = x0, y0, ppm
        self.w, self.h = round((x1 - x0) * ppm), round((y1 - y0) * ppm)
        self.a = np.zeros((self.h, self.w, 3), np.float32)
        self.y, self.x = np.mgrid[0:self.h, 0:self.w].astype(np.float32) / ppm + 0.5 / ppm
        self.x += x0
        self.y += y0

    def add(self, layer, mask, gain=1.0):
        self.a[..., layer] = np.maximum(self.a[..., layer], np.clip(mask * gain, 0.0, 1.0))

    def stroke(self, layer, points, width, strength):
        """A thin line along points (x, y, pressure), soft at its sides."""
        r = max(1, math.ceil(width * self.ppm * 0.5 + 1))
        for x, y, p in points:
            cx, cy = (x - self.x0) * self.ppm - 0.5, (y - self.y0) * self.ppm - 0.5
            i0, i1, j0, j1 = int(cx) - r, int(cx) + r + 2, int(cy) - r, int(cy) + r + 2
            if i0 < 0 or j0 < 0 or i1 > self.w or j1 > self.h:
                continue
            jj, ii = np.mgrid[j0:j1, i0:i1]
            m = np.clip(width * self.ppm * 0.5 + 0.5 - np.hypot(ii - cx, jj - cy), 0.0, 1.0) * p * strength
            win = self.a[j0:j1, i0:i1, layer]
            np.maximum(win, m, out=win)

    def scratch(self, rng, layer, x, y, angle, length, width, strength):
        n = max(4, int(length * self.ppm / 0.7))
        curve = rng.normal(0, 0.12) / max(length, 1.0)
        t = np.linspace(0, 1, n)
        head = angle + curve * t * length
        dx, dy = np.cumsum(np.cos(head)) * length / n, np.cumsum(np.sin(head)) * length / n
        skip = np.interp(t * length, np.arange(0, length + 6, 3.0), rng.uniform(0.1, 1.0, len(np.arange(0, length + 6, 3.0))))
        press = np.minimum(1.0, np.minimum(t, 1 - t) * 6) * skip
        self.stroke(layer, zip(x + dx, y + dy, press), width, strength)

    def image(self, name):
        img = bpy.data.images.new(name, self.w, self.h, alpha=False)
        img.colorspace_settings.name = "Non-Color"
        img.pixels.foreach_set(np.concatenate([self.a, np.ones((self.h, self.w, 1), np.float32)], 2).ravel())
        img.update()
        img.pack()
        return img


def noise(sheet, rng, cell):
    """Smooth random blobs about `cell` mm across, from 0 to 1."""
    gw, gh = int(sheet.w / sheet.ppm / cell) + 3, int(sheet.h / sheet.ppm / cell) + 3
    g = rng.random((gh, gw)).astype(np.float32)
    fx, fy = (sheet.x - sheet.x0) / cell, (sheet.y - sheet.y0) / cell
    ix, iy = fx.astype(int), fy.astype(int)
    tx, ty = fx - ix, fy - iy
    tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
    return (g[iy, ix] * (1 - tx) + g[iy, ix + 1] * tx) * (1 - ty) + (g[iy + 1, ix] * (1 - tx) + g[iy + 1, ix + 1] * tx) * ty


def box(x, y, cx, cy, hw, hh, r=0.0):
    """Distance outside a rounded rectangle, negative inside."""
    qx, qy = np.abs(x - cx) - hw + r, np.abs(y - cy) - hh + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def near(dist, reach):
    return np.where(dist < 0, 1.0, np.exp(-np.maximum(dist, 0) / reach))


def face(side):
    """Red: scuffed coating. Green: scraped through to the shell. Blue: dirt that has settled."""
    s = Sheet(-F.HALF_U - 2, 0.0, F.HALF_U + 2, F.HEIGHT, 3.0)
    rng = np.random.default_rng(11 if side > 0 else 23)
    front = side > 0
    for _ in range(95 if front else 38):
        a = rng.choice([0.0, math.pi / 2, 0.9, -0.7]) + rng.normal(0, 0.35)
        s.scratch(rng, 0, rng.uniform(-235, 235), rng.uniform(20, 890), a, rng.gamma(2.0, 17.0) + 6, rng.uniform(0.35, 0.9),
                  rng.uniform(0.2, 0.75))
    # Sets of parallel lines, where it has been leant on a wall or dragged along a door frame.
    for _ in range(11 if front else 4):
        x, y, a = rng.uniform(-200, 200), rng.uniform(60, 860), rng.normal(0.0, 0.5) + rng.choice([0.0, 1.3])
        for _ in range(rng.integers(5, 12)):
            s.scratch(rng, 0, x + rng.normal(0, 7), y + rng.normal(0, 7), a + rng.normal(0, 0.03), rng.uniform(25, 80),
                      rng.uniform(0.35, 0.8), rng.uniform(0.2, 0.55))
    # The bottom edge meets floors, steps and kerbs.
    for _ in range(230 if front else 90):
        y = 18.0 + rng.exponential(24.0 if front else 13.0)
        s.scratch(rng, 0, rng.uniform(-245, 215), y, rng.normal(0.0, 0.22), rng.uniform(6, 48), rng.uniform(0.4, 1.3),
                  rng.uniform(0.35, 1.0) * math.exp(-y / 160))
    for _ in range(34 if front else 9):
        y = 19.0 + rng.exponential(11.0)
        s.scratch(rng, 1, rng.uniform(-240, 215), y, rng.normal(0.0, 0.18), rng.uniform(5, 26), rng.uniform(0.7, 1.6),
                  rng.uniform(0.6, 1.0))
    edge = -box(s.x, s.y, 0, F.HEIGHT / 2, F.HALF_U - F.TRIM_WIDTH, F.HEIGHT / 2 - F.TRIM_WIDTH, F.CORNER - F.TRIM_WIDTH)
    dirt = 0.55 * np.exp(-np.maximum(edge, 0) / 5.0) + 0.55 * np.exp(-s.y / 55.0) * noise(s, rng, 22.0)
    frame = box(s.x, s.y, 0, F.WINDOW_V, *F.FRAME_OUTER, 20.0)
    dirt = np.maximum(dirt, 0.6 * near(frame, 4.0))
    if not front:
        for place, a0, a1, b0, b1 in ((F.at_hand, -F.PAD_HALF_A, F.PAD_HALF_A, *F.PAD_B), (F.at_hand, -52, 52, -46, 46),
                                      *((F.at_hand, k * F.LEG_A - 15, k * F.LEG_A + 15, -38, 38) for k in (-1, 1)),
                                      *((F.at_strap, k * F.ANCHOR_A - 12, k * F.ANCHOR_A + 12, -49, 49) for k in (-1, 1))):
            u, v = place(0, 0)
            a = (s.x - u) * F.BAR[0] + (s.y - v) * F.BAR[1]
            b = (s.x - u) * F.FORE[0] + (s.y - v) * F.FORE[1]
            dirt = np.maximum(dirt, 0.75 * near(box(a, b, (a0 + a1) / 2, (b0 + b1) / 2, (a1 - a0) / 2, (b1 - b0) / 2, 12), 5.0))
        u, v, hw, hh = F.LABEL
        dirt = np.maximum(dirt, 0.4 * near(box(s.x, s.y, u, v, hw, hh, 4), 2.0))
    s.add(2, dirt)
    return s


def webbing(length, sewn):
    """Red: stitching. Green: fluffed, paler edges. Along the strap by across it."""
    s = Sheet(-4.0, -F.WEB_HALF - 3, length + 4, F.WEB_HALF + 3, 5.0)
    rng = np.random.default_rng(5)
    x0, x1 = sewn
    e = F.WEB_HALF - 5.0
    corners = [(x0, -e), (x1, -e), (x1, e), (x0, e), (x0, -e), (x1, e), (x1, -e), (x0, e)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:]):
        n = math.dist((ax, ay), (bx, by))
        for k in range(int(n / 3.2)):
            t0, t1 = k * 3.2 / n, (k * 3.2 + 2.2) / n
            s.stroke(0, [(ax + (bx - ax) * t, ay + (by - ay) * t, 1.0) for t in np.linspace(t0, t1, 12)], 1.0, 1.0)
    s.add(1, np.clip((np.abs(s.y) - F.WEB_HALF + 2.2) / 2.2, 0, 1) * (0.35 + 0.65 * noise(s, rng, 6.0)))
    return s


def foam():
    """Red: moulded grooves. Green: pressed-in and rubbed patches. Blue: small nicks. In the pad's own axes."""
    b0, b1 = F.PAD_B
    hh = (b1 - b0) / 2
    s = Sheet(-F.PAD_HALF_A - 2, -hh - 2, F.PAD_HALF_A + 2, hh + 2, 4.0)
    rng = np.random.default_rng(8)
    inner = box(s.x, s.y, 0, 0, F.PAD_HALF_A - 14, hh - 14, 14)
    groove = np.clip(1 - np.abs(inner) / 1.7, 0, 1)
    for y in (-hh / 3, hh / 3):
        groove = np.maximum(groove, np.where(inner < 0, np.clip(1 - np.abs(s.y - y) / 1.7, 0, 1), 0))
    s.add(0, groove)
    s.add(1, np.exp(-(s.x / 34) ** 2) * (0.55 + 0.45 * noise(s, rng, 30.0)) * 0.8)
    for _ in range(26):
        s.scratch(rng, 2, rng.uniform(-60, 60), rng.uniform(-hh + 8, hh - 8), rng.uniform(0, 3.1), rng.uniform(3, 14), 0.8,
                  rng.uniform(0.4, 0.9))
    return s


def panel():
    """Red: scratches. Blue: dirt at the edge."""
    u, v, hw, hh = F.PANEL
    s = Sheet(u - hw - 2, v - hh - 2, u + hw + 2, v + hh + 2, 4.0)
    rng = np.random.default_rng(31)
    for _ in range(60):
        s.scratch(rng, 0, rng.uniform(u - hw, u + hw - 20), rng.uniform(v - hh + 4, v + hh - 4), rng.normal(0, 0.5),
                  rng.uniform(5, 60), rng.uniform(0.3, 0.8), rng.uniform(0.3, 0.9))
    s.add(2, np.exp(-np.maximum(-box(s.x, s.y, u, v, hw, hh, 6), 0) / 3.0) * 0.6 + 0.25 * noise(s, rng, 35.0))
    return s
