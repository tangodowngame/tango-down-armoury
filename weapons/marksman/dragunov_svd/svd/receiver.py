"""The milled receiver, its pressed top cover and the bolt carrier under it."""
from weapon_kit import mesh
from weapon_kit.shapes import across, crease, lerp_line, oval, side_slab, smooth, stud, turned

from attachments import pso1

from . import frame, shading
from .frame import REAR, Y, Z, made, mm, pts

TOP = frame.RECEIVER_TOP
BODY = [(407, 176.8, 0.5), (603, 176.3, 0.5), (608, TOP, 1), (886.5, TOP, 0.5), (886.5, 213, 0.5),
        (715, 213, 5), (703, 217.5, 5), (692, 231.4, 1), (503.4, 231.4, 1), (499.6, 208.7, 1.5),
        (470, 204.3, 3), (411.5, 200.8, 2.5), (407, 197, 2)]
FLOOR = 197.0
WELL = (683.6, 829.0)
TRUNNION = (861.0, 9.2, 154.5)
PADS = {-1: [(708, 179.5, 1), (813, 179.5, 1), (813, 209.5, 2), (712, 209.5, 2.5)],
        1: [(752, 181, 1), (793, 181, 1), (793, 203, 1.5), (752, 203, 1.5)]}
GROOVE = [(836, 183, 3), (900, 183, 0), (900, 193.5, 0), (836, 193.5, 3)]
BAND = [(524, 240, 0), (524, 227, 0), (537, 220.5, 3), (652, 220.5, 3), (661, 228, 2), (661, 240, 0)]
REAR_GROOVE = [(497, 192, 3), (556, 192, 3), (556, 203, 3), (497, 203, 3)]
PINS = ((677.7, 219.3, 2.7), (532, 213.5, 1.6), (610, 214.5, 1.6))
LEVER = REAR([(228, 420, 9), (240, 362, 9), (480, 352, 2), (690, 352, 2), (690, 442, 2.5), (560, 462, 4),
              (300, 487, 9), (240, 478, 9)])
LEVER_AXIS = REAR([(290, 420)])[0]

# the cover, from the rear: column, its crown's row, half width
CROWN = [(405.6, 163.0, 13.6), (407.5, 157.5, 14.8), (410, 151.0, 15.6), (413.5, 144.5, 16.0),
         (418, 138.3, 16.2), (424, 132.8, 16.2), (431, 129.0, 16.2), (440, 127.2, 16.2), (452, 126.8, 16.2),
         (690, 126.2, 16.2), (700, 125.2, 16.2), (886.2, 125.2, 16.2)]
RIBS = ((527.0, 1.5), (600.0, 1.0), (664.0, 1.1))
RIB_HALF = 8.0
FEET = [(603, 176.8), (608, TOP)]  # the row its lower edge stands on
ARC = mm(15.5)
WALL = mm(1.45)
INSIDE_FROM = 414.0
PORT = [(597, 190, 0), (607, 172, 2), (620, 161.5, 5), (695, 161.5, 1.5), (695, 146, 1.5), (703, 139.3, 6),
        (808, 139.3, 6), (822, 142, 5), (853, 161.7, 4), (900, 161.7, 0), (900, 190, 0)]
BEADS = {-1: (468.0, 600.0), 1: (455.0, 812.0)}
END_PLATE = [(408, 175.6, 0.5), (409, 158.5, 2), (436, 157.4, 5), (443, 164.5, 3), (453, 167, 3),
             (459, 171.4, 2), (459.5, 175.6, 0.5)]
RIVETS = ((416.5, 163), (412.5, 170.4), (420, 170.8), (446, 169.6), (454, 171.0))
PLATE_PIN = (431, 165)
BUMP = (444.5, 152.5)

CARRIER = (697.0, 883.5, 140.6, 177.6)
CARRIER_HALF = mm(12.9)
TAIL = (628.0, 151.0, 175.0)
HANDLE = (866.5, 164.0)


def _receiver(bm):
    mesh.slab(bm, pts(BODY), -frame.RECEIVER, frame.RECEIVER, mm(0.9), steps=1)
    col, half, top = TRUNNION
    mesh.slab(bm, pts([(col, top, 3), (886, top, 1), (886, 200, 0), (col, 200, 0)]), -mm(half),
              mm(half), mm(3), steps=2)
    for side, pad in PADS.items():
        side_slab(bm, side, pts(pad), mm(14), frame.RECEIVER + mm(1.2), mm(0.5))
    c0, c1 = frame.RAIL_COLS
    pso1.rail(bm, frame.RECEIVER, Y(c1), Y(c0), frame.RAIL_AT[2])


