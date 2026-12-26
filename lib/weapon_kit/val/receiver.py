"""The milled receiver with its raised magazine well, the pressed cover and the bolt carrier."""
import math

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import crease, lerp_line, side_slab, smooth, turned
from . import sizes
from .sizes import BORE_Z, P, Y, Z, pts

BODY = [(838, 384, 0), (838, 418, 1), (857, 446, 1), (1003, 446, 0.5), (1003, 441.5, 0), (1139, 441.5, 1),
        (1150, 455, 1), (1172.4, 456, 0), (1187, 541, 0.6), (1362.5, 487, 0.4), (1362.5, 384, 0)]
REAR_WALL = [(838, 416, 0), (838, 363, 2), (845, 353, 1), (854.6, 353, 0), (854.6, 416, 0)]
# the well's block stands out on the right, its corner cut away for the safety's tip
BLOCK = [(1138, 409, 0.4), (1165, 398, 0.4), (1362.5, 398, 0), (1362.5, 487, 0), (1187, 541, 0), (1172.4, 456, 0),
         (1150, 455, 0), (1138, 441.5, 0)]
SHELF = {-1: [(846, 375, 0), (1012, 375, 0), (1012, 399.5, 0.6), (846, 399.5, 0.6)],
         1: [(846, 375, 0), (1348, 375, 0), (1348, 399.5, 0.6), (846, 399.5, 0.6)]}
LIP = [(1180, 533.5, 0), (1370, 471.5, 0), (1370, 560, 0), (1180, 560, 0)]
FRONT_BOSS = [(1098, 438, 0), (1104, 449, 3), (1116, 455.5, 3), (1152, 455.5, 0), (1152, 438, 0)]
CHANNEL_COLS = (870.0, 1357.0)
FLOOR = 434.0
WALL_TOP = 398.0  # the right wall, under the cocking handle

# the cover from the rear: column, its crown's row, half width in mm
END = [(845.6, 352, 13.6), (846.4, 344, 14.5), (849, 334.5, 15.0), (856, 325, 15.2), (866, 314, 15.3),
       (876, 304.5, 15.3), (884, 301, 15.3)]
CROWN = [(905, 299), (1165, 299.5), (1300, 301), (1312, 304), (1361.5, 305)]
RIBS = ((968, 366), (1080, 352), (1193, 326), (1306, 326))  # column, the row each fades out at
DIP = mm(1.2)
RIB = mm(1.15)
RIB_LINE = ((-25, 0, 0), (-19, 1, 0), (-8.5, 1, 0), (-5.5, 0, 1), (4.5, 0, 1), (7.5, 1, 0), (18, 1, 0), (24, 0, 0))
FOOT = 383.4
ROOF = mm(11.0)
WALL = mm(1.1)
PORT = [(1006, 396, 0), (1006, 390, 0), (1028, 375, 4), (1151, 366, 0.4), (1151, 328.6, 6.6), (1356.6, 328.6, 0.5),
        (1356.6, 396, 0)]
COVER_STUD = (1350, 318.5)
BUTTON = [(841, 326, 0.8), (850, 311.5, 0.8), (866, 311, 1), (876, 325, 0), (858, 342, 0), (849, 334.5, 0.5)]
TAIL = [(803, 379, 0), (803, 361, 1.2), (806, 358.8, 0.6), (834, 358.5, 0.6), (836.6, 362, 0.6), (836.6, 379, 0)]
TAIL_HALF = mm(6.0)

PANEL = (1156.5, 1355.0, 332.0, 393.4)
PANEL_X = mm(13.6)
CARRIER = (1118.0, 1355.0, 313.0, 393.4)
CARRIER_HALF = mm(12.6)
CARRIER_PIN = (1223, 346)
CARRIER_NOTCH = [(1266, 325, 0), (1274, 325, 0), (1274, 343, 0.6), (1266, 343, 0.6)]
HANDLE = P(1334, 388.6)
# (mm out from the centre, radius in mm)
KNOB = [(12.0, 3.1), (19.4, 3.1), (21.0, 3.4), (26.0, 4.5), (28.6, 4.9), (30.8, 4.7), (31.6, 3.8), (31.9, 2.0)]


