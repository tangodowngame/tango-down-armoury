import math

from weapon_kit import mesh

from . import ak, round_ak

mm = mesh.mm_

COLLECTION = "Mag_AK762"

CALIBRE = ak.Calibre(round_ak.R762, mm(4.7), radius=mm(234.5), depth=mm(58.1),
                     lean=math.radians(9.17), top=mm(27.0), length=mm(201.5), half=mm(11.4),
                     lips_length=mm(44.0), wall=mm(0.9), lip_over=mm(1.0))

PROUD = mm(1.1)
GROOVE_D = mm(9.5)
TURN_L = mm(19.0)
RIB_W = mm(5.0)
GROOVE_W = mm(4.6)
BAR_W = mm(3.2)
RIBBED = ak.Variant(
    "ribbed",
    ribs=[ak.Rib(GROOVE_D, TURN_L - GROOVE_W / 2, mm(160.0), GROOVE_W, -mm(1.4)),
          ak.Rib(mm(19.5), mm(15.0), mm(160.0), RIB_W, PROUD),
          ak.Rib(mm(29.5), mm(15.0), mm(164.0), RIB_W, PROUD),
          ak.Rib(mm(39.5), mm(15.0), mm(168.0), RIB_W, PROUD)],
    turns=[ak.Turn(TURN_L, mm(3.5), GROOVE_D, GROOVE_W, -mm(1.4))],
    bars=[ak.Bar(mm(l), mm(5.0), mm(38.0), BAR_W, PROUD) for l in (174.0, 187.0)]
    + [ak.Bar(mm(l), mm(41.5), mm(53.0), BAR_W, PROUD) for l in (180.5, 187.0, 193.5)],
    plate=(mm(10.0), PROUD),
    spine=(mm(4.0), mm(1.2)),
    witness=mm(177.5), mark=mm(140.0))

MAGAZINE = ak.Magazine(CALIBRE, RIBBED)


def place(matrix, body_mat, case_mat, bullet_mat, collection=COLLECTION, prefix="AK762"):
    return MAGAZINE.place(matrix, body_mat, case_mat, bullet_mat, collection, prefix)


def _calibre(**changes):
    figures = dict(radius=CALIBRE.radius, depth=CALIBRE.depth, lean=CALIBRE.lean,
                   top=CALIBRE.top, length=CALIBRE.length, half=CALIBRE.half,
                   lips_length=CALIBRE.lips_length, wall=CALIBRE.wall,
                   lip_over=CALIBRE.lip_over, step=CALIBRE.step)
    figures.update(changes)
    return ak.Calibre(CALIBRE.cartridge, CALIBRE.column_x, **figures)


STEEL = 1
AG4 = ak.Variant(
    "ag4",
    spine=(mm(2.0), mm(1.2)), seam=(mm(1.0), mm(1.1)), corners=(mm(3.5), mm(4.5)),
    slots=dict(lips=STEEL, rear_lug=STEEL, front_lug=STEEL, floor=STEEL))
AG4_MAGAZINE = ak.Magazine(_calibre(half=mm(12.4)), AG4)

SLAB = ak.Variant(
    "slab", plate=(mm(10.0), PROUD), spine=(mm(4.0), mm(1.2)),
    witness=mm(202.5), mark=mm(185.0))
SLAB_MAGAZINE = ak.Magazine(_calibre(length=CALIBRE.length + mm(25.0), wall=mm(1.0)), SLAB)

WAFFLE_ROWS = (mm(14.0), mm(23.0), mm(32.0), mm(41.0))
WAFFLE_RUNS = [(mm(20.0 + 36.0 * k), mm(20.0 + 36.0 * k + 30.0)) for k in range(4)]
WAFFLE = ak.Variant(
    "waffle",
    ribs=[ak.Rib(d, l0, l1, mm(5.6), -mm(1.6), coarse=True)
          for d in WAFFLE_ROWS for l0, l1 in WAFFLE_RUNS]
    + [ak.Rib(mm(6.0), mm(14.0), mm(178.0), mm(3.4), PROUD, coarse=True),
       ak.Rib(CALIBRE.depth - mm(6.0), mm(14.0), mm(170.0), mm(3.4), PROUD, coarse=True)],
    plate=(mm(10.0), PROUD), spine=(mm(4.0), mm(1.2)), witness=mm(177.5))
WAFFLE_MAGAZINE = ak.Magazine(CALIBRE, WAFFLE)
