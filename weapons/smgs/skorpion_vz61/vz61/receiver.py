from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm, px
from .shading import material

STEEL = material("Blued")
HALF = frame.UPPER_HALF
TOP_Z = Z(frame.RECEIVER_TOP_ROW)
SPLIT_Z = Z(frame.SPLIT_ROW)
TOP_R = mm(5.0)

NOSE = [(200, mm(5.9), 141, 195), (210, mm(9.5), 112, 214), (225, mm(11.8), 96, 224),
        (245, mm(13.0), 89, 229), (270, mm(13.0), 86, 231), (296, mm(12.3), 85, 233)]
BARREL_R = mm(5.7)
BORE_R = mm(3.9)
COLLAR = (180, 206, mm(6.6))

SLOT = (355, 760, 112, 132)
SLOT_DEPTH = mm(1.6)
KNOB = (377, 112)
KNOB_R = mm(8.0)
KNOB_OUT = frame.WIDTH / 2
BOLT_STROKE = px(SLOT[1] - KNOB[0]) - KNOB_R
RIBS = ((945, 968), (1037, 1062))
RIB_ROWS = (66, 184)
RIB_PROUD = mm(0.8)
CAP_GROOVE = [(1118, 72), (1118, 178), (1124, 184), (1160, 184)]
CAP_GROOVE_W = mm(0.9)
CAP_GROOVE_DEPTH = mm(0.5)
PORT = (548, 700)
PORT_HALF = mm(5.5)


def _ring(y, proud=0.0):
    return mesh.rounded_rect(y, HALF + proud, SPLIT_Z, TOP_Z + proud, mm(1.0), TOP_R + proud)


def _upper(bm):
    rings = [_ring(Y(frame.RECEIVER_FRONT_COL))]
    for c0, c1 in RIBS:
        rings += [_ring(Y(c0 - 2)), _ring(Y(c0 + 1), RIB_PROUD), _ring(Y(c1 - 1), RIB_PROUD),
                  _ring(Y(c1 + 2))]
    rings.append(_ring(Y(frame.RECEIVER_REAR_COL)))
    mesh.loft(bm, rings)


def _upper_cuts(bm):
    c0, c1, r0, r1 = SLOT
    slot = mesh.fillet([P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)], px((r1 - r0) / 2 - 0.5))
    for side in (1, -1):
        x = side * HALF
        mesh.prism(bm, slot, min(x - side * SLOT_DEPTH, x + side * mm(3)),
                   max(x - side * SLOT_DEPTH, x + side * mm(3)))
    groove = mesh.strip([P(c, r) for c, r in CAP_GROOVE], CAP_GROOVE_W)
    for side in (1, -1):
        x = side * HALF
        mesh.prism(bm, groove, min(x - side * CAP_GROOVE_DEPTH, x + side * mm(3)),
                   max(x - side * CAP_GROOVE_DEPTH, x + side * mm(3)))
    mesh.box(bm, (-PORT_HALF, Y(PORT[0]), frame.BORE_Z), (PORT_HALF, Y(PORT[1]), TOP_Z + mm(3)))


def _nose(bm):
    rings = [mesh.rounded_rect(Y(c), half, Z(bot), Z(top), mm(6), mm(6))
             for c, half, top, bot in NOSE]
    mesh.loft(bm, rings)


def _barrel(bm):
    y0 = frame.MUZZLE_Y
    a, b, r = COLLAR
    ta, tb = Y(a) - y0, Y(b) - y0
    mesh.lathe(bm, [(0, BORE_R), (0, BARREL_R - mm(0.6)), (mm(0.6), BARREL_R),
                    (ta, BARREL_R), (ta, r), (tb, r), (tb, BORE_R)],
               (0.0, y0, frame.BORE_Z), (0, 1, 0), 20, closed=True)


def _front_sight(bm):
    base = mesh.fillet([P(304, 60), P(372, 60), P(376, 78), P(300, 78)], mm(2))
    mesh.slab(bm, base, -mm(5), mm(5), mm(1), steps=1)
    for side in (1, -1):
        ear = mesh.fillet([P(314, 27), P(364, 27), P(368, 62), P(310, 62)], mm(1.5))
        mesh.slab(bm, ear, side * mm(3.0), side * mm(4.6), mm(0.4), steps=1)
    post = mesh.fillet([P(333, 33), P(343, 33), P(345, 62), P(331, 62)], mm(0.5))
    mesh.prism(bm, post, -mm(0.9), mm(0.9))


def _rear_sight(bm):
    base = mesh.fillet([P(1040, 56), P(1150, 52), P(1152, 78), P(1036, 78)], mm(2.5))
    mesh.slab(bm, base, -mm(8), mm(8), mm(1.2), steps=1)
    leaf = mesh.fillet([P(1118, 40), P(1140, 40), P(1142, 56), P(1116, 56)], mm(1))
    mesh.slab(bm, leaf, -mm(6), mm(6), mm(0.4), steps=1)


def _rear_end(bm):
    hy, hz = frame.HINGE
    plate = mesh.fillet([P(1180, 80), P(1200, 92), P(1205, 190), P(1180, 192)], mm(1.5))
    mesh.slab(bm, plate, -HALF + mm(1.2), HALF - mm(1.2), mm(1.2), steps=2)
    ear = [P(1196, 118), (hy - px(4), hz + px(34)), (hy + px(24), hz + px(20)),
           (hy + px(26), hz - px(14)), (hy + px(6), hz - px(34)), P(1196, 190)]
    ear = mesh.fillet(ear, mm(4))
    for side in (1, -1):
        mesh.slab(bm, ear, min(side * mm(8.0), side * HALF), max(side * mm(8.0), side * HALF),
                  mm(1.0), steps=2)


def _knobs(bm):
    y, z = P(*KNOB)
    for side in (1, -1):
        c = (side * (HALF - SLOT_DEPTH), y, z)
        prof = [(0, mm(2.8)), (mm(2.5), mm(2.8)), (mm(2.6), KNOB_R - mm(1)),
                (mm(3.4), KNOB_R), (mm(6.4), KNOB_R), (mm(7.4), KNOB_R - mm(1.6)),
                (KNOB_OUT - (HALF - SLOT_DEPTH), mm(2.5)), (KNOB_OUT - (HALF - SLOT_DEPTH), 0)]
        mesh.lathe(bm, prof, c, (side, 0, 0), 20)


def build():
    upper = part("VZ61_Receiver", "Base", _upper, STEEL)
    finish(upper, mm(0.5), cut=_upper_cuts)
    finish(part("VZ61_Nose", "Base", _nose, STEEL), mm(0.4))
    finish(part("VZ61_Barrel", "Base", _barrel, STEEL), mm(0.3))
    finish(part("VZ61_FrontSight", "Base", _front_sight, STEEL), mm(0.3))
    finish(part("VZ61_RearSight", "Base", _rear_sight, STEEL), mm(0.3))
    finish(part("VZ61_RearEnd", "Base", _rear_end, STEEL), mm(0.4))
    y, z = P(*KNOB)
    finish(part("VZ61_Bolt", "Base", _knobs, STEEL, origin=(0.0, y, z)), mm(0.3))
    return upper