def in_well(d, s):
    """The (y, z) of a point d mm ahead of the magazine's back edge and s mm above the well's lip."""
    a = math.radians(sizes.MAG_TILT)
    _, y, z = sizes.MAG_AT
    return y - mm(d) * math.cos(a) + mm(s) * math.sin(a), z + mm(d) * math.sin(a) + mm(s) * math.cos(a)


def body(bm):
    mesh.slab(bm, pts(BODY), -sizes.RIGHT, sizes.LEFT, mm(0.6), steps=1)
    mesh.slab(bm, pts(REAR_WALL), -mm(12.2), mm(12.2), mm(0.8), steps=1)
    side_slab(bm, -1, pts(BLOCK), mm(13), sizes.WELL_RIGHT, mm(0.5))
    mesh.slab(bm, pts(FRONT_BOSS), -mm(7.6), mm(7.6), mm(0.8), steps=1)


def body_cuts(bm):
    c0, c1 = CHANNEL_COLS
    w = sizes.CHANNEL
    mesh.box(bm, (-w, Y(c1), Z(FLOOR)), (w, Y(c0), Z(330)))
    mesh.box(bm, (-mm(30), Y(1400), Z(WALL_TOP)), (-w + mm(0.5), Y(1006), Z(330)))
    # room for the carrier's side plate behind the port
    mesh.box(bm, (-PANEL_X - mm(0.3), Y(1010), Z(397)), (-w + mm(0.5), Y(c0), Z(330)))
    d0, d1 = (d / mm(1) for d in sizes.WELL_DEPTH)
    mesh.prism(bm, [in_well(d0, -14), in_well(d1, -14), in_well(d1, 44.5), in_well(d0, 44.5)], -sizes.WELL, sizes.WELL)
    mesh.box(bm, (-mm(3.6), Y(1066), Z(460)), (mm(3.6), Y(1028), Z(FLOOR - 4)))
    side_slab(bm, -1, pts(SHELF[-1]), sizes.RIGHT - mm(1.2), mm(30))
    side_slab(bm, 1, pts(SHELF[1]), sizes.LEFT - mm(1.4), mm(30))
    for side, x in ((-1, sizes.WELL_RIGHT), (1, sizes.LEFT)):
        side_slab(bm, side, pts(LIP), x - mm(1.1), mm(30))


def rail(bm):
    """The rail for a scope's clamp, on the left."""
    from attachments import pso1
    c0, c1 = sizes.RAIL_COLS
    pso1.rail(bm, sizes.LEFT, Y(c1), Y(c0), sizes.RAIL_AT[2])


def tail(bm):
    """The lug behind the receiver that the cover's catch works in."""
    mesh.slab(bm, pts(TAIL), -TAIL_HALF, TAIL_HALF, mm(0.6), steps=1)


def button(bm):
    mesh.slab(bm, pts(BUTTON), -mm(4.4), mm(4.4), mm(0.6), steps=1)


def _section(col, crown, half, rib, fade, grow=0.0, count=8):
    """One ring of the cover: upright sides under a roof that is flat on top and round at its edges."""
    y, foot, top = Y(col), Z(FOOT), Z(crown) - grow
    half = mm(half) - grow
    rise = min(ROOF - grow, (top - foot) * 0.7)
    side = [(half, foot)] + [(half, foot + (top - rise - foot) * k) for k in (0.33, 0.66)]
    for i in range(count + 1):
        a = math.pi / 2 * i / count
        side.append((half * math.cos(a) ** (2 / 2.9), top - rise + rise * math.sin(a) ** (2 / 2.9)))
    if rib:
        side = [(x + rib * smooth((z - Z(fade)) / mm(6)) * min(1.0, x / half * 1.4), z) for x, z in side]
    return [(x, y, z) for x, z in side] + [(-x, y, z) for x, z in reversed(side) if x > 1e-6]


