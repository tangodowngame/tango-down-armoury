"""The iron sights: the carry handle with its aperture on the receiver's rail, and the tall front
sight on the gas block."""
from weapon_kit import mesh
from weapon_kit.shapes import across, side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, section

LINE_Z = Z(frame.SIGHT_ROW)
DRUM = (592, 42)
HANDLE = pts((551, 173), (551.5, 42, 0), (555, 25, 0), (564, 12, 0), (577, 4, 0), (592, 1.5, 0), (606, 4, 0), (618, 10.5, 0),
             (627, 18, 5), (636, 22.5, 6), (872, 43, 14), (908, 60, 14), (906.5, 88, 20), (892, 168, 0), (891.5, 173))
WINDOW = pts((586, 82, 9), (712, 52, 4), (889, 66, 9), (893, 96, 20), (880, 154, 9), (802, 154, 3), (794, 142, 4), (768, 142, 4),
             (760, 154, 3), (600, 154, 9), (588, 108, 20))
BASE = pts((546.5, 161, 0.8), (898, 161, 0.8), (897, 178.4, 0.4), (546.5, 178.4, 0.4))
RAIL = section((8.3, 190), (8.3, 175), (10.8, 171), (10.8, 165))
BOLTS = ((574, 155), (780, 156))
REAR_Y = Y(592)


def _handle(bm):
    mesh.slab(bm, HANDLE, -mm(9.6), mm(9.6), mm(2.5), steps=2, segs=3)
    mesh.slab(bm, BASE, -mm(13.4), mm(13.4), mm(1.2), steps=1)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1), mm(13.6)), (mm(0.6), mm(13.6)), (mm(1.8), mm(12.2))], (side * mm(9.6), *P(*DRUM)),
                   (side, 0, 0), 20)
    mesh.slab(bm, pts((665, 147.5, 1), (694, 147.5, 1), (694, 162), (665, 162)), -mm(5.5), mm(5.5), mm(0.8), steps=1)


def _window(bm):
    """The opening, its edge eased on both faces."""
    rings = []
    flat = [p[:2] for p in WINDOW]
    counts = mesh.fillet_steps(flat, 3)
    for x, out in ((-15.6, 2.3), (-9.6, 2.3), (-7.3, 0.0), (7.3, 0.0), (9.6, 2.3), (15.6, 2.3)):
        edge = mesh.offset(flat, -mm(out)) if out else flat
        line = mesh.fillet([(y, z, p[2] + mm(out)) for (y, z), p in zip(edge, WINDOW)], 0.0, 3, steps=counts)
        rings.append([(mm(x), y, z) for y, z in line])
    mesh.loft(bm, rings)


def _rail_slot(bm):
    mesh.extrude_y(bm, RAIL, Y(950), Y(500))


def _sight_channel(bm):
    mesh.box(bm, (-mm(4.4), Y(780), Z(35.5)), (mm(4.4), Y(622), Z(-20)))


def _sight_bore(bm):
    mesh.cylinder(bm, (0, Y(640), LINE_Z), (0, Y(530), LINE_Z), mm(3.4), 14)


def _bolt_holes(bm):
    for col, row in BOLTS:
        for side in (1, -1):
            across(bm, P(col, row), mm(2.7), side * mm(3.0), side * mm(20), 10)


def _leaf(bm):
    """The aperture, which turns with the drum."""
    mesh.lathe(bm, [(-mm(1.0), mm(1.1)), (-mm(1.0), mm(4.2)), (mm(1.0), mm(4.2)), (mm(1.0), mm(2.0))], (0, REAR_Y, LINE_Z), (0, 1, 0), 14, closed=True)


def _drum(bm):
    _leaf(bm)
    r = frame.px(20.5)
    mesh.lathe(bm, [(-mm(1), r), (mm(2.0), r), (mm(2.6), r - mm(0.6)), (mm(2.6), mm(2.4)), (mm(3.4), mm(2.0))],
               (-mm(11.4), *P(*DRUM)), (-1, 0, 0), 20)


def _drum_cuts(bm):
    y, z = P(*DRUM)
    r = frame.px(20.5)
    for k in range(8):
        with mesh.transformed(bm, mesh.about((0, y, z), (1, 0, 0), 45 * k + 22.5)):
            mesh.box(bm, (-mm(20), y - mm(0.8), z + r - mm(1.5)), (-mm(12.6), y + mm(0.8), z + r + mm(3)))


EAR = pts((1428, 124), (1428, 28, 2), (1436, 18, 2.4), (1463, 18, 2.4), (1469, 28, 3), (1475.5, 58, 3), (1475.5, 124))
BODY = pts((1428.5, 108), (1475, 108), (1476, 120, 1.5), (1481, 130, 1.5), (1480, 141, 3), (1476, 156, 1), (1476, 165.5), (1430, 165.5), (1430.5, 131, 1))
WINDOW_AT = (1452, 89)


def _front(bm):
    for side in (1, -1):
        side_slab(bm, side, EAR, mm(8.0), mm(11.6), mm(0.9), steps=1, segs=2)
    mesh.slab(bm, BODY, -mm(13.3), mm(13.3), mm(1.0), steps=1)
    mesh.slab(bm, pts((1436, 73, 1), (1468, 73, 1), (1468, 116), (1436, 116)), -mm(4.4), mm(4.4), mm(0.6), steps=1)
    y = Y(1452)
    rings = []
    for z, w, d in ((Z(76), mm(1.7), mm(3.6)), (Z(48), mm(1.15), mm(2.4)), (LINE_Z, mm(0.95), mm(1.4))):
        rings.append([(-w, y - d, z), (w, y - d, z), (w, y + d, z), (-w, y + d, z)])
    mesh.loft(bm, rings)
    mesh.lathe(bm, [(-mm(1), mm(3.9)), (mm(2.0), mm(3.9)), (mm(2.6), mm(3.3))], (-mm(13.3), *P(1458, 151)), (-1, 0, 0), 12)


def _front_cuts(bm):
    mesh.extrude_y(bm, section((12.4, 190), (12.4, 172), (9.9, 167), (7.3, 161), (10.3, 153), (10.3, 144.8)), Y(1500), Y(1400))
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1.4), 0), (-mm(1.4), mm(6.0)), (0, mm(6.6)), (mm(4), mm(6.6)), (mm(4), 0)], (side * mm(11.6), *P(*WINDOW_AT)), (side, 0, 0), 14)
        side_slab(bm, side, frame.capsule(1440, 1464, 83, 98), mm(6), mm(11), segs=2)
    y, z = P(1458, 151)
    mesh.prism(bm, [(y - mm(2.4), z - mm(1.6)), (y - mm(1.6), z - mm(2.4)), (y + mm(2.4), z + mm(1.6)), (y + mm(1.6), z + mm(2.4))], -mm(18), -mm(14.7))


def build():
    m = made.into(frame.IRONS)
    m("CarryHandle", _handle, shading.ALLOY, 0.35, (0.0, Y(720), Z(178.6)), segments=1,
      first=(_window, _rail_slot, _sight_channel, _sight_bore), cut=_bolt_holes)
    m("RearSightDrum", _drum, shading.PHOSPHATE, 0.2, (-mm(11.4), *P(*DRUM)), segments=1, angle=179, sharp=34, cut=_drum_cuts)
    m("FrontSight", _front, shading.PHOSPHATE, 0.3, (0.0, Y(1455), Z(165)), segments=1, cut=_front_cuts)
