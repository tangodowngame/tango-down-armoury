from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

REAR, FRONT = 1042, 1452
SECTIONS = [(1042, 88, 186), (1060, 88, 186), (1250, 88, 183), (1430, 88, 179), (1452, 90, 177)]
HALF_REAR, HALF_FRONT = mm(25.0), mm(23.0)
VENTS = [(1252, 1297, 105, 116), (1318, 1362, 105, 116), (1384, 1429, 105, 116)]
VENT_DEPTH = mm(5.0)
GROOVE = (1062, 1432, 145, 151)
GROOVE_DEPTH = mm(1.2)
HOLES = (1105, 1295, 1361, 1425)
HOLE_ROW, HOLE_R = 180, mm(2.2)


def _forend(bm):
    rings = []
    for c, top, bottom in SECTIONS:
        t = (c - REAR) / (FRONT - REAR)
        half = HALF_REAR + (HALF_FRONT - HALF_REAR) * t
        rings.append(mesh.rounded_rect(Y(c), half, Z(bottom), Z(top), mm(16.0), mm(8.0), 4))
    mesh.loft(bm, rings)


def _half_at(c):
    return HALF_REAR + (HALF_FRONT - HALF_REAR) * (c - REAR) / (FRONT - REAR)


def _col(y):
    return frame.GRIP_COL - y / frame.px(1.0)


def _slot(c0, c1, r0, r1):
    rad = frame.px(r1 - r0) * 0.4
    return mesh.fillet([P(c0, r0) + (rad,), P(c1, r0) + (rad,), P(c1, r1) + (rad,),
                        P(c0, r1) + (rad,)], 0.0, 3)


def _cuts(bm):
    for side in (-1, 1):
        for c0, c1, r0, r1 in VENTS:
            outer = _half_at((c0 + c1) / 2) + mm(3.0)
            x0, x1 = sorted((side * outer, side * (outer - mm(3.0) - VENT_DEPTH)))
            mesh.prism(bm, _slot(c0, c1, r0, r1), x0, x1)
        c0, c1, r0, r1 = GROOVE
        outer = side * (HALF_REAR + mm(3.0))
        verts = mesh.prism(bm, _slot(c0, c1, r0, r1), outer, 0.0)
        for v in verts[len(verts) // 2:]:
            v.co.x = side * (_half_at(_col(v.co.y)) - GROOVE_DEPTH)
        for c in HOLES:
            y, z = P(c, HOLE_ROW)
            half = _half_at(c)
            mesh.cylinder(bm, (side * (half + mm(3.0)), y, z), (side * (half - mm(3.0)), y, z),
                          HOLE_R, 10)


def build():
    return finish(part("FAL_Forend", "Base", _forend, "FAL_Furniture"), mm(0.8), angle=40,
                  cut=_cuts)