def _cover_rings():
    rings = [(c, r, h, 0.0, 0) for c, r, h in END]
    rings.append((905, 299, 15.3, 0.0, 0))
    for c, fade in RIBS:
        for off, dip, rib in RIB_LINE:
            rings.append((c + off, lerp_line(CROWN, c + off) + dip * DIP / sizes.px(1), 15.3, rib * RIB, fade))
    rings += [(1361.5, 305, 15.3, 0.0, 0)]
    return [_section(*r) for r in rings]


def cover(bm):
    mesh.loft(bm, _cover_rings())
    for side in (1, -1):
        y, z = P(*COVER_STUD)
        mesh.lathe(bm, [(-mm(1), mm(2.2)), (mm(1.2), mm(2.2)), (mm(1.6), mm(1.7))],
                   (side * sizes.COVER * 0.985, y, z), (side, 0, 0), 12)


def cover_cuts(bm):
    inner = [_section(c, r, 15.3, 0.0, 0, WALL) for c, r in ((851, 338), (866, 319), (882, 307), (1370, 307.5))]
    low = Z(FOOT) - mm(4)
    mesh.loft(bm, [[(x, y, low if i in (0, len(ring) - 1) else z) for i, (x, y, z) in enumerate(ring)]
                   for ring in inner])
    side_slab(bm, -1, pts(PORT), mm(5), mm(30), segs=4)


def carrier(bm):
    c0, c1, top, foot = PANEL
    mesh.slab(bm, [(*P(c0, foot), 0.0), (*P(c0, top), mm(5.8)), (*P(c1, top), 0.0), (*P(c1, foot), 0.0)],
              -PANEL_X, mm(4), mm(0.4), steps=1, segs=4)
    c0, c1, top, foot = CARRIER
    mesh.loft(bm, [mesh.rounded_rect(Y(c), CARRIER_HALF - d, Z(foot - 1) + d, Z(top) - d, mm(1), mm(9), corner=4)
                   for c, d in ((c0, mm(1)), (c0 + 2.6, 0), (c1 - 5, 0), (c1 - 3, mm(0.8)))])
    # its lip closes the gap over the right wall
    mesh.box(bm, (-mm(11.4), Y(c1 - 6), Z(402)), (-mm(9.8), Y(c0 + 6), Z(foot - 4)))


def carrier_cuts(bm):
    side_slab(bm, -1, pts(CARRIER_NOTCH), PANEL_X - mm(1.6), mm(20))
    turned(bm, [(Y(1362), mm(10.6)), (Y(1340), mm(10.6))], BORE_Z, 20)


def handle(bm):
    x0 = KNOB[0][0]
    mesh.lathe(bm, [(mm(x - x0), mm(r)) for x, r in KNOB], (-mm(x0), *HANDLE), (-1, 0, 0), 20)
    # the pin's end in the side plate; it moves with the handle
    mesh.lathe(bm, [(-mm(1), mm(1.5)), (mm(0.25), mm(1.5)), (mm(0.5), 0.0)], (-PANEL_X, *P(*CARRIER_PIN)), (-1, 0, 0), 12)


def fit(made, steel, scope_rail=True):
    def whole(bm):
        body(bm)
        if scope_rail:
            rail(bm)
    made("Receiver", whole, steel, 0.3, angle=50, segments=1, cut=body_cuts)
    made("TopCover", cover, steel, 0.2, angle=179, sharp=30, segments=1, cut=cover_cuts)
    made("CoverButton", button, steel, 0.25, segments=1)
    made("TailLug", tail, steel, 0.25, segments=1)
    origin = (0.0, sizes.BREECH_Y, BORE_Z)
    bolt = made("BoltCarrier", carrier, steel, 0.25, origin, segments=1, cut=carrier_cuts)
    crease(made("CockingHandle", handle, steel, 0.2, origin, 179, segments=1, parent=bolt), 40)
    return bolt
