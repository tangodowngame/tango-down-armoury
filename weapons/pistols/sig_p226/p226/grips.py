"""The two plastic panels, which wrap round the back of the handle and meet there."""
import math

import numpy as np

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls

from . import frame, receiver, shading
from .frame import P, Y, Z, made, mm, outline, px

BACK = ((190, 1163), (211, 1175), (228, 1179), (250, 1182), (268, 1183), (281, 1155), (292, 1138), (306, 1122),
        (322, 1111), (341, 1102), (352, 1107), (365, 1116.5), (390, 1116), (420, 1122), (450, 1132), (480, 1146),
        (510, 1160), (550, 1178.5), (600, 1199), (650, 1219), (700, 1232), (750, 1238.5), (800, 1241), (838, 1240),
        (856, 1232), (868, 1217), (876, 1201))
# half width of the panel by row, before the hollow for the thumb and the web of the hand
WIDTH = ((199, 14.4), (208, 15.7), (300, 16.0), (335, 16.7), (362, 17.7), (400, 18.3), (620, 18.3), (780, 18.0),
         (850, 17.7), (870, 17.0), (876, 16.2))
HOLLOW = ((205, 0.0), (235, 2.2), (280, 4.1), (335, 4.4), (375, 2.6), (410, 1.0), (450, 0.0))
HOLLOW_COL = ((205, 1130), (235, 1085), (310, 1045), (350, 1050), (410, 1090), (450, 1120))
ROUND = ((341, 0.7), (356, 5.0), (380, 8.0), (450, 10.0), (700, 11.0), (840, 10.0), (870, 7.0), (876, 6.0))
ROWS = (199, 208, 222, 238, 252, 268, 281, 292, 306, 322, 336, 349, 362, 376, 390, 411, 432, 455, 482, 510, 540, 575, 610,
        645, 680, 715, 760, 810, 840, 858, 869, 876)
EDGE = mm(15.45)
SCREWS = (((1003, 395), 62.0), ((1122, 798), 90.0))
SCREW_R = mm(4.3)
CATCH_RECESS = ((968, 180, 0), (968, 241, 1.0), (1075, 241, 1.0), (1064, 180, 0))


def _at(table, x):
    return float(np.interp(x, [t[0] for t in table], [t[1] for t in table]))


def _back(row):
    """The back's column: straight between the points round the tang, a smooth curve below it."""
    if row <= 365 or row >= 838:
        return _at(BACK, row)
    i = max(k for k, p in enumerate(BACK) if p[0] <= row)
    (r0, a), (r1, b), (r2, c), (r3, d) = BACK[i - 1:i + 3]
    t, h = (row - r1) / (r2 - r1), r2 - r1
    m0, m1 = (c - a) / (r2 - r0) * h, (d - b) / (r3 - r1) * h
    return ((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m0
            + (3 * t ** 2 - 2 * t ** 3) * c + (t ** 3 - t ** 2) * m1)


def _smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def half(col, row):
    """How far the panel stands from the middle of the gun."""
    fall = _smooth((col - _at(HOLLOW_COL, row) + 45) / 100)
    return mm(_at(WIDTH, row) - _at(HOLLOW, row) * fall)


def _ring(side, row):
    front, back, r = Y(_at(receiver.PANEL_FRONT[side], row)), Y(_back(row)), mm(_at(ROUND, row))
    ahead = [front + mm(d) for d in (0.0, 1.6, 3.8, 6.5, 9.5)]
    end = back - r
    ys = ahead + [ahead[-1] + (end - ahead[-1]) * t for t in (0.2, 0.4, 0.6, 0.8, 1.0)]
    pts = [(mm(0.04), front)]
    for y in ys:
        full = half(y / px(1) + 1088.0, row)
        edge = min(EDGE, full)
        pts.append((edge + (full - edge) * _smooth((y - front) / mm(9.5)) ** 0.7, y))
    wide = pts[-1][0]
    for k in range(1, 7):
        a = math.pi / 2 * k / 6
        pts.append((max(wide * math.cos(a), mm(0.04)), end + r * math.sin(a)))
    return [(side * x, y, Z(row)) for x, y in pts]


def _panel(side):
    return lambda bm: mesh.loft(bm, [_ring(side, row) for row in ROWS])


def _inside(side):
    """Hollowed for the handle, and for the tang above it."""
    low = [(700, 150), (receiver.frame_back(150) + 1, 150), (receiver.frame_back(880) + 1, 880), (880, 900), (700, 900)]

    def build(bm):
        x0, x1 = sorted((-side * mm(3), side * (frame.HANDLE_HALF + mm(0.12))))
        mesh.prism(bm, [P(*p) for p in low], x0, x1)
    return build


def _above(side):
    def build(bm):
        x0, x1 = sorted((-side * mm(3), side * mm(10.2)))
        mesh.prism(bm, [P(*p) for p in ((700, 150), (1260, 150), (1260, 350), (700, 350))], x0, x1)
    return build


def _reliefs(side):
    def build(bm):
        y, z = frame.MAG_BUTTON
        mesh.cylinder(bm, (side * mm(12), y, z), (side * mm(22), y, z), mm(5.4), 24)
        for at, _ in SCREWS:
            y, z = P(*at)
            mesh.cylinder(bm, (side * (half(*at) - mm(1.2)), y, z), (side * mm(22), y, z), SCREW_R + mm(0.12), 14)
        if side > 0:
            mesh.prism(bm, mesh.fillet(outline(CATCH_RECESS), 0.0, 2), mm(8), mm(22))
    return build


def _screws(bm):
    for at, slot in SCREWS:
        for side in (1, -1):
            controls.slotted_screw(bm, P(*at), side, mm(15.5), half(*at) + mm(0.35), SCREW_R, slot, mm(1.1), segs=8)


def build():
    for side, name in ((1, "GripLeft"), (-1, "GripRight")):
        made(name, _panel(side), shading.GRIP, 0.3, segments=1, sharp=42, first=(_inside(side), _above(side)),
             cut=_reliefs(side))
    made("GripScrews", _screws, shading.STEEL, 0.15, angle=TURNED, segments=1)
