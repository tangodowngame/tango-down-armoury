"""The seven-round magazine: one column of .50 rounds over a flat steel floorplate."""
from weapon_kit import mesh
from weapon_kit.pistol import fuse, plan, round50ae
from weapon_kit.pistol import magazine as box

from . import frame, shading
from .frame import COLUMN, P, Y, Z, mm

TOP_ROW, ROUND_ROW = 99.0, 113.2
HALF = 7.95
# (row, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((424.0, HALF, 0.0, 0.0, 4.2, 1.8), (124, HALF, 0.0, 0.0, 4.2, 1.8), (110, 7.6, 0.2, 0.1, 4.0, 1.7), (103, 6.6, 0.5, 0.2, 3.4, 1.5), (TOP_ROW, 5.3, 0.9, 0.3, 2.6, 1.3))


def _body(bm):
    box.body(bm, COLUMN, [(Z(r), *(mm(v) for v in rest)) for r, *rest in BODY])


def _mouth(bm):
    box.mouth(bm, COLUMN, Z(TOP_ROW), mm(19), mm(4.4), mm(1.1))


def _throat(bm):
    box.throat(bm, COLUMN, Z(TOP_ROW), mm(6.5), mm(23))


def _plate(bm):
    def ring(front, back, half, row, rf=8.0):
        return plan(Y(front), Y(back), mm(half), mm(rf), mm(1.2), row if callable(row) else Z(row), 3)

    def tilt(rear, rise):
        """The plate turns up a little towards its front edge."""
        return lambda y: Z(rear) + max(0.0, Y(532) - y) * rise
    mesh.loft(bm, [ring(499.4, 645.4, 10.6, tilt(427.6, 0.15)), ring(498.6, 646, 10.9, tilt(429.2, 0.16)), ring(499.4, 645.6, 10.5, tilt(433.4, 0.17))])


def _riser(bm):
    """The plate's front, which comes up to the foot of the handle."""
    mesh.loft(bm, [plan(Y(c0), Y(c1), mm(h), mm(rf), mm(1.0), Z(r), 3) for r, c0, c1, h, rf in ((419.6, 503.4, 527, 7.9, 6.0), (421.2, 501.6, 527, 8.6, 6.6), (428.4, 503, 527, 8.6, 6.6))])


def _rounds(bm):
    box.rounds(bm, COLUMN, Z(ROUND_ROW), rise=2.0, offset=0.0, drop=mm(13.9), back=mm(1.9), segs=12, cartridge=round50ae.build)


def build():
    mag = frame.magazine("Magazine", _body, shading.MAGAZINE, 0.3, frame.MAG_CATCH, angle=40, segments=1, first=(_throat,), cut=_mouth)
    frame.magazine("Floorplate", fuse(_plate, _riser), shading.MAGAZINE, 0.25, frame.MAG_CATCH, angle=40, segments=1, parent=mag)
    frame.magazine("Rounds", _rounds, [shading.BRASS, shading.COPPER], 0.05, frame.MAG_CATCH, 179.0, segments=1, parent=mag)