def _receiver_cuts(bm):
    mesh.box(bm, (-frame.CHANNEL, Y(TRUNNION[0]), Z(FLOOR)), (frame.CHANNEL, Y(430), Z(150)))
    mesh.box(bm, (-frame.WELL, Y(WELL[1]), Z(245)), (frame.WELL, Y(WELL[0]), Z(FLOOR - 4)))
    mesh.box(bm, (-mm(3.6), Y(562), Z(240)), (mm(3.6), Y(524), Z(FLOOR - 3)))
    turned(bm, [(Y(890), mm(8.7)), (Y(855), mm(8.7))], frame.BORE_Z, 24)
    for side in (1, -1):
        side_slab(bm, side, pts(GROOVE), frame.RECEIVER - mm(2.0), mm(30))
        side_slab(bm, side, pts(BAND), frame.RECEIVER - mm(1.1), mm(30))
    side_slab(bm, 1, pts(REAR_GROOVE), frame.RECEIVER - mm(1.8), mm(30))


def _pins(bm):
    """The receiver's pins and the rivets of the plates at the cover's back corners."""
    x = frame.COVER + mm(1.2)
    for side in (1, -1):
        for c, r in RIVETS:
            stud(bm, side, x, frame.P(c, r), mm(1.1), mm(1.1), 6)
        stud(bm, side, x, frame.P(*PLATE_PIN), mm(2.6), mm(1.3), 10)
    for col, row, r in PINS:
        # the scope's jaw passes over the left ends of two
        for side in (1, -1) if col < 600 else (-1,):
            stud(bm, side, frame.RECEIVER, frame.P(col, row), mm(r), mm(1.2), 10)


def _lever(bm):
    """The lever that holds the cover down, on the right at the back."""
    x = frame.RECEIVER
    side_slab(bm, -1, pts(LEVER), x - mm(1), x + mm(2.2), mm(0.7))
    c, r = LEVER_AXIS
    rib = [(c + 4, r - 4, 2), (482, 180.5, 2), (486, 180.5, 1), (486, 192, 1), (478, 194, 2), (c + 4, r + 5, 2)]
    side_slab(bm, -1, pts(rib), x + mm(1), x + mm(3.7), mm(0.8))
    across(bm, frame.P(c, r), mm(4.0), -x, -x - mm(4.6), 18, mm(0.6))


def _lever_cuts(bm):
    y, z = frame.P(*LEVER_AXIS)
    mesh.box(bm, (-frame.RECEIVER - mm(6), y - mm(3), z - mm(0.5)),
             (-frame.RECEIVER - mm(3.7), y + mm(3), z + mm(0.5)))
    y, z = frame.P(497.5, 189)
    across(bm, (y, z), mm(1.9), -frame.RECEIVER - mm(1.2), -frame.RECEIVER - mm(6), 12)


def _section(col, crown, half, grow, count=6):
    """One ring of the cover: upright sides and an arched roof."""
    y, foot = Y(col), Z(lerp_line(FEET, col))
    rib = max([a * smooth((RIB_HALF - abs(col - c)) / 5.0) for c, a in RIBS] + [0.0])
    half, top = mm(half) + grow, Z(crown) + grow
    arc = min(ARC, (top - foot) * 0.8)
    side = [(half, foot), (half, foot + (top - arc - foot) * 0.6)]
    for x, z in reversed([(p[0], p[2]) for p in oval(0, half, top - 2 * arc, top, 2.25, 4 * count)
                          if p[0] >= -1e-9 and p[2] >= top - arc - 1e-9][:count + 1][::-1]):
        k = smooth((z - (top - arc)) / (arc * 0.5)) * mm(rib) if grow == 0 else 0.0
        side.append((x * (1 + k / half), z + k * max(0.0, (z - top + arc) / arc)))
    left = [(-x, z) for x, z in reversed(side) if x > 1e-6]
    return [(x, y, z) for x, z in side + left]


def _stations(grow):
    if grow == 0:
        cols = [c for c, _, _ in CROWN] + [c for c, _ in FEET]
        cols += [c + d for c, _ in RIBS for d in (-RIB_HALF, -3.0, 3.0, RIB_HALF)]
    else:
        cols = [INSIDE_FROM, 418, 424, 431, 440, 690, 886.2]
    crown, half = [(c, a) for c, a, _ in CROWN], [(c, b) for c, _, b in CROWN]
    return [_section(c, lerp_line(crown, c), lerp_line(half, c), grow) for c in sorted(cols)]


