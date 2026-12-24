"""The PGO-7 on its bracket, clamped to the rail on the left of the chamber. Its side outline is
read off the picture of the RPG-7V with the sight fitted, set to our rail by the rail in that
picture; how far out it stands is judged from the three-quarter pictures."""
import math

from weapon_kit import mesh

from . import shading
from .frame import BORE_Z, P, mm, optic
from .shapes import lathe_part, screw, turned

RAIL_Y = P(765, 160)[0]
SCALE = 0.2655  # mm per pixel of the enlarged picture
AXIS_X = mm(39.0)
HALF = mm(10.5)


def at(x, y):
    return RAIL_Y + mm((x - 1055) * SCALE), BORE_Z + mm((553 - y) * SCALE)


def outline(points):
    return [(*at(x, y), mm(r)) for x, y, r in points]


def tube(bm, line, z, segs=24, closed=False):
    """(picture column, radius in mm) turned about the sight's own axis at picture row z."""
    turned(bm, [(at(x, 0)[0], mm(r)) for x, r in line], segs, AXIS_X, at(0, z)[1], closed)


FOOT = [(1056, 548, 3), (1100, 540, 3), (1150, 500, 12), (1160, 440, 0), (1338, 440, 0),
        (1348, 505, 12), (1390, 540, 3), (1440, 548, 3), (1440, 640, 2), (1056, 648, 2)]
FOOT_X = (mm(37.4), mm(42.6))
COLUMN = [(1160, 330, 0), (1160, 505, 4), (1338, 505, 4), (1338, 310, 0)]
COLUMN_X = (mm(32.6), mm(45.4))
JAWS = ((548, 563), (631, 647))
PRISM = [(1100, 60, 3), (1122, 47, 3), (1165, 47, 3), (1272, 132, 5), (1276, 205, 4), (1340, 208, 3),
         (1340, 330, 4), (1160, 345, 4), (1128, 305, 6), (1142, 262, 6), (1100, 215, 6)]
DRUM = [(1042, 16.4), (1045, 17.6), (1146, 17.6), (1150, 16.4)]
FRONT = [(992, 14.4), (994, 15.4), (1043, 15.4), (1043, 12.6), (1006, 12.6)]
LOBE = [(1034, 8.4), (1038, 9.8), (1118, 9.8), (1122, 8.4)]
EYE = [(1330, 13.6), (1348, 13.6), (1349, 16.4), (1352, 16.8), (1426, 16.8), (1429, 16.4)]
CUP = [(1428, 15.4), (1440, 17.6), (1450, 15.8), (1461, 18.8), (1472, 16.6), (1484, 20.2),
       (1494, 18.8), (1505, 23.0), (1513, 26.4), (1515, 26.4), (1511, 23.0), (1500, 17.0),
       (1436, 11.6), (1428, 11.6)]
LAMP = ((1200, 495), 32.0, 9.6)


def _bracket(bm):
    mesh.slab(bm, outline(FOOT), *FOOT_X, mm(0.6), steps=1)
    mesh.slab(bm, outline(COLUMN), *COLUMN_X, mm(1.6), steps=1)
    for r0, r1 in JAWS:
        jaw = [(1062, r0, 1), (1434, r0, 1), (1434, r1, 1), (1062, r1, 1)]
        mesh.slab(bm, outline(jaw), mm(32.6), mm(38.4), mm(0.6), steps=1)
    (x, y), rise, r = LAMP
    py, pz = at(x, y)
    mesh.lathe(bm, [(0, mm(r - 1.2)), (mm(1.2), mm(r)), (mm(9.0), mm(r)), (mm(9.4), mm(r - 0.8)),
                    (mm(10.6), mm(r - 0.8)), (mm(11.0), mm(r)), (mm(rise), mm(r)),
                    (mm(rise + 1.2), mm(r - 1.2))],
               (mm(49.0), py, pz), (0, 0, 1), 18)


def _lever(bm):
    pts = [(1050, 652, 2), (1240, 640, 3), (1418, 630, 5), (1424, 656, 5), (1250, 668, 3),
           (1092, 704, 3)]
    mesh.slab(bm, outline(pts), mm(42.2), mm(45.6), mm(0.6), steps=1)
    y, z = at(1408, 644)
    mesh.lathe(bm, [(0, mm(5.0)), (mm(6.6), mm(5.0)), (mm(7.4), mm(4.2))], (mm(40.0), y, z),
               (1, 0, 0), 16)


