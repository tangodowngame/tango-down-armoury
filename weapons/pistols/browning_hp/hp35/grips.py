"""The black plastic grips, one screw each, with a smooth rounded border."""
from weapon_kit import mesh
from weapon_kit.pistol import controls

from . import frame, shading
from .frame import RELIEF, made, mm

BACK, CROWN = 11.2, frame.PANEL_OUT
# the outline, clockwise from the front of the top: (column, row, rounding's reach and drop in mm)
TOP = ((426.8, 266.8, 3.0, 2.3), (370, 266.95, 2.7, 2.3), (312, 267.2, 2.7, 2.3), (297, 268.5, 2.7, 2.4), (283, 273.5, 2.6, 2.6),
       (268, 282, 2.6, 2.8), (253, 291, 2.6, 2.9), (240, 301, 2.6, 3.0))
REAR = ((230.5, 312, 2.6, 3.1), (221, 333, 2.6, 3.1), (211, 362, 2.6, 3.1), (200, 400, 2.6, 3.1),
        (192.5, 420, 2.6, 3.1), (179, 449.5, 2.6, 3.1), (155.5, 499, 2.6, 3.1),
        (138, 538, 2.6, 3.1), (124.5, 576, 2.6, 3.1), (106, 637, 2.6, 3.1),
        (91.5, 691, 2.6, 3.1), (77.5, 746, 2.6, 3.1), (75, 762, 2.6, 3.1), (76, 776, 2.6, 3.0), (80.5, 786.6, 2.6, 2.9),
        (88.5, 794.4, 2.7, 2.8))
FOOT = ((98, 796.4, 3.3, 2.7), (200, 794.6, 3.4, 2.7), (308, 792.6, 3.4, 2.7))
FRONT = ((314.6, 762, 3.4, 2.7), (352, 587, 3.4, 2.7),
         (393.6, 414, 3.4, 2.7), (415, 318, 3.3, 2.6))


def _middle(row):
    return 322 - (row - 280) * (322 - 196) / 500


def crown(col, row):
    """Half the pistol's width over the grips, in mm."""
    off = (col - _middle(row)) / 105
    return CROWN - 1.1 * min(1.4, off * off)


def _panel(side):
    pts = [(c, r, crown(c, r), reach, min(drop, crown(c, r) - BACK - 0.15)) for c, r, reach, drop in (*TOP, *REAR, *FOOT, *FRONT)]
    lines = []
    for row in range(330, 780, 105):
        mid = _middle(row)
        lines += [[(mid + d, row, crown(mid + d, row))] for d in (-52, 0, 52)]
    return lambda bm: RELIEF.one(bm, [RELIEF.edge(pts, 3)], lines, side, BACK)


def _screw_at():
    return mm(crown(185, 535))


def _wells(bm):
    y, z = frame.SCREW
    x = _screw_at()
    for side in (1, -1):
        mesh.lathe(bm, [(0.0, frame.SCREW_R + mm(0.2)), (mm(1.15), frame.SCREW_R + mm(0.2)), (mm(3.55), frame.SCREW_R + mm(2.6))],
                   (side * (x - mm(1.45)), y, z), (side, 0, 0), 24)


def _screws(bm):
    """Domed heads, each cut by its slot into halves."""
    x = _screw_at()
    for side in (1, -1):
        controls.slotted_screw(bm, frame.SCREW, side, x - mm(2.4), x + mm(0.1), frame.SCREW_R, 91.0, mm(0.8), segs=6)


def build():
    for side, name in ((1, "GripLeft"), (-1, "GripRight")):
        made(name, _panel(side), shading.GRIP, 0.3, segments=1, sharp=40, cut=_wells)
    made("GripScrews", _screws, shading.SCREWS, 0.4, angle=50, segments=1)
