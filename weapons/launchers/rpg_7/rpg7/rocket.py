"""The PG-7V as it is loaded, one object that slides out of the muzzle. Only its outside is
modelled: the tail fins are folded away inside the closed booster tube. The head's radii come
from the side picture and the lengths behind it from the drawing."""
import math

from weapon_kit import mesh

from . import shading
from .frame import BORE_Z, MUZZLE_Y, Y, mm, rocket
from .shapes import AXIS_Y, lathe_part

METAL, PAINT, CARD = range(3)
HEAD = [(7.5, 8.4), (8.6, 9.6), (29.2, 9.6), (29.6, 11.2), (31.5, 11.8), (68, 12.1), (80, 14.2),
        (146, 26.6), (211.5, 39.6), (215.0, 42.6),
        (250.0, 42.8), (251.0, 42.1), (262.0, 42.1), (272, 41.2), (296, 37.0), (340, 29.8),
        (390, 22.0), (404, 20.4), (408.6, 20.2), (409.4, 21.4), (463.5, 21.4),
        (465.5, 20.9)]
NOSE_END = Y(29.4)
# (mm behind the muzzle, radius)
MOTOR = [(-1.4, 19.9), (17.0, 19.9), (17.4, 19.3), (141.0, 19.3), (141.4, 19.9), (149.0, 19.9),
         (149.4, 19.3), (181.0, 19.3), (181.4, 19.9), (189.0, 19.9), (189.4, 19.3),
         (223.0, 19.3), (223.4, 19.9), (250.0, 19.9), (250.4, 19.4), (526.4, 19.4), (527.0, 18.8),
         (527.0, 17.9), (522.0, 17.9)]
BANDS = ((-3.0, 17.2), (141.2, 149.2), (181.2, 189.2), (223.2, 250.2))
SEGS = 36

NOZZLES, NOZZLE_FRONT, NOZZLE_TIP, NOZZLE_REAR = 6, Y(430.0), Y(461.0), Y(464.4)
NOZZLE_R, NOZZLE_HALF = mm(28.2), mm(8.6)
PIN_Y = MUZZLE_Y + mm(3.4)


def _material(y):
    if y < NOSE_END:
        return METAL
    behind = (y - MUZZLE_Y) * 1000
    if any(a < behind < b for a, b in BANDS):
        return METAL
    return CARD if behind > 250 else PAINT


def _wedge(bm, angle):
    """One of the six nozzles round the neck: a block that rises to the rear."""
    def ring(y, r0, r1, half, crown):
        pts = [(-half, r0), (half, r0), (half, r1 - crown), (half * 0.62, r1), (-half * 0.62, r1),
               (-half, r1 - crown)]
        s, c = math.sin(angle), math.cos(angle)
        return [(u * c + r * s, y, BORE_Z + r * c - u * s) for u, r in pts]
    mesh.loft(bm, [ring(NOZZLE_FRONT, mm(18), mm(21.6), NOZZLE_HALF * 0.6, mm(1.4)),
                   ring(NOZZLE_TIP, mm(18), NOZZLE_R, NOZZLE_HALF, mm(1.8)),
                   ring(NOZZLE_REAR, mm(18), mm(21.8), NOZZLE_HALF, mm(1.2))])


def _rocket(bm):
    line = [(Y(c), mm(r)) for c, r in HEAD] + [(MUZZLE_Y + mm(d), mm(r)) for d, r in MOTOR]
    mesh.lathe(bm, [(y - line[0][0], r) for y, r in line], (0, line[0][0], BORE_Z), AXIS_Y, SEGS)
    for f in bm.faces:
        f.material_index = _material(f.calc_center_median().y)
    for k in range(NOZZLES):
        with mesh.material(PAINT):
            _wedge(bm, 2 * math.pi * k / NOZZLES + math.pi / 6)
    with mesh.material(METAL):
        mesh.lathe(bm, [(0, mm(1.9)), (mm(4.2), mm(1.9)), (mm(4.6), mm(1.5))],
                   (0, PIN_Y, BORE_Z + mm(18.2)), (0, 0, 1), 12)


def _nozzle_holes(bm):
    """A round mouth in each nozzle's sloping rear face, square to it."""
    dy, dr = NOZZLE_REAR - NOZZLE_TIP, NOZZLE_R - mm(21.8)
    for k in range(NOZZLES):
        a = 2 * math.pi * k / NOZZLES + math.pi / 6
        out = (math.sin(a), math.cos(a))
        r, y = (NOZZLE_R + mm(21.8)) / 2 - mm(0.3), (NOZZLE_TIP + NOZZLE_REAR) / 2
        centre = (out[0] * r, y, BORE_Z + out[1] * r)
        n = math.hypot(dy, dr)
        axis = (out[0] * dy / n, dr / n, out[1] * dy / n)
        start = tuple(c - v * mm(4.0) for c, v in zip(centre, axis))
        mesh.cylinder(bm, start, tuple(c + v * mm(3.0) for c, v in zip(centre, axis)), mm(2.2), 12)


def build():
    lathe_part(rocket, "PG7V", _rocket,
               [shading.ALUMINIUM, shading.OLIVE, shading.CARD],
               (0.0, MUZZLE_Y, BORE_Z), sharp=30, cut=_nozzle_holes)
