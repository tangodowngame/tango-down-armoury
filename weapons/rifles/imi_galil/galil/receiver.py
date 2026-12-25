"""The milled receiver, the top cover, and the bolt carrier with its upright charging handle."""
import math

from weapon_kit import mesh
from weapon_kit.ak import cover as ak_cover
from weapon_kit.shapes import crease, side_slab, turned

from . import shading
from .frame import BORE_Z, CHANNEL, P, RECEIVER, WELL, Y, Z, made, mm, pts

# column, floor row, roof row, from the rear
BODY = [(307.6, 112.4, 76), (341, 121.2, 76), (455, 119.2, 76), (482, 118.0, 76), (494.6, 116.2, 76), (495.2, 116.1, 73.4),
        (550, 107.6, 73.4), (590.4, 103.0, 73.4), (590.8, 103.0, 57.0), (613.6, 100.6, 57.0)]
CHAMFER = (mm(1.5), mm(1.5))
# the round bridge over the front that the gas tube runs into: column, inset in mm
BRIDGE = [(591.8, 0.0), (613.0, 0.0), (614.8, 1.6)]
LEFT_STEP = [(537.6, 80, 0), (537.6, 67.8, 1.6), (591, 67.8, 0), (591, 80, 0)]
RIGHT_CUT = [(509.6, 88.8, 1.6), (522, 87.6, 0), (604, 87.0, 1.6), (604, 116, 0), (550.6, 116, 0), (550.6, 103.6, 1.0), (509.6, 103.6, 1.6)]
LEFT_CUT = [(506.8, 85.2, 3.0), (561, 84.2, 0.6), (563, 82.2, 0.6), (602.4, 81.6, 1.4), (602.4, 116, 0), (550.6, 116, 0), (550.6, 103.0, 0.8),
            (506.8, 103.0, 3.0)]
CUT_DEPTH = mm(2.3)
MAG_WELL = (478.4, 557.6)
PINS = ((408, 113, 2.3), (453.8, 103.6, 2.6), (471.4, 109.2, 2.6))
LEFT_PINS = ((380, 88.5, 4.6),)
SMALL_HOLE = P(317.8, 97.6)

COVER = ak_cover.Cover(Z(37.9), Y(590.0), P(341, 40), Y(312.4))
RIB = (347, 455)
# the port and the slot behind it that the handle runs back in, which the selector covers
PORT = [(470, 80, 0), (470, 66.5, 0), (495.4, 66.5, 0), (496.6, 57, 4), (505, 49.6, 6), (596, 49.6, 0), (596, 80, 0)]
CARRIER = (589.0, 470.0)
STEM = 584.4


def _section(y, foot, top, half):
    a, b = CHAMFER
    e = mm(0.9)
    side = [(half - a, foot), (half, foot + b), (half, top - e), (half - e, top)]
    return [(x, y, z) for x, z in side + [(-x, z) for x, z in reversed(side)]]


def _receiver(bm):
    mesh.loft(bm, [_section(Y(c), Z(foot), Z(top), RECEIVER) for c, foot, top in BODY])
    side_slab(bm, 1, pts(LEFT_STEP), CHANNEL, RECEIVER)
    rings = []
    for c, i in BRIDGE:
        i = mm(i)
        rings.append(mesh.rounded_rect(Y(c), mm(16.2) - i, Z(66), Z(37.3) - i, mm(1), mm(11.5) - i, corner=6))
    mesh.loft(bm, rings)


def _receiver_cuts(bm):
    mesh.box(bm, (-CHANNEL, Y(589.4), Z(84)), (CHANNEL, Y(321), Z(60)))
    mesh.box(bm, (-WELL, Y(588.4), Z(97)), (WELL, Y(323), Z(82)))
    mesh.box(bm, (-WELL, Y(MAG_WELL[1]), Z(130)), (WELL, Y(MAG_WELL[0]), Z(95)))
    # room behind the well for the magazine's back lug, and the trigger's slot
    mesh.box(bm, (-mm(6.4), Y(479), Z(130)), (mm(6.4), Y(473.6), Z(95)))
    mesh.box(bm, (-mm(4.4), Y(417), Z(130)), (mm(4.4), Y(394.6), Z(95)))
    for s, cut in ((-1, RIGHT_CUT), (1, LEFT_CUT)):
        mesh.flared_cut(bm, pts(cut), s * (RECEIVER - CUT_DEPTH), s * RECEIVER, mm(1.6), steps=2, segs=4)
    for s in (1, -1):
        mesh.cylinder(bm, (s * (RECEIVER - mm(3)), *SMALL_HOLE), (s * (RECEIVER + mm(3)), *SMALL_HOLE), mm(2.9), 14)
    # two dents the selector drops into
    for r in (98, 110):
        side_slab(bm, -1, pts([(479, r, 0), (482, r - 1.2, 0), (491, r - 1.2, 0), (493, r, 0), (491, r + 1.2, 0), (482, r + 1.2, 0)]),
                  RECEIVER - mm(0.9), RECEIVER + mm(3))


def _pins(bm):
    for s, pins in ((-1, PINS), (1, PINS + LEFT_PINS)):
        for c, r, size in pins:
            x, high = s * RECEIVER, mm(1.8 if size > 4 else 1.2)
            dish = [(mm(1.8), mm(size * 0.55)), (mm(1.2), mm(size * 0.45)), (mm(1.2), 0)] if size > 4 else [(mm(1.2), 0)]
            mesh.lathe(bm, [(-mm(1), mm(size)), (high - mm(0.4), mm(size)), (high, mm(size - 0.5)), *dish], (x, *P(c, r)), (s, 0, 0), 16 if size > 4 else 10)
    for s in (1, -1):
        mesh.lathe(bm, [(-mm(2.4), mm(1.75)), (-mm(2.4), mm(3.2)), (mm(1.2), mm(3.2)), (mm(1.2), mm(1.75))], (s * RECEIVER, *SMALL_HOLE),
                   (s, 0, 0), 14, closed=True)


