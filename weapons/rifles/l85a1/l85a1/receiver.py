"""The two pressed steel housings with their ribs, joint and rivets, and what is fixed to them."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import lerp_line, side_slab

from . import frame, shading
from .frame import P, Y, Z, capsule, made, mm, pts, section

# where the side steps out to the flange along the joint: column, row
STEP = [(66, 264), (147, 264), (161, 256), (630, 256), (645, 268), (745, 268), (758, 256),
        (997, 256), (1010, 268), (1084, 268)]
TOP = [(135, 177.5), (1083, 181.5)]
CAVITY = (100, 1045, 190, 264)
PORT = pts((328, 206, 1.5), (643, 206, 2.5), (643, 249, 2.5), (328, 249, 1.5))
VENTS = ((713, 761), (783, 830), (850, 898), (940, 974), (995, 1029))
VENT_ROWS = (204.5, 222)

LOWER = pts((67, 283, 0.5), (1083, 283, 0.5), (1083, 322, 0.5), (1076, 323, 0.5), (1076, 338, 0.5),
            (1008, 343), (838, 355), (641, 368, 0.6), (636, 386, 0.8), (472, 398, 0.8), (463, 383, 0.6),
            (168, 405.5), (67, 412, 0.5))
BAND = pts((122, 262), (1100, 262), (1100, 314), (122, 314, 3.5))
TONGUE = [(62, 269), (1078, 269), (1078, 300), (62, 300)]
WELL = pts((462, 372), (642, 360), (642, 442, 0.6), (462, 456, 0.6))
LIP = pts((459, 450, 0.6), (644, 435, 0.6), (644, 442, 0.6), (459, 458, 0.6))
WELL_IN = [(469, 286), (630, 286), (630, 480), (469, 480)]
BLOCK = pts((1014, 330), (1067, 330), (1067, 360, 0.5), (1014, 360, 0.5))

PINS = ((331, 359, 3.6, True), (430, 338, 3.5, True), (670, 327, 2.7, False))
TAKEDOWN = (1060, 302)


def _step(bm, col):
    s = lerp_line(STEP, col)
    top = TOP[0][1] + (TOP[1][1] - TOP[0][1]) * (col - TOP[0][0]) / (TOP[1][0] - TOP[0][0])
    ring = section((17.9, 277), (17.9, s + 6.5), (16.2, s), (16.2, 188), (12.8, top))
    return [(x, Y(col), z) for x, z in ring]


def _upper(bm):
    mesh.loft(bm, [_step(bm, c) for c, _ in STEP])
    side_slab(bm, -1, capsule(146, 320, 197, 216), mm(14.5), mm(17.7), mm(1.2), steps=1, segs=3)
    # two flats beaten out over the welds that hold the barrel's block
    side_slab(bm, -1, pts((654, 208, 2.4), (697, 208, 2.4), (697, 224, 2.4), (654, 224, 2.4)), mm(15), mm(17.5), mm(0.9), segs=2)
    side_slab(bm, 1, capsule(620, 664, 207, 222), mm(15), mm(17.5), mm(0.9), segs=2)


def _cavity(bm):
    c0, c1, r0, r1 = CAVITY
    mesh.box(bm, (-mm(13.6), Y(c1), Z(r1)), (mm(13.6), Y(c0), Z(r0)))


def _port(bm):
    mesh.slab(bm, PORT, -mm(24), -mm(11), 0.0)


def _vents(bm):
    for a, b in VENTS:
        mesh.slab(bm, capsule(a, b, *VENT_ROWS), -mm(24), mm(24), 0.0, segs=3)


def _lower(bm):
    w = frame.FLANGE_HALF
    mesh.slab(bm, LOWER, -w, w, mm(1.3), steps=1, segs=2)
    mesh.prism(bm, [P(*p) for p in TONGUE], -mm(15), mm(15))
    # closes the joint with the handguard
    mesh.prism(bm, [P(*p) for p in ((1070, 287), (1096, 287), (1096, 314), (1070, 314))], -mm(12), mm(12))
    mesh.slab(bm, WELL, -frame.WELL_HALF, frame.WELL_HALF, mm(1.2), steps=1, segs=1)
    mesh.slab(bm, LIP, -mm(17.2), mm(17.2), mm(0.8), steps=1)
    mesh.slab(bm, BLOCK, -mm(9), mm(9), mm(0.6), steps=1)
    rib = pts((496, 414, 3.5), (615, 405, 3.5), (615, 427, 3.5), (496, 435, 3.5))
    side_slab(bm, -1, rib, mm(14.5), mm(17.4), mm(1.2), steps=1, segs=3)
    side_slab(bm, 1, pts((548, 399, 2), (610, 394, 2), (610, 424, 2), (548, 428, 2)), mm(14.5), mm(17.4),
              mm(1.2), steps=1, segs=2)


def _bands(bm):
    for side in (1, -1):
        side_slab(bm, side, BAND, frame.BAND_HALF, mm(30))


def _lower_cuts(bm):
    mesh.prism(bm, [P(*p) for p in WELL_IN], -frame.WELL_IN, frame.WELL_IN)
    mesh.box(bm, (-mm(4.3), Y(1050), Z(366)), (mm(4.3), Y(1020), Z(348)))


CAP = pts((62, 170, 0.6), (130, 170, 0.6), (130, 228, 1.2), (62, 228, 1.2))


def _cap(bm):
    """The folded plate round the receiver's rear end that holds the butt."""
    mesh.slab(bm, CAP, -mm(17.8), mm(17.8), mm(1.4), steps=1, segs=2)


