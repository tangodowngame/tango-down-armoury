"""The milled receiver, its short top cover, and the bolt carrier that closes the action in front of it."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, BREECH_Y, CHANNEL, COVER, LEAN, P, RECEIVER, WELL, Y, Z, made, mm, pts

TOP, FOOT = 76.0, 173.4
CHAMFER = (mm(1.3), mm(1.3))
# the panel milled along each side, and the deeper cut over the magazine well
PANEL = [(590, 104, 1.0), (1013.4, 104, 0), (1013.4, 110, 0), (1003, 120, 0), (1003, 160, 1.0), (590, 160, 1.0)]
FRONT_CUT = [(1017, 112.5, 1.0), (1140, 112.5, 0), (1140, 190, 0), (1001, 190, 0), (1001, 122, 2.0)]
PANEL_DEPTH, FRONT_DEPTH = mm(1.2), mm(2.2)
MAG_WELL = (905.5, 1073.5)
RIM = [(937, 168, 0), (1077.5, 168, 0), (1077.5, 178.4, 0.8), (1070, 180, 0.8), (937, 180, 0.8)]
PINS = ((790, 161.5, 2.9), (905, 161, 2.7), (1093, 160, 2.0))
STOP_PIN = (743, 137, 2.8)
FRONT_LUG = [(1085, 168, 0), (1107, 168, 0), (1107, 181.4, 1.2), (1096, 181.4, 1.6), (1086, 176, 1.6)]

# the cover from the rear: column, top row, half width, corner radius in mm
COVER_RINGS = [(573.6, 57, 12.6, 5.0), (575, 53, 13.4, 5.6), (580, 44.6, 14.2, 6.4), (587, 36.6, 14.7, 7.0), (594, 30.4, 15.0, 7.4), (602, 27.2, 15.0, 7.6),
               (616, 26.4, 15.0, 7.6), (846, 26.4, 15.0, 7.6), (847.6, 27.6, 14.6, 7.2), (853, 27.6, 14.6, 7.2)]
COVER_FOOT = 79.0
WALL = mm(1.0)
SIDE_RIB = [(612, 44.4, 1.4), (620, 41.2, 1.4), (784, 41.2, 0), (784, 47.6, 0), (620, 47.6, 1.4)]
CROSS_RIBS = (784, 812, 840)
FLANGE = [(604, 66.5, 1.0), (850, 66.5, 0.6), (850, 73.2, 0.6), (604, 73.2, 1.0)]

CARRIER = (848.0, 1136.0)
CARRIER_TOP, CARRIER_FOOT = 32.2, 86.0


def _section(y, foot, top, half, lean):
    a, b = CHAMFER
    e = mm(0.7)
    side = [(half - a, foot), (half, foot + b), (half, top - e), (half - e, top)]
    return [(x, y - lean * (top - z), z) for x, z in side + [(-x, z) for x, z in reversed(side)]]


def _receiver(bm):
    half = RECEIVER
    mesh.loft(bm, [_section(Y(c), Z(FOOT), Z(TOP), half, lean) for c, lean in ((571.6, LEAN), (640, 0.0), (1000, 0.0), (1110, 0.0))])
    # the rails run on over the barrel to carry the rear sight and the upper handguard
    mesh.slab(bm, pts([(1098, TOP, 0), (1237.6, TOP, 0.6), (1237.6, 87.6, 0.6), (1136, 87.6, 0), (1136, 112, 0), (1098, 112, 0)]), -mm(15.4), mm(15.4), mm(0.7), steps=1)
    mesh.slab(bm, pts(RIM), -mm(15.2), mm(15.2), mm(0.8), steps=1)
    mesh.slab(bm, pts(FRONT_LUG), -mm(6.4), mm(6.4), mm(0.8), steps=1)


def _receiver_cuts(bm):
    half = RECEIVER
    mesh.box(bm, (-CHANNEL, BREECH_Y - mm(1.6), Z(128)), (CHANNEL, Y(604), Z(60)))
    mesh.box(bm, (-WELL, BREECH_Y - mm(1.6), Z(152)), (WELL, Y(606), Z(126)))
    # the carrier's nose rides over the chamber
    mesh.box(bm, (-mm(12.9), Y(1140), Z(84.6)), (mm(12.9), BREECH_Y, Z(60)))
    mesh.box(bm, (-WELL, Y(MAG_WELL[1]), Z(200)), (WELL, Y(MAG_WELL[0]), Z(150)))
    mesh.box(bm, (-mm(4.4), Y(806), Z(200)), (mm(4.4), Y(774), Z(150)))
    # the catch swings in a slot behind the well
    mesh.box(bm, (-mm(5.4), Y(907), Z(200)), (mm(5.4), Y(889), Z(150)))
    for s in (1, -1):
        mesh.flared_cut(bm, pts(PANEL), s * (half - PANEL_DEPTH), s * half, mm(0.7), steps=2, segs=3)
        mesh.flared_cut(bm, pts(FRONT_CUT), s * (half - FRONT_DEPTH), s * half, mm(2.0), steps=3, segs=4)
        # the joint of the block at the back that the cover is pinned to
        side_slab(bm, s, pts([(597.2, 60, 0), (600.6, 60, 0), (600.6, 101, 0.8), (597.2, 101, 0.8)]), half - mm(1.1), half + mm(3))


def _pins(bm):
    for s in (1, -1):
        for x, (c, r, size) in [(RECEIVER, p) for p in PINS[:2]] + [(RECEIVER - FRONT_DEPTH, PINS[2]), (RECEIVER - PANEL_DEPTH, STOP_PIN)]:
            mesh.lathe(bm, [(-mm(1), mm(size)), (mm(1.2), mm(size)), (mm(1.6), mm(size - 0.4)), (mm(1.6), 0)], (s * x, *P(c, r)), (s, 0, 0), 14)


def _takedown(bm):
    """The pin through the back of the receiver that holds the top cover; it pulls out to the right."""
    mesh.lathe(bm, [(-mm(1), mm(3.7)), (mm(1.6), mm(3.7)), (mm(2.3), mm(3.0)), (mm(2.3), 0)], (-RECEIVER, *frame.PIN), (-1, 0, 0), 20)
    mesh.lathe(bm, [(-mm(1), mm(3.1)), (mm(1.2), mm(3.1)), (mm(1.7), mm(2.5)), (mm(1.7), 0)], (RECEIVER, *frame.PIN), (1, 0, 0), 18)


def _cover_ring(c, top, half, r, grow=0.0, foot=COVER_FOOT):
    return mesh.rounded_rect(Y(c), half + grow, Z(foot), Z(top) + grow, mm(0.6), r + grow, corner=5)


def _cover(bm):
    rings = [_cover_ring(c, t, mm(h), mm(r)) for c, t, h, r in COVER_RINGS]
    mesh.loft(bm, rings)
    for s in (1, -1):
        side_slab(bm, s, pts(SIDE_RIB), COVER - mm(1.5), COVER + mm(1.0), mm(0.9), steps=2)
        side_slab(bm, s, pts(FLANGE), COVER - mm(1.5), COVER + mm(1.3), mm(1.0), steps=2)
    for c in CROSS_RIBS:
        ends = ((-4.6, -0.6), (-3.0, 0.5), (-1.0, 1.25), (1.0, 1.25), (3.0, 0.5), (4.6, -0.6))
        mesh.loft(bm, [_cover_ring(c + dc, 26.4, COVER, mm(7.6), mm(g), foot=67.0) for dc, g in ends])


def _cover_cuts(bm):
    rings = [_cover_ring(c, t, mm(h), mm(r), -WALL - mm(0.05), foot=90) for c, t, h, r in
             ((590, 34, 14.6, 7), (606, 27.6, 15.0, 7.6), (870, 27.6, 15.0, 7.6))]
    mesh.loft(bm, rings)


def _carrier(bm):
    e = mm(0.8)
    y0, y1 = Y(CARRIER[1]), Y(CARRIER[0])
    ends = ((y0, e), (y0 + e, 0.0), (y1 - e, 0.0), (y1, e))
    mesh.loft(bm, [mesh.rounded_rect(y, mm(12.6) - d, Z(CARRIER_FOOT), Z(CARRIER_TOP) - d, mm(0.6), mm(4.6), corner=4) for y, d in ends])
    # the thicker front the handle is set in
    side = [(1091.5, 36, 1), (1135, 36, 0), (1135, 73.4, 0), (1091.5, 73.4, 0.6)]
    for s in (1, -1):
        side_slab(bm, s, pts(side), mm(10), mm(13.9), mm(0.8), steps=1)
    # the tappet the piston strikes, just clear of the sight block's face
    mesh.box(bm, (-mm(6), Y(1141), Z(71)), (mm(6), Y(1130), Z(46)))
    # the bolt it carries over the magazine
    turned(bm, [(BREECH_Y + mm(0.6), mm(6.0)), (BREECH_Y + mm(1.2), mm(6.6)), (Y(900), mm(6.6)), (Y(898), mm(6.0))], BORE_Z, 20)
    mesh.box(bm, (-mm(7.4), Y(1072), Z(100)), (mm(7.4), Y(900), Z(70)))


def _carrier_cuts(bm):
    mesh.box(bm, (-mm(20), Y(1150), Z(100)), (mm(20), BREECH_Y + mm(1.6), Z(81.6)))
    # the sides of its nose slope back under the rear sight
    for s in (1, -1):
        mesh.prism(bm, [p[:2] for p in pts([(1160, 39.5), (1136, 39.5), (1122, 60.5), (1122, 100), (1160, 100)])], *sorted((s * mm(10.4), s * mm(20))))


def _handle(bm):
    """A round bar standing out to the right and up, with a ball for the fingers."""
    y, z = frame.HANDLE
    rise = Z(27.8) - z
    x0, x1 = mm(9.0), frame.HANDLE_REACH
    axis = (-(x1 - x0 - mm(3.4)), 0.0, rise)
    n = math.dist((0, 0, 0), axis)
    prof = [(0, 5.0), (4.0, 5.0), (6.4, 4.3), (8.6, 3.7), (n * 1000 - 7.0, 3.5), (n * 1000 - 5.6, 3.9), (n * 1000 - 4.0, 4.75), (n * 1000 - 1.6, 4.95), (n * 1000 + 0.8, 4.6),
            (n * 1000 + 2.2, 3.7), (n * 1000 + 2.7, 2.6), (n * 1000 + 2.7, 0)]
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in prof], (-x0, y, z), axis, 20)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.3, angle=40, segments=1, merge=mm(0.15), cut=_receiver_cuts)
    crease(made("ReceiverPins", _pins, shading.CARRIER, 0.2, angle=179, segments=1), 40)
    crease(made("TakedownPin", _takedown, shading.CARRIER, 0.2, (0.0, *frame.PIN), 179, segments=1), 40)
    made("TopCover", _cover, steel, 0.2, angle=179, sharp=36, segments=1, merge=mm(0.12), cut=_cover_cuts)
    at = (0.0, Y(CARRIER[1]), BORE_Z)
    carrier = made("BoltCarrier", _carrier, shading.CARRIER, 0.25, at, segments=1, merge=mm(0.15), cut=_carrier_cuts)
    crease(made("ChargingHandle", _handle, shading.CARRIER, 0.1, (0.0, *frame.HANDLE), 179, segments=1, parent=carrier), 38)
