"""The twenty-round polymer magazine: two staggered columns, and a floorplate with a lip at the front."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import fuse, plan, round57
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, P, Y, Z, mm

TOP_ROW, ROUND_ROW = 54.0, 62.8
HALF = 10.0
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((324, HALF, 0.0, 0.0, 3.4, 2.4), (92, HALF, 0.0, 0.0, 3.4, 2.4), (74, 9.3, 0.0, 0.0, 3.2, 2.2), (62, 8.4, 0.3, 0.2, 3.0, 2.0), (TOP_ROW, 7.0, 0.6, 0.4, 2.4, 1.6))
STAGGER, STEP = 2.35, 6.45
# the narrower front of the body, and the notch the catch holds it by: depth in mm, rows
STEP_BACK, STEP_HALF = 6.4, 7.6
NOTCH = (169.4, 182.8, 3.4)


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(17), mm(5.7), mm(1.6))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(5.6), mm(26))


def _front_step(bm):
    for s in (1, -1):
        for r0, r1, x, back in ((321, 40, STEP_HALF, STEP_BACK),):
            z0, z1 = Z(r0), Z(r1)
            mesh.prism(bm, [(COLUMN.front(z0) - mm(4), z0), (COLUMN.front(z0) + mm(back), z0), (COLUMN.front(z1) + mm(back), z1), (COLUMN.front(z1) - mm(4), z1)],
                       *sorted((s * mm(x), s * mm(20))))


def _notch(bm):
    r0, r1, deep = NOTCH
    z0, z1 = Z(r1), Z(r0)
    mesh.prism(bm, [(COLUMN.front(z0) - mm(4), z0), (COLUMN.front(z0) + mm(deep), z0), (COLUMN.front(z1) + mm(deep), z1), (COLUMN.front(z1) - mm(4), z1)], -mm(20), mm(20))


def _line(points):
    """Height by Y through (column, row) points."""
    pts = sorted((Y(c), Z(r)) for c, r in points)

    def z(y):
        if y <= pts[0][0]:
            return pts[0][1]
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if y <= b:
                return u + (v - u) * (y - a) / (b - a)
        return pts[-1][1]
    return z


FOOT_LINE = _line(((17, 337.6), (30, 338.2), (60, 336.4), (100, 333.6), (130, 331.4), (149, 329.8)))
SEAT_LINE = _line(((17, 333.15), (40, 332.35), (76, 330.4), (149, 326)))


def _sole(bm):
    """The thin plate under the whole grip."""
    def ring(front, back, half, z, rf=9.0, rb=6.5):
        return plan(Y(front), Y(back), mm(half), mm(rf), mm(rb), z, 4)
    mesh.loft(bm, [ring(147.4, 18.0, 15.0, SEAT_LINE), ring(148.2, 17.4, 15.3, lambda y: SEAT_LINE(y) * 0.45 + FOOT_LINE(y) * 0.55), ring(145.6, 19.6, 14.4, FOOT_LINE, 8.2, 5.7)])


def _riser(bm):
    """The front of the plate, which fills the step in the grip and sweeps out to the lip."""
    def ring(front, half, row, rf):
        return plan(Y(front), Y(82.2), mm(half), mm(rf), mm(1.8), row if callable(row) else Z(row), 4)
    mesh.loft(bm, [ring(139.9, 14.9, _line(((82, 317.75), (100, 317.45), (120, 317.1), (140, 316.8))), 8.6), ring(140.8, 15.0, 320.2, 8.6), ring(143.6, 15.1, 323.8, 8.6),
                  ring(146.4, 14.5, lambda y: SEAT_LINE(y) - mm(0.6), 8.8)])


def _plug(bm):
    """The plate's own block inside the body, which closes the view under the grip."""
    mesh.prism(bm, [P(*p) for p in ((24, 321), (124, 321), (124, 328.6), (24, 334.8))], -mm(8.7), mm(8.7))


def _rounds(bm):
    for i, side in enumerate((-1, 1)):
        z = Z(ROUND_ROW) - mm(STEP) * i
        round57.build(bm, (side * mm(STAGGER), COLUMN.back(z) - mm(2.6), z), 0.8, segs=12 if i == 0 else 8, headless=i > 0)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, angle=40, segments=1, first=(_throat, _front_step, _notch), cut=_mouth)
    frame.magazine("Floorplate", fuse(_sole, _riser, _plug), shading.FRAME, 0.25, frame.MAG_CATCH, angle=40, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
