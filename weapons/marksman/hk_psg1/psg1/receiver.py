from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import P, Y, Z, mm

REAR, FRONT = frame.RECEIVER_REAR_COL, frame.RECEIVER_FRONT_COL
WELL_HALF = frame.RECEIVER_LOWER_HALF
WELL = [(466, 106), (FRONT + 1.5, 106), (FRONT + 1.5, 134), (542, 137), (466, 161)]
POCKET_HALF = mm(12.9)
PORT = (460, 531, 77, 97)
CARRIER_HALF = mm(6.0)
CARRIER_LENGTH = mm(120.0)


def _r(points, r):
    return [(p[0], p[1], r) for p in points]


def _section(col):
    y = Y(col)
    right = [(mm(x), y, frame.BORE_Z + mm(z)) for x, z in reversed(frame.RECEIVER_SECTION)]
    left = [(-x, y, z) for x, y, z in reversed(right[:-1])]
    return right + left


def _receiver(bm):
    mesh.loft(bm, [_section(c) for c in (REAR, FRONT)])
    well = _r([P(c, r) for c, r in WELL], mm(2.0))
    mesh.slab(bm, well, -WELL_HALF, WELL_HALF, mm(1.5), steps=1)


def _cuts(bm):
    c0, c1 = 468.5, 547.5
    pocket = _r([P(c0, 170), P(c1, 170), P(c1, 104), P(c0, 104)], mm(3.0))
    mesh.slab(bm, pocket, -POCKET_HALF, POCKET_HALF, mm(2.0), steps=2)
    c0, c1, r0, r1 = PORT
    mesh.box(bm, (-frame.RECEIVER_HALF - mm(3), Y(c1), Z(r1)), (-mm(2), Y(c0), Z(r0)))


def _bolt(bm):
    y0 = frame.BOLT_FACE_Y
    z0, z1 = frame.BORE_Z - mm(6), Z(PORT[2]) - mm(2)
    mesh.loft(bm, [mesh.rounded_rect(y, CARRIER_HALF, z0, z1, mm(2), mm(4))
                   for y in (y0, y0 + CARRIER_LENGTH)])


def _cocking_handle(bm):
    y = Y(HANDLE_PIVOT_COL)
    z = Z(66)
    mesh.box(bm, (mm(16), y - mm(4), z - mm(6)), (mm(22), y + mm(4), z + mm(1)))
    paddle = _r([(Y(781), z - mm(1)), (y, z - mm(1)), (y, z + mm(4)),
                          (Y(781), z + mm(3))], mm(2.0))
    mesh.slab(bm, paddle, mm(18), mm(30), mm(1.5), steps=1)


HANDLE_PIVOT_COL = 754.0


def build():
    ob = part("PSG1_Receiver", "Base", _receiver, shading.STEEL)
    finish(ob, mm(0.8), angle=frame.BEVEL_ANGLE, cut=_cuts)
    bolt = part("PSG1_BoltCarrier", "Base", _bolt, shading.BLUED,
                origin=(0.0, frame.BOLT_FACE_Y, frame.BORE_Z))
    finish(bolt, mm(0.6), angle=frame.BEVEL_ANGLE)
    handle = part("PSG1_CockingHandle", "Base", _cocking_handle, shading.STEEL,
                  origin=(mm(19), Y(HANDLE_PIVOT_COL), Z(66)))
    finish(handle, mm(0.5), angle=frame.BEVEL_ANGLE)