def _cover(bm):
    mesh.loft(bm, _stations(0.0))
    x = frame.COVER
    for side, (c0, c1) in BEADS.items():
        bead = [(c0, 163.4, 3), (c1, 163.4, 3), (c1, 172.4, 3), (c0, 172.4, 3)]
        side_slab(bm, side, pts(bead), x - mm(1.5), x + mm(1.3), mm(1.1))
    for side in (1, -1):
        side_slab(bm, side, pts(END_PLATE), x - mm(3), x + mm(1.2), mm(0.4))
        y, z = frame.P(*BUMP)
        mesh.loft(bm, [[(side * (x - mm(1.6) + d), y + a * mm(w), z + b * mm(h)) for a, b in
                        ((-1, -0.7), (0, -1), (1, -0.7), (1, 0.5), (0, 1.25), (-1, 0.5))]
                       for d, w, h in ((0, 2.7, 3.6), (mm(2.1), 2.4, 3.2), (mm(3.0), 1.2, 1.9))])


def _cover_cuts(bm):
    grown = _stations(-WALL)
    low = Z(FEET[0][1]) - mm(4)
    rings = [[(x, y, low if i in (0, len(r) - 1) else z) for i, (x, y, z) in enumerate(r)] for r in grown]
    mesh.loft(bm, [*rings, [(x, Y(895), z) for x, _, z in rings[-1]]])
    side_slab(bm, -1, pts(PORT), mm(4), mm(30))


def _carrier(bm):
    c0, c1, top, foot = CARRIER
    rings = [mesh.rounded_rect(Y(c), CARRIER_HALF - d, Z(foot) + d, Z(top) - d, mm(1), mm(8.5), corner=4)
             for c, d in ((c0, mm(1)), (c0 + 1.6, 0), (c1 - 1.6, 0), (c1, mm(1)))]
    mesh.loft(bm, rings)
    c, a, b = TAIL
    mesh.loft(bm, [mesh.rounded_rect(Y(k), mm(8) - d, Z(b) + d, Z(a) - d, mm(1), mm(5))
                   for k, d in ((c, mm(1)), (c + 1.6, 0), (c0 + 6, 0))])
    turned(bm, [(Y(859.6), mm(7.6)), (Y(858.4), mm(8.4)), (Y(810), mm(8.4))], frame.BORE_Z, 20)
    y, z = frame.P(*HANDLE)
    # it leaves through the gap under the cover's edge: x, half length and height, how far back, up
    stem = ((-10.5, 8.6, 2.9, 0.0, -2.2), (-16.7, 8.0, 2.9, 0.4, -2.2), (-19.0, 5.6, 4.6, 1.0, -0.6),
            (-25, 5.2, 4.4, 1.8, 0.0), (-33.0, 5.6, 4.8, 3.0, 0.0), (-36.6, 4.8, 4.0, 3.5, 0.0),
            (-37.8, 3.0, 2.4, 3.7, 0.0))
    mesh.loft(bm, [[(mm(x), y + mm(ry * u + back), z + mm(rz * v + up)) for u, v in _circle(14)]
                   for x, ry, rz, back, up in stem])


def _circle(n):
    return [(p[0], p[2]) for p in oval(0, 1.0, -1.0, 1.0, 2.2, n)]


def _carrier_cuts(bm):
    col, half, top = TRUNNION
    under = [(col - 4, top - 1.6, 0), (895, top - 1.6, 0), (895, 185, 0), (col - 4, 185, 0)]
    mesh.slab(bm, pts(under), -mm(half + 0.5), mm(half + 0.5), 0.0)
    # a step along the side, over the rails
    side_slab(bm, -1, pts([(690, 158.5, 0), (846, 158.5, 0), (846, 160.4, 0), (690, 160.4, 0)]),
              CARRIER_HALF - mm(0.7), mm(20))
    # its front end rides over the receiver's solid nose
    mesh.box(bm, (-mm(20), Y(895), Z(190)), (mm(20), Y(col - 4), Z(TOP - 0.8)))


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.4, angle=50, segments=1, cut=_receiver_cuts)
    crease(made("ReceiverPins", _pins, steel, 0.2, angle=179, segments=1), 40)
    made("CoverLatch", _lever, steel, 0.25, angle=50, segments=1, cut=_lever_cuts)
    made("TopCover", _cover, steel, 0.3, angle=48, segments=1, cut=_cover_cuts)
    crease(made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, frame.BREECH_Y, frame.BORE_Z),
                segments=1, cut=_carrier_cuts), 45)
