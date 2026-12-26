"""The moving parts, each with its origin on its pivot or where it slides from."""
import math

import bpy
from weapon_kit import mesh
from weapon_kit.shapes import side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

TRIGGER = pts((1027, 346), (1046, 346), (1045.5, 360, 2), (1043.5, 378, 8), (1046.5, 395, 8), (1056, 408, 8), (1073, 416.5, 1.5),
              (1074, 422, 1.2), (1070, 426.5, 1.2), (1034, 428.5, 3), (1026, 420, 4), (1019, 398, 8), (1014.5, 377, 2), (1027, 367, 0.8))
PIVOT = (1036, 349)
LEVER_AT = (246, 290)
CARRIER = pts((352, 210, 1), (637, 210, 4), (637, 246, 4), (352, 246, 1))
HANDLE = (610, 237)
COVER = pts((276, 236, 5.5), (281, 219, 5), (342, 218.5, 1), (346, 207, 1.5), (365, 206, 1.5), (377, 218.5, 1.5), (399, 218.5, 1),
            (401, 196, 1.5), (437, 196, 1.5), (438, 206.5, 0.6), (455, 207.5, 1), (455, 247, 1), (287, 247.5, 3))
FOLD = pts((314, 223, 0.6), (449, 223, 0.6), (449, 242, 0.6), (314, 242, 0.6))
KNUCKLES = ((301, 319), (403, 419))


def _trigger(bm):
    mesh.slab(bm, TRIGGER, -mm(3.7), mm(3.7), mm(1.5), steps=2, segs=3)


def _safety(bm):
    """The push-through button over the trigger."""
    r = mm(2.6)
    mesh.lathe(bm, [(0, 0), (0, r - mm(0.6)), (mm(0.6), r), (mm(22.6), r), (mm(23.2), r - mm(0.6)), (mm(23.2), 0)],
               (-mm(10.6), *P(1054, 349)), (1, 0, 0), 16)


def _lever(bm):
    cy, cz = P(*LEVER_AT)
    r = mm(6.7)
    arc = [(cy + r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a)), 0.0) for a in range(62, 300, 20)]
    arm = pts((237, 305.5, 1), (197, 306.5, 1.6), (193, 300, 1.6), (198, 294.5, 1.2), (212, 295, 4), (226, 291, 6))
    mesh.slab(bm, arc + arm, -mm(20.6), -mm(17.2), mm(0.7), steps=1)
    mesh.cylinder(bm, (-mm(14), cy, cz), (-mm(18), cy, cz), mm(4.4), 12)
    mesh.lathe(bm, [(0, 0), (0, mm(2.5)), (mm(1.6), mm(2.5)), (mm(2.1), mm(2.0)), (mm(2.1), 0)], (-mm(20), cy, cz), (-1, 0, 0), 14)


def _carrier(bm):
    mesh.slab(bm, CARRIER, -mm(12.4), mm(12.4), mm(2.0), steps=1)


def _carrier_cuts(bm):
    for col, row, r in ((502, 234, 1.8), (501, 242.5, 0.9)):
        mesh.cylinder(bm, (-mm(16), *P(col, row)), (-mm(8), *P(col, row)), mm(r), 12)
    mesh.cylinder(bm, (0, Y(645), frame.BORE_Z), (0, Y(625), frame.BORE_Z), mm(5.4), 16)


def _handle(bm):
    # thin where it rides in the slot and over the dust cover's hinge
    line = [(0, 0), (0, mm(3.5)), (mm(11.2), mm(3.5)), (mm(11.8), mm(6.4)), (mm(13.5), mm(6.4)), (mm(16.5), mm(7.8)), (mm(17.6), mm(8.3)),
            (mm(25.4), mm(8.3)), (mm(26.4), mm(7.7)), (mm(26.4), mm(6.6)), (mm(24.8), mm(4.5)), (mm(13.5), mm(4.2)), (mm(13.5), 0)]
    mesh.lathe(bm, line, (-mm(11.4), *P(*HANDLE)), (-1, 0, 0), 26)


def _dust_cover(bm):
    mesh.slab(bm, COVER, -mm(19.8), -mm(17.6), mm(0.5), steps=1, segs=2)
    mesh.slab(bm, FOLD, -mm(21.2), -mm(18.6), mm(0.6), steps=1)
    x, z = frame.COVER_HINGE
    for a, b in KNUCKLES:
        mesh.cylinder(bm, (x, Y(b), z), (x, Y(a), z), mm(1.9), 10)


def _spring(bm):
    x, z = frame.COVER_HINGE
    y0, turns, pitch = Y(402), 11, frame.px(61) / 11
    line = [(0, mm(1.3))]
    for k in range(turns):
        line += [(pitch * (k + 0.1), mm(1.45)), (pitch * (k + 0.5), mm(1.9))]
    line += [(pitch * turns, mm(1.3))]
    mesh.lathe(bm, line, (x, y0, z), (0, 1, 0), 8, closed=True)


def _catch(bm):
    side_slab(bm, -1, pts((357, 200, 1), (366, 200, 3), (376, 209, 3), (377, 216, 1), (368, 214, 3), (358, 206, 1)), mm(16.4), mm(21.0), mm(0.5))


def _release(bm):
    side_slab(bm, 1, pts((546, 331, 4.6), (597, 331, 4.6), (597, 355, 4.6), (546, 355, 4.6)), mm(18.2), mm(23.0), mm(0.9), steps=1, segs=4)
    side_slab(bm, 1, pts((483, 336, 1), (560, 333, 1), (560, 353, 1), (483, 350, 1)), mm(19.4), mm(21.4), mm(0.5))


def build():
    bare, green = shading.BARE, shading.PAINT
    made("Trigger", _trigger, bare, 0.2, (0.0, *P(*PIVOT)), segments=1)
    made("Safety", _safety, bare, 0.2, (0.0, *P(1054, 349)), segments=1, angle=179)
    made("ChangeLever", _lever, green, 0.2, (-mm(17), *P(*LEVER_AT)), segments=1)
    made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, Y(637), frame.BORE_Z), segments=1, cut=_carrier_cuts)
    made("CockingHandle", _handle, bare, 0.2, (-mm(11.4), *P(*HANDLE)), segments=1, angle=179, sharp=34, cut=_none,
         parent=bpy.data.objects[frame.PREFIX + "_BoltCarrier"])
    x, z = frame.COVER_HINGE
    made("DustCover", _dust_cover, green, 0.2, (x, Y(365), z), segments=1)
    made("DustCoverSpring", _spring, bare, 0.1, segments=1, angle=179)
    made("DustCoverCatch", _catch, bare, 0.2, segments=1)
    made("MagRelease", _release, bare, 0.3, (mm(20.2), *P(529, 343)), segments=1)


def _none(bm):
    mesh.box(bm, (1, 1, 1), (1.01, 1.01, 1.01))
