"""The rear sight standing on the back of the cover: two ears round an aperture that flips between
two ranges, and a night sight folded flat in front of it."""
from weapon_kit import mesh
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

EAR = [(341.4, 40.6, 0.8), (341.4, 18.2, 3), (348, 6.6, 5), (353.6, 3.2, 4), (360, 5.6, 3.4), (363.4, 15.0, 5), (364.6, 22.6, 1.6), (366.8, 24.0, 0.6),
       (366.8, 40.6, 0.8)]
EARS = (mm(7.8), mm(10.6))
FLOOR = [(343, 40.6, 0), (343, 32.6, 0.6), (366, 32.6, 0), (366, 40.6, 0)]
BLOCK = [(364, 40.4, 0), (364, 23.8, 0), (380.6, 23.8, 0), (381.0, 16.4, 1.6), (388.4, 16.4, 1.6), (390.4, 26.0, 1), (394.8, 28.4, 1), (394.8, 40.4, 0)]
TROUGH = [(362, 24.8, 0), (384, 24.8, 0), (384, 10, 0), (362, 10, 0)]
AXIS_ROW = 14.0


def _base(bm):
    for s in (1, -1):
        side_slab(bm, s, pts(EAR), *EARS, mm(0.6), steps=1, segs=4)
    mesh.slab(bm, pts(FLOOR), -mm(8.4), mm(8.4), mm(0.4), steps=1)
    mesh.slab(bm, pts(BLOCK), -mm(8.6), mm(8.6), mm(0.7), steps=1)
    for s in (1, -1):
        across(bm, P(353.4, 17.2), mm(1.5), s * mm(9), s * mm(11.3), 12, mm(0.4))


def _base_cuts(bm):
    # the fork the night sight turns in
    mesh.box(bm, (-mm(5.6), Y(400), Z(25.4)), (mm(5.6), Y(379.8), Z(8)))
    mesh.prism(bm, [p[:2] for p in pts(TROUGH)], -mm(5.6), mm(5.6))


def _aperture(bm):
    """An L turning about its corner: the leg in use stands up, the other points forward."""
    c, r = 353.5, 28
    for y0, y1, z0, z1 in ((Y(c + 1.5), Y(c - 1.5), Z(r), Z(8.6)),):
        ring = mesh.fillet([(-mm(6.6), z0, 0), (mm(6.6), z0, 0), (mm(6.6), z1 - mm(4), 0), (mm(4), z1, mm(3)), (-mm(4), z1, mm(3)),
                            (-mm(6.6), z1 - mm(4), 0)], 0.0, 3)
        mesh.extrude_y(bm, ring, min(y0, y1), max(y0, y1))
    mesh.box(bm, (-mm(6.6), Y(362.6), Z(r)), (mm(6.6), Y(c - 1.5), Z(r - 3)))
    across(bm, P(c, r), mm(2.0), -mm(8.2), mm(8.2), 12)


def _aperture_cuts(bm):
    z = Z(AXIS_ROW)
    mesh.lathe(bm, [(-mm(6), mm(3.4)), (-mm(0.5), mm(1.2)), (mm(0.5), mm(1.2)), (mm(6), mm(3.4))], (0, Y(353.5), z), (0, 1, 0), 16)
    mesh.cylinder(bm, (0, Y(359.2), Z(33)), (0, Y(359.2), Z(20)), mm(1.2), 12)


def _night(bm):
    """The night sight's leaf, folded down behind its pivot."""
    mesh.slab(bm, pts([(366.4, 17.2, 0.6), (383, 17.2, 0), (385.2, 19.2, 1), (383, 22.0, 0.6), (366.4, 22.0, 0.6)]), -mm(5.0), mm(5.0), mm(0.6), steps=1)
    across(bm, frame.NIGHT, mm(1.1), -mm(6.4), mm(6.4), 12)


def _pin(bm):
    for s in (1, -1):
        mesh.lathe(bm, [(-mm(0.15), mm(1.7)), (mm(1.4), mm(1.7)), (mm(1.8), mm(1.3)), (mm(1.8), mm(0.8)), (mm(1.2), mm(0.7)), (mm(1.2), 0)],
                   (s * mm(8.6), *frame.NIGHT), (s, 0, 0), 14)


def build():
    steel = shading.STEEL
    made("RearSight", _base, steel, 0.2, angle=50, segments=1, cut=_base_cuts)
    made("RearSightAperture", _aperture, steel, 0.12, (0.0, *frame.APERTURE), 50, segments=1, cut=_aperture_cuts)
    made("RearSightNight", _night, shading.CARRIER, 0.15, (0.0, *frame.NIGHT), segments=1)
    crease(made("RearSightPin", _pin, shading.CARRIER, 0.1, angle=179, segments=1), 35)
