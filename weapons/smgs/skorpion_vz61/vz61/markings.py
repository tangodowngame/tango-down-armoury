import math

from weapon_kit.decal import Decal

from .frame import P, mm, px

LETTER = mm(2.2)
DIGIT = mm(3.4)
RED_DOT = (803, 268, mm(1.6))


def _pointer(col, row, toward, length=px(26), width=px(7)):
    y, z = P(col, row)
    ty, tz = P(*toward)
    dy, dz = ty - y, tz - z
    n = (dy * dy + dz * dz) ** 0.5
    dy, dz = dy / n, dz / n
    h, w = length / 2, width / 2
    return [(y + dy * h, z + dz * h), (y - dz * w, z + dy * w), (y - dy * h, z - dz * h),
            (y + dz * w, z - dy * w)]


def decal():
    from . import lower
    pivot = lower.SELECTOR_PIVOT
    y0, z0 = P(560, 300)
    y1, z1 = P(1135, 200)
    d = Decal("VZ61_Marks_Left", (y0, z0, y1 - y0, z1 - z0))
    for text, (c, r), (pc, pr) in (("20", (986, 270), (1003, 281)),
                                   ("1", (1077, 277), (1052, 281)),
                                   ("0", (1102, 270), (1082, 249))):
        y, z = P(c, r)
        d.text([text], y, z + DIGIT, DIGIT)
        d.shape(_pointer(pc, pr, pivot))
    y, z = P(650, 223)
    d.text(["CZECH REPUBLIC"], y, z + LETTER, LETTER, spacing=1.05)
    y, z = P(877, 270)
    d.text(["MADE IN", "CZECH REPUBLIC"], y, z + LETTER, LETTER, pitch=1.7, spacing=1.05)
    c, r, rad = RED_DOT
    y, z = P(c, r)
    d.shape([(y + rad * math.cos(a), z + rad * math.sin(a))
             for a in (2 * math.pi * k / 24 for k in range(24))], cut=False, paint="red")
    return d
