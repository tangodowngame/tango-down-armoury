import math

from weapon_kit import mesh

from . import ak, round_ak

mm = mesh.mm_

COLLECTION = "Mag_AK545"

CALIBRE = ak.Calibre(round_ak.R545, mm(4.2), radius=mm(439.4), depth=mm(64.1),
                     lean=math.radians(9.34), top=mm(20.5), length=mm(184.8), half=mm(13.0),
                     lips_length=mm(46.0))

PROUD = mm(1.1)
FRONT_RIBS = [ak.Bar(mm(22.0 + 14.2 * k), mm(48.0), mm(56.0), mm(1.8), PROUD)
              for k in range(10)]
LUG_RIB = ak.Bar(mm(-7.0), mm(3.5), mm(15.0), mm(2.4), mm(1.2))
STEEL = 1
PLUM = ak.Variant(
    "plum",
    bars=FRONT_RIBS + [LUG_RIB],
    spine=(mm(1.6), mm(1.1)), seam=(mm(1.0), mm(1.1)), corners=(mm(3.5), mm(4.5)),
    slots=dict(lips=STEEL, rear_lug=STEEL, floor=STEEL),
    witness=mm(161.0))

MAGAZINE = ak.Magazine(CALIBRE, PLUM)


def place(matrix, body_mat, steel_mat, case_mat, bullet_mat, collection=COLLECTION,
          prefix="AK545"):
    return MAGAZINE.place(matrix, [body_mat, steel_mat], case_mat, bullet_mat, collection,
                          prefix)


BLACK = ak.Variant(
    "black",
    bars=FRONT_RIBS + [LUG_RIB],
    spine=PLUM.spine, seam=PLUM.seam, corners=PLUM.corners, slots=dict(PLUM.slots),
    witness=PLUM.witness)
BLACK_MAGAZINE = ak.Magazine(CALIBRE, BLACK)

GEN1 = ak.Variant(
    "gen1",
    bars=[LUG_RIB],
    spine=PLUM.spine, seam=PLUM.seam, corners=PLUM.corners, slots=dict(PLUM.slots))
GEN1_MAGAZINE = ak.Magazine(CALIBRE, GEN1)