def _body(bm):
    mesh.slab(bm, outline(PRISM), AXIS_X - HALF, AXIS_X + HALF, mm(2.0), steps=2)
    tube(bm, DRUM, 125)
    tube(bm, LOBE, 226, 16)
    tube(bm, EYE, 266)


def _front(bm):
    tube(bm, FRONT, 125, closed=True)


def _knobs(bm):
    y, z = at(1082, 95)
    mesh.lathe(bm, [(0, mm(10.0)), (mm(6.0), mm(10.0)), (mm(7.0), mm(9.0)), (mm(7.0), mm(6.0)),
                    (mm(10.0), mm(6.0)), (mm(10.8), mm(5.2))],
               (AXIS_X + mm(14.0), y, z), (1, 0, 0), 18)
    top = at(1090, 125 - 17.6 / SCALE)
    mesh.lathe(bm, [(0, mm(4.2)), (mm(4.0), mm(4.2)), (mm(4.6), mm(3.6))],
               (AXIS_X, top[0], top[1] - mm(1.6)), (0, 0, 1), 14)
    panel = [(*at(x, y), mm(1)) for x, y in ((1064, 98), (1130, 98), (1130, 152), (1064, 152))]
    mesh.slab(bm, panel, AXIS_X - mm(18.8), AXIS_X - mm(14.0), mm(0.4), steps=1)
    for x, y in ((1073, 107), (1121, 107), (1073, 143), (1121, 143)):
        screw(bm, -1, -(AXIS_X - mm(18.8)), *at(x, y), mm(1.6), mm(1.1), 8)


def _cup(bm):
    tube(bm, CUP, 266, closed=True)


ARM = [(88.0, 90.0), (88.0, 104.0), (91.0, 114.0), (97.0, 120.0), (106.0, 122.6), (114.0, 122.6)]


def _rest(bm):
    """The brow rest: a flat arm curling up and back from the eyepiece collar to a rubber pad."""
    line = mesh.fillet([(RAIL_Y + mm(y), BORE_Z + mm(z), mm(8)) for y, z in ARM], 0.0, closed=False)
    mesh.slab(bm, mesh.strip(line, mm(5.0)), AXIS_X - mm(6.5), AXIS_X + mm(6.5), mm(0.8), steps=1)


def _pad(bm):
    rings = []
    for y, rise, half, high in ((104, 0.0, 9.5, 5.0), (105.5, 0.0, 12.4, 7.2),
                                (131, -1.0, 13.0, 7.0), (136, -2.2, 11.5, 5.6),
                                (137.5, -2.6, 9.0, 3.8)):
        pts = []
        for i in range(20):
            a = 2 * math.pi * i / 20
            c, s = math.cos(a), math.sin(a)
            u = math.copysign(abs(c) ** (2 / 3.4), c)
            v = math.copysign(abs(s) ** (2 / 3.4), s)
            pts.append((AXIS_X + mm(half) * u, RAIL_Y + mm(y),
                        BORE_Z + mm(123.4 + rise) + mm(high) * v))
        rings.append(pts)
    mesh.loft(bm, rings)


def _lens(bm, x, z, r, bulge, facing):
    y, zz = at(x, z)
    dome = [(0, mm(r)), (mm(bulge * 0.6), mm(r * 0.62)), (mm(bulge), 0)]
    mesh.lathe(bm, dome, (AXIS_X, y, zz), (0, facing, 0), 18)


def build():
    black = shading.BLACK
    lathe_part(optic, "PGO7_Bracket", _bracket, black)
    lathe_part(optic, "PGO7_Lever", _lever, black)
    lathe_part(optic, "PGO7_Body", _body, black)
    lathe_part(optic, "PGO7_Objective", _front, black)
    lathe_part(optic, "PGO7_Fittings", _knobs, black)
    lathe_part(optic, "PGO7_Eyecup", _cup, shading.RUBBER)
    lathe_part(optic, "PGO7_BrowArm", _rest, black)
    lathe_part(optic, "PGO7_BrowPad", _pad, shading.RUBBER)
    lathe_part(optic, "PGO7_Lenses", lambda bm: (_lens(bm, 1022, 125, 12.8, 1.6, -1),
                                                 _lens(bm, 1448, 266, 12.4, 1.4, 1)), shading.LENS)