def _head(bm, side, x, at, r, high, dish=True):
    line = [(-mm(2.3), r), (high - mm(0.5), r), (high, r - mm(0.5))]
    line += [(high, r - mm(1.1)), (high - mm(0.5), r - mm(1.5)), (high - mm(0.5), 0)] if dish else []
    mesh.lathe(bm, line, (side * x, *P(*at)), (side, 0, 0), 12)


def _boss(bm, side, x, at, r, high):
    mesh.lathe(bm, [(-mm(1), r + mm(0.8)), (0, r + mm(0.8)), (high, r)],
               (side * x, *P(*at)), (side, 0, 0), 16)


def _pins(bm):
    w = frame.FLANGE_HALF
    for col, row, r, boss in PINS:
        for side in (1, -1):
            _head(bm, side, w, (col, row), mm(r if side < 0 or boss else 4.2), mm(3.2 if boss else 2.2))
    for side in (1, -1):
        _head(bm, side, frame.BAND_HALF, TAKEDOWN, mm(3.6), mm(2.4), False)
        _head(bm, side, mm(17.8), (93, 194) if side < 0 else (94, 199), mm(2.9 if side < 0 else 7.6), mm(2.8))
    # the bolt catch button on the left
    side_slab(bm, 1, pts((351, 286, 1), (373, 286, 1), (373, 311, 1), (351, 311, 1)), mm(15), mm(19.0), mm(0.7), steps=1)
    _head(bm, -1, mm(17.8), (95, 212), mm(3.0), mm(2.0))


def _bosses(bm):
    w = frame.FLANGE_HALF
    for col, row, r, boss in PINS:
        if boss:
            _boss(bm, -1, w, (col, row), mm(r + 1.8), mm(1.5))
    _boss(bm, 1, w, (430, 338), mm(5.0), mm(1.5))
    # the plate that locks the rear pin on the left
    side_slab(bm, 1, pts((354, 342, 3), (330, 338, 1), (276, 336, 1.5), (274, 348, 1.5), (318, 378, 4), (350, 376, 5)),
              mm(17.0), mm(19.5), mm(0.6))
    # behind the dust cover: its catch's plate above and its hinge's plate below
    side_slab(bm, -1, pts((357, 187, 1.2), (391, 187, 1.2), (391, 209.6, 0.6), (402, 209.6, 0.6), (402, 217, 0.6), (357, 217, 0.6)),
              mm(15), mm(17.7), mm(0.5))
    side_slab(bm, -1, pts((317, 257, 0.8), (440, 257, 0.8), (440, 273.5, 0.8), (317, 273.5, 0.8)), mm(16), mm(19.4), mm(0.5))
    for col, row, x in ((378, 196, 17.7), (359, 265, 19.4), (412, 265.5, 19.4)):
        mesh.lathe(bm, [(-mm(1), mm(1.9)), (mm(0.9), mm(1.9)), (mm(1.4), mm(1.2))],
                   (-mm(x), *P(col, row)), (-1, 0, 0), 10)
    # the hinge's rod
    x, z = frame.COVER_HINGE
    mesh.cylinder(bm, (x, Y(443), z), (x, Y(284), z), mm(1.25), 8)
    for col in (292, 438):
        mesh.cylinder(bm, (-mm(17), Y(col), z), (x, Y(col), z), mm(1.6), 8)
    # the pin the magazine release rocks on
    y = Y(529)
    mesh.cylinder(bm, (mm(20.2), y, Z(359)), (mm(20.2), y, Z(326)), mm(1.5), 8)
    for row in (361, 324):
        mesh.box(bm, (mm(17), y - mm(2), Z(row) - mm(1.3)), (mm(22), y + mm(2), Z(row) + mm(1.3)))


def _rail(bm):
    mesh.extrude_y(bm, section((8.0, 183), (8.0, 175.5), (10.5, 171), (10.5, 166)), Y(910), Y(537))


def _rail_cuts(bm):
    """The cross slots that a sight's clamp bolts drop into."""
    for col in (574, 780):
        mesh.box(bm, (-mm(20), Y(col + 7), Z(171.5)), (mm(20), Y(col - 7), Z(150)))


GUARD = [(1061, 352.5), (1075, 350), (1090, 346.5), (1101, 345.5), (1112, 348), (1123, 354.5), (1131, 364),
         (1136.5, 375), (1138.5, 387), (1137, 399), (1131.5, 410), (1121, 420), (1106, 428.5), (1086, 434.5),
         (1064, 437.5), (1044, 436), (1024, 430), (1000, 420)]


def _guard(bm):
    line = mesh.fillet([P(*p) for p in GUARD], mm(12), segs=5, closed=False)
    widths = [mm(1.1 + 0.9 * math.sin(math.pi * i / (len(line) - 1))) for i in range(len(line))]
    outline = mesh.strip(line, widths)
    n = len(line)
    half = mm(5.2)
    mesh.loft(bm, [[(-half, *outline[i]), (half, *outline[i]), (half, *outline[2 * n - 1 - i]), (-half, *outline[2 * n - 1 - i])]
                   for i in range(n)])


def build():
    made("Upper", _upper, shading.STEEL, 0.4, segments=1, angle=62, first=(_cavity, _port), cut=_vents)
    made("Lower", _lower, shading.STEEL, 0.45, segments=1, first=(_bands,), cut=_lower_cuts)
    made("EndCap", _cap, shading.STEEL, 0.3, segments=1)
    made("Fixings", _bosses, shading.STEEL, 0.25, segments=1)
    made("Pins", _pins, shading.BARE, 0.2, segments=1, angle=TURNED)
    made("SightRail", _rail, shading.STEEL, 0.4, segments=1, cut=_rail_cuts)
    made("TriggerGuard", _guard, shading.STEEL, 0.2, segments=1)
