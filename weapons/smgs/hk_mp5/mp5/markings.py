import math

import bpy
import numpy as np

from .frame import P, mm
from .trigger_group import HALF as HOUSING_HALF, SELECTOR_AXIS

NAME = "MP5_Markings"
N = 1024
AXIS = P(*SELECTOR_AXIS)
TIP = P(347, 128.5)
R = math.hypot(TIP[0] - AXIS[0], TIP[1] - AXIS[1])
MID = math.atan2(TIP[1] - AXIS[1], TIP[0] - AXIS[0])
WINDOW = (AXIS[0] - mm(12.5), AXIS[1] - mm(4), mm(72))
LINE = mm(0.55)
SYMBOLS = [
    ("full", (-45.6, 20.3, 7.6, 12.2), 8, "red", ((-16.3, 7.6), (-6.5, 4.4))),
    ("burst", (-30.0, -14.0, -1.2, 3.6), 3, "red", ((-14.0, 1.2), (-5.4, 1.0))),
    ("single", (-24.2, -14.0, -11.2, -6.2), 1, "red", ((-14.0, -9.0), (-6.4, -5.4))),
    ("safe", (-9.0, 1.1, -20.8, -16.3), 1, "white", ((-7.3, -16.3), (-3.6, -8.2))),
]


def _grid(n):
    y0, z0, size = WINDOW
    t = (np.arange(n) + 0.5) / n - 0.5
    return np.meshgrid(y0 + t * size, z0 + t * size)


def _round(ys, zs, cy, cz, length, width):
    s = (cy + length / 2) - ys
    t = np.abs(zs - cz)
    case = 0.55 * length
    body = (s >= 0) & (s <= case) & (t <= width / 2)
    k = np.clip((s - case) / (length - case), 0, 1)
    nose = (s > case) & (s <= length) & (t <= width / 2 * np.sqrt(1 - k * k))
    return body | nose


def _outline(ys, zs, cy, cz, length, width):
    outer = _round(ys, zs, cy, cz, length, width)
    inner = _round(ys, zs, cy, cz, length - 2 * LINE, width - 2 * LINE)
    return outer & ~inner


def _frame(ys, zs, y0, y1, z0, z1):
    box = (ys >= y0) & (ys <= y1) & (zs >= z0) & (zs <= z1)
    inside = (ys > y0 + LINE) & (ys < y1 - LINE) & (zs > z0 + LINE) & (zs < z1 - LINE)
    return box & ~inside


def _bar(ys, zs, a, b, half):
    a, b = np.array(a), np.array(b)
    d = b - a
    t = np.clip(((ys - a[0]) * d[0] + (zs - a[1]) * d[1]) / d.dot(d), 0, 1)
    return np.hypot(ys - (a[0] + t * d[0]), zs - (a[1] + t * d[1])) <= half


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return n.x > 0.9 and abs(c.x - HOUSING_HALF) < mm(0.3)


BOOST = 2.0


def raster(n=N, ss=2):
    ys, zs = _grid(n * ss)
    paint = {"red": np.zeros(ys.shape, bool), "white": np.zeros(ys.shape, bool),
             "burst": np.zeros(ys.shape, bool)}
    ay, az = AXIS
    for name, (f, r, b, t), count, colour, lead in SYMBOLS:
        y0, y1, z0, z1 = ay + mm(f), ay + mm(r), az + mm(b), az + mm(t)
        mark = _frame(ys, zs, y0, y1, z0, z1)
        gap = mm(0.5)
        h = (z1 - z0) - 2 * (LINE + gap)
        pitch = ((y1 - y0) - 2 * (LINE + gap)) / count
        length = min(pitch * 0.88, h * 3)
        width = min(h, length / 2)
        for k in range(count):
            cy = y0 + LINE + gap + pitch * (k + 0.5)
            mark |= _outline(ys, zs, cy, (z0 + z1) / 2, length, width)
            if name == "safe":
                d = width / 2
                mark |= _bar(ys, zs, (cy - d, (z0 + z1) / 2 - d), (cy + d, (z0 + z1) / 2 + d),
                             LINE / 2)
                mark |= _bar(ys, zs, (cy - d, (z0 + z1) / 2 + d), (cy + d, (z0 + z1) / 2 - d),
                             LINE / 2)
        (p0, p1) = lead
        mark |= _bar(ys, zs, (ay + mm(p0[0]), az + mm(p0[1])), (ay + mm(p1[0]), az + mm(p1[1])),
                     LINE / 2)
        paint["burst" if name == "burst" else colour] |= mark
    paint["white"] &= ~(paint["red"] | paint["burst"])
    paint["burst"] &= ~paint["red"]
    rgb = np.stack([paint["red"], paint["white"], paint["burst"]], axis=-1).astype(np.float32)
    return rgb.reshape(n, ss, n, ss, 3).mean(axis=(1, 3))


def image():
    img = bpy.data.images.get(NAME)
    if img is not None:
        return img
    rgb = raster()
    img = bpy.data.images.new(NAME, N, N, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.ones((N, N, 4), np.float32)
    rgba[..., :3] = rgb
    img.pixels.foreach_set(rgba.ravel())
    return img