def _cover(bm):
    COVER.build(bm)
    # the shallow rib pressed along its back behind the port
    c0, c1 = RIB
    z = Z(37.9)
    ends = ((c0, 0.4), (c1 - 14, 1.05), (c1, -0.5))
    mesh.loft(bm, [mesh.rounded_rect(Y(c), mm(5.6), z - mm(3), z + mm(h), mm(0.5), mm(1.6), corner=2) for c, h in ends])


def _cover_cuts(bm):
    COVER.hollow(bm)
    side_slab(bm, -1, pts(PORT), mm(4), mm(30), segs=4)
    # the left wall of the receiver rises beside its front end
    side_slab(bm, 1, pts([(536.8, 90, 0), (536.8, 67.0, 1.6), (596, 67.0, 0), (596, 90, 0)]), mm(8), mm(30))


def _carrier(bm):
    y0, y1, e = Y(CARRIER[0]), Y(CARRIER[1]), mm(1.0)
    ends = ((y0, e), (y0 + e, 0.0), (y1 - e, 0.0), (y1, e))
    mesh.loft(bm, [mesh.rounded_rect(y, mm(13.4) - d, Z(76) + d, Z(59) - d, mm(1), mm(1.6)) for y, d in ends])
    mesh.loft(bm, [mesh.rounded_rect(y, mm(9.4) - d, Z(74), Z(41.4) - d, mm(1), mm(7.4), corner=5) for y, d in ends])


def _carrier_cuts(bm):
    # the hollow in its side that the empty cases leave through, with the bolt behind it
    mesh.slab(bm, pts([(501.5, 58.6, 3.4), (538, 58.6, 3.4), (538, 70.4, 3.0), (501.5, 70.4, 3.0)]), -mm(30), -mm(6.0), 0.0, segs=4)
    turned(bm, [(Y(600), mm(10.0)), (Y(570), mm(10.0))], BORE_Z, 24)


def _handle(bm):
    """A flat stem out of the carrier's right side that turns up beside the cover, and its knurled cap."""
    y = Y(STEM)
    e = mm(1.0)
    mesh.slab(bm, pts([(577.8, 67.3, 0.6), (587.4, 67.3, 0.6), (587.4, 72.6, 1), (577.8, 72.6, 1)]), -mm(23.4), -mm(10), e, steps=2)
    # row, half length, inner and outer x in mm
    stem = [(71.4, 6.9, -18.9, -24.8), (66, 6.7, -18.9, -25.0), (60, 5.2, -18.9, -24.8), (53, 4.1, -18.6, -24.2), (46, 3.7, -17.6, -23.0),
            (40, 3.7, -16.4, -21.8), (36.4, 3.7, -15.9, -21.3)]
    rings = []
    for r, half, xi, xo in stem:
        mid, reach = mm(xi + xo) / 2, abs(mm(xi - xo)) / 2
        rings.append([(mid + reach * math.copysign(abs(math.cos(a)) ** 0.55, math.cos(a)),
                       y + mm(half) * math.copysign(abs(math.sin(a)) ** 0.55, math.sin(a)), Z(r))
                      for a in (2 * math.pi * k / 16 for k in range(16))])
    mesh.loft(bm, rings)
    base = Z(38.4)
    top = Z(22.2) - base
    cap = [(0, 4.4), (0.8, 4.9), (2.4, 4.9), (3.0, 4.4), (3.6, 4.9), (8.0, 7.7), (12.6, 7.8), (13.2, 7.4)]
    segs, rows = 24, []
    for t, r in cap + [(top * 1000, 6.4)]:
        rows.append([(mm(r - (0.35 if r > 7.6 and k % 2 else 0)) * math.cos(2 * math.pi * k / segs) - mm(18.6),
                      y + mm(r - (0.35 if r > 7.6 and k % 2 else 0)) * math.sin(2 * math.pi * k / segs), base + mm(t)) for k in range(segs)])
    mesh.loft(bm, rows)


def _catch(bm):
    """The end of the recoil spring's guide that holds the cover, and the lug the cover's end sits against."""
    mesh.slab(bm, pts([(305.8, 60.4, 1), (309.6, 55.6, 1), (330, 55.6, 0), (330, 62.2, 0), (305.8, 62.2, 0.4)]), -mm(4.6), mm(4.6), mm(0.7), steps=1)
    mesh.slab(bm, pts([(309.2, 80, 0), (309.8, 71.8, 0.8), (312.6, 71.8, 0.8), (314, 80, 0)]), -mm(9), mm(9), mm(0.7), steps=1)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.3, angle=40, segments=1, merge=mm(0.15), cut=_receiver_cuts)
    crease(made("ReceiverPins", _pins, shading.CARRIER, 0.2, angle=179, segments=1), 40)
    made("TopCover", _cover, steel, 0.25, angle=60, segments=1, cut=_cover_cuts, merge=mm(0.15))
    made("CoverCatch", _catch, steel, 0.2, segments=1)
    at = (0.0, Y(STEM), BORE_Z)
    carrier = made("BoltCarrier", _carrier, shading.CARRIER, 0.2, at, segments=1, merge=mm(0.15), cut=_carrier_cuts)
    crease(made("ChargingHandle", _handle, steel, 0.1, at, 179, segments=1, parent=carrier), 38)
