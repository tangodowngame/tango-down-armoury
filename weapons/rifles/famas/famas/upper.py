"""The upper housing: the carry handle, hollow along its top for the sights, on a body whose
sides slope out below it."""
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.maker import TURNED

from . import cuts, frame, shading
from .frame import P, Y, Z, made, mm, pts

SEAM = [(714.5, 282.0), (884, 280.0), (1014, 279.6), (1174, 283.0), (1304, 290.1),
        (1504, 300.6), (1556, 303.0), (1606, 305.0)]
HANDLE = pts((697, 206, 1), (695.5, 186, 1), (709, 29.0, 16), (1607, 54.5, 19.5), (1607, 224, 2),
             (1602, 249, 2), (1557, 300, 1), (1504, 297), (1304, 286), (1174, 279),
             (1014, 276), (716, 278, 1), (716, 206, 1))
WINDOW = pts((806.5, 203.2, 3), (803, 107.6, 15), (1505, 103.2, 17), (1505, 202.5, 3))
# lap into the lower housing and the stock's collar, so no light shows through the joints
TONGUE = [(730, 270), (1545, 285), (1545, 312), (1304, 299), (1174, 292), (1014, 288), (730, 291)]
COLLAR_TONGUE = [(700, 212), (740, 212), (740, 274), (700, 274)]
WEDGE = [(1602.5, 249), (1555, 304.5), (1555, 330), (1660, 330), (1660, 249)]
TROUGH_HALF = mm(7.0)
TROUGH_FLOOR = Z(84)
LEVER_SLOT = (872, 1257)
CREASE = [(714.5, 250), (884, 250), (1014, 265), (1606, 265)]


def _row(line, col):
    for (c0, r0), (c1, r1) in zip(line, line[1:]):
        if c0 <= col <= c1:
            return r0 + (r1 - r0) * (col - c0) / (c1 - c0)
    return line[-1][1]


def _body(bm):
    mesh.slab(bm, HANDLE, -frame.HANDLE_HALF, frame.HANDLE_HALF, mm(2.4), steps=2, segs=6)
    mesh.prism(bm, [P(*p) for p in TONGUE], -mm(12), mm(12))
    mesh.prism(bm, [P(*p) for p in COLLAR_TONGUE], -mm(10), mm(10))
    rings = []
    w, t = frame.BODY_HALF, frame.HANDLE_HALF - mm(2.6)
    for col, low in SEAM:
        c = _row(CREASE, col)
        slope = (w - frame.HANDLE_HALF) / (c - 204)
        top = 204 - (frame.HANDLE_HALF - t) / slope
        ring = [(-w, low), (-w, c), (-t, top), (t, top), (w, c), (w, low)]
        rings.append([(x, Y(col), Z(r)) for x, r in ring])
    mesh.loft(bm, rings)


def _cuts(bm):
    h = frame.HANDLE_HALF
    for side in (1, -1):
        mesh.flared_cut(bm, WINDOW, -side * mm(2.0), side * (h + mm(0.3)), mm(4.2), past=mm(9), segs=5)
        cuts.dish(bm, side, h, frame.HANDLE_PIN, mm(8.6), mm(1.7), past=mm(6))
    mesh.box(bm, (-TROUGH_HALF, Y(1640), TROUGH_FLOOR), (TROUGH_HALF, Y(660), Z(0)))
    mesh.prism(bm, [P(*p) for p in WEDGE], -mm(30), mm(30))
    mesh.box(bm, (-mm(3.4), Y(LEVER_SLOT[1]), Z(216)), (mm(3.4), Y(LEVER_SLOT[0]), Z(198)))
    mesh.cylinder(bm, (0, Y(1640), frame.BORE_Z), (0, Y(1530), frame.BORE_Z), mm(10.3), 24)


def _side_x(row, col):
    """The half width of the sloping side at a point below the handle."""
    slope = (frame.BODY_HALF - frame.HANDLE_HALF) / (_row(CREASE, col) - 204)
    return frame.HANDLE_HALF + slope * (row - 204)


def _screws(bm):
    """A low screw head on either side, square to the slope it sits in."""
    col, row = frame.SIDE_SCREW
    y, z = P(col, row)
    x, rise = _side_x(row, col), (_side_x(row + 10, col) - _side_x(row, col)) / frame.px(10)
    r = mm(3.8)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1.5), 0), (-mm(1.5), r), (mm(1.0), r), (mm(1.5), r - mm(0.5)),
                        (mm(1.5), mm(1.7)), (mm(1.15), mm(1.4)), (mm(1.15), 0)],
                   (side * x, y, z), Vector((side, 0, rise)).normalized(), 16)


def build():
    made("SideScrews", _screws, shading.STEEL, 0.2, segments=1, angle=TURNED)
    made("Upper", _body, shading.UPPER, 0.5, segments=1, merge=mm(0.15), cut=_cuts)
