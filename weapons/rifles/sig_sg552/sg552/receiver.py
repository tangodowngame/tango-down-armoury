"""The stamped upper receiver, and the bolt carrier with its round charging handle."""
from magazines import sg550_30
from weapon_kit import mesh
from weapon_kit.shapes import side_slab, stud, turned

from . import frame, shading
from .frame import BORE_Z, K, UPPER, Y, Z, made, mm, pts

REAR, FRONT, STEP = 460.0, 806.0, 636.6
# half the section, (half width in mm, row): a crowned top, a leaning side and a wide foot
TOP = [(0, 67), (10.6, 67), (12.3, 68), (13.0, 70), (13.9, 76.6), (13.9, 77.8), (13.0, 79.6), (14.9, 102.6),
       (17.2, 107.6)]
FOOT = [(17.2, 127.9), (15.4, 127.9), (15.4, 133)]
PORT = [(690, 77.4, 1), (781, 77.4, 1), (781, 105.6, 5), (697, 105.6, 3), (690, 97, 3)]
SLOT = [(565.5, 77.4, 1.2), (700, 77.4, 0), (700, 88.6, 0), (565.5, 88.6, 1.2)]
RIVETS = [(c, r) for c in (583, 615.5, 648) for r in (73, 94)]
CAVITY = mm(12.1)


def _section(half):
    pts_ = [(mm(x), Z(r)) for x, r in half]
    return pts_ + [(-x, z) for x, z in reversed(pts_) if x]


def side_at(row):
    """How far the leaning side stands from the middle."""
    return mm(13.0 + (14.9 - 13.0) * (row - 79.6) / 23.0)


def _plate(bm):
    """The stamping riveted over the handle's slot on the right, following the leaning side."""
    line = mesh.fillet(pts([(563.5, 69.6, 2), (668, 69.6, 2), (673, 76, 2), (673, 101.6, 2), (563.5, 101.6, 2)]), 0.0, 2)
    rings = []
    for lift, inset in ((-mm(2.5), 0.0), (mm(0.9), 0.0), (mm(1.4), mm(0.5))):
        rings.append([(-(side_at(K.grip_row - z / K.px(1)) + lift), y, z) for y, z in mesh.offset(line, inset)])
    mesh.loft(bm, rings)


def _receiver(bm):
    mesh.extrude_y(bm, _section(TOP + FOOT), Y(STEP + 2), Y(REAR))
    mesh.extrude_y(bm, _section(TOP + [(17.2, 141.0)]), Y(FRONT), Y(STEP))
    mesh.slab(bm, pts([(774, 130, 0), (812, 130, 0), (812, 171, 2), (790, 171, 2), (774, 160, 2)]), -mm(12.6), mm(12.6),
              mm(0.6), steps=1)
    mesh.slab(bm, pts([(792, 64.4, 0.6), (818, 64.4, 0.6), (818, 74, 0), (792, 74, 0)]), -mm(8.5), mm(8.5), mm(0.8), steps=1)
    _plate(bm)


def _receiver_cuts(bm):
    mesh.box(bm, (-CAVITY, Y(781), Z(126.4)), (CAVITY, Y(466), Z(73.5)))
    side_slab(bm, -1, pts(PORT), mm(9), mm(30))
    side_slab(bm, -1, pts(SLOT), mm(9), mm(30))
    turned(bm, [(Y(812), mm(5.0)), (Y(780), mm(5.0))], BORE_Z, 16)
    sg550_30.pocket(bm, frame.MAG_CATCH, mm(47), mm(6))


def _rivets(bm):
    """With the flap that keeps dirt out of the handle's slot."""
    with mesh.material(1):
        side_slab(bm, -1, pts([(565.8, 77.6, 1), (689, 77.6, 0), (689, 88.4, 0), (565.8, 88.4, 1)]), mm(12.2), mm(12.7))
    for c, r in RIVETS:
        stud(bm, -1, side_at(r) + mm(1.3), K.P(c, r), mm(1.7), mm(0.8), 10)


def _carrier(bm):
    half = mm(9.6)
    mesh.slab(bm, pts([(640, 82, 1), (768, 82, 1), (768, 112, 1), (640, 112, 1)]), -half, half, mm(0.8), steps=1)
    turned(bm, [(Y(779), mm(2.6)), (Y(778), mm(3.2)), (Y(764), mm(3.2))], BORE_Z, 16)
    mesh.box(bm, (-mm(5), Y(765.5), Z(116)), (mm(5), Y(690), Z(108)))
    side_slab(bm, -1, pts([(694, 82.6, 1), (762, 82.6, 1), (762, 90.6, 1), (724, 90.6, 0), (724, 99, 2), (696, 99, 2)]),
              half - mm(1), half + mm(1.15), mm(0.4))
    side_slab(bm, -1, pts([(727, 92.6, 1), (764, 92.6, 1), (764, 104, 1), (727, 104, 1)]), half - mm(1), half + mm(1.15), mm(0.3))
    for k in range(4):
        r = 85.4 + 3.6 * k
        side_slab(bm, -1, pts([(698, r, 0), (719, r, 0), (719, r + 1.9, 0), (698, r + 1.9, 0)]), half + mm(0.6), half + mm(2.25))
    stud(bm, -1, half + mm(1.15), K.P(740, 86.4), mm(1.6), mm(1.1), 10)


HANDLE = ((-mm(8.0), 23.1), (-mm(17.0), 23.8), (-mm(24.0), 27.0), (-mm(40.0), 33.6))  # x, mm above the bore
HANDLE_COL = 772.0


def _handle(bm):
    """A plain steel rod, bent outwards and up, ending in a round hollow-faced knob."""
    y = Y(HANDLE_COL)
    path = [(x, y, BORE_Z + mm(h)) for x, h in HANDLE]
    mesh.sweep(bm, path[:3] + [tuple(a + (b - a) * 0.5 for a, b in zip(path[2], path[3]))], mm(3.1), 14)
    a, b = path[2], path[3]
    n = (sum((q - p) ** 2 for p, q in zip(a, b))) ** 0.5
    mesh.lathe(bm, [(mm(2.0), 0), (mm(2.0), mm(3.2)), (mm(5.0), mm(5.0)), (n - mm(1.2), mm(5.2)), (n, mm(4.2)),
                    (n, mm(2.4)), (n - mm(4.0), mm(2.2)), (n - mm(4.0), 0)], a, [q - p for p, q in zip(a, b)], 18)


def build():
    made("Receiver", _receiver, shading.RECEIVER, 0.35, segments=1, cut=_receiver_cuts)
    made("CoverRivets", _rivets, [shading.STEEL, shading.RUBBER], 0.1, angle=179, segments=1)
    origin = (0.0, Y(HANDLE_COL), BORE_Z)
    carrier = made("BoltCarrier", _carrier, shading.PHOSPHATE, 0.25, origin, segments=1)
    made("ChargingHandle", _handle, shading.PHOSPHATE, 0.2, origin, angle=60, segments=1, parent=carrier)
