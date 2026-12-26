"""The stamped receiver with its rail for a night sight on the left, the top cover and the bolt carrier."""
from attachments import pso1
from weapon_kit import mesh
from weapon_kit.ak import controls
from weapon_kit.ak import cover as ak_cover
from weapon_kit.shapes import across, crease, side_slab, stud, turned

from . import frame, shading
from .frame import BORE_Z, FRONT, MAG_AT, P, RAIL, REAR, Y, Z, made, mm, pts

# column, floor row, roof row, from the rear
BODY = [(REAR, 185.5, 110), (600, 181.8, 108.2), (745, 175.5, 105.9), (870, 167.6, 103.8), (FRONT, 163, 102.6)]
BEND = (mm(1.7), mm(3.0))
TRUNNION = [(FRONT - 1, 110, 0), (FRONT - 1, 80.4, 1.2), (928, 72, 1.2), (923.4, 74, 1), (923.4, 110, 0)]
# fills the space inside the sight block, where light would show past the carrier
CORE = [(928, 110, 0), (928, 54, 0.6), (937, 54, 0.6), (939, 66, 0), (955, 69.4, 0), (955, 110, 0)]
FLOOR, SHELF = 139.0, 117.0
DIMPLE = [(778.5, 142.5, 5), (829, 142.5, 5), (829, 162, 5), (778.5, 162, 5)]
# below the selector's axle
STIFFENER = [(567, 144, 1), (599.4, 144, 1), (599.4, 153, 2.4), (594, 157.4, 2), (571, 157.4, 2), (567, 152, 2)]
RIVETS = ((491, 118), (502, 168.5), (552.5, 143), (732, 141), (847, 149), (908, 116.5), (939, 116))
LEFT_RIVETS = ((552.5, 143), (847, 149), (908, 116.5), (939, 116))
TRUNNION_RIVET = (939, 91)
PINS = ((624, 169), (699, 156), (727.5, 162.6))
LEFT_PINS = (PINS[0], PINS[2])  # the rail's plate covers the other
RIVET, PIN = mm(3.1), mm(2.7)
# the opening that the stock's latch shows in
LATCH = [(471, 137, 1), (512, 136, 4.9), (512, 156, 4.9), (472, 157.6, 1)]
LATCH_HOLE = (502, 145.4)

# a narrow round back on a skirt, which the pressed panels widen
SECTION = ((0.0, 2.2), (0.5, 5.0), (1.6, 7.6), (3.4, 9.6), (6.0, 10.9), (9.5, 11.4), (12.4, 11.8), (14.4, 13.0),
           (16.0, 15.0), (17.2, 16.0), (18.6, 16.4), (30.8, 16.4), (35.0, 16.1))
COVER = ak_cover.Cover(Z(43), Y(919.5), P(525, 43), Y(469), SECTION, 0.9)
PANEL_RIGHT = [(501, 80, 1.4), (633, 80, 0.8), (606, 101.6, 0.8), (482, 101.6, 1.4)]
PANEL_LEFT = [(501, 80, 1.4), (916, 80, 0.8), (916, 101.6, 0.8), (482, 101.6, 1.4)]
PANEL_X = (mm(15.9), mm(17.6))
# the port and the slot behind it that the handle runs back in, which the selector closes
PORT = [(604, 114, 0), (604, 106, 0), (634, 87.6, 2), (765, 87.6, 0), (773, 74, 6), (796, 60.6, 9), (930, 60.6, 0), (930, 114, 0)]
CATCH = (474, 81.0)
CATCH_STOP = [(481, 82, 0), (481, 68, 0.6), (488, 68, 0.6), (488, 82, 0)]

CARRIER = (922.4, 690.0)
HANDLE = (912.0, 94.0)


def _section(y, foot, top, half):
    a, b = BEND
    e = mm(0.9)
    side = [(half - a, foot), (half, foot + b), (half, top - e), (half - e, top)]
    return [(x, y, z) for x, z in side + [(-x, z) for x, z in reversed(side)]]


def _receiver(bm):
    half = frame.RECEIVER
    mesh.loft(bm, [_section(Y(c), Z(foot), Z(top), half) for c, foot, top in BODY])
    mesh.slab(bm, pts(TRUNNION), -mm(15.4), mm(15.4), mm(0.9), steps=1)
    mesh.slab(bm, pts(CORE), -mm(8.6), mm(8.6), mm(0.6), steps=1)
    side_slab(bm, -1, pts(STIFFENER), half - mm(1), half + mm(1.25), mm(0.6), steps=1)
    # the lug at the back that the cover's end sits against
    mesh.slab(bm, pts([(467.8, 122, 0), (467.8, 101.6, 1.2), (473.4, 101.2, 1.2), (475.4, 122, 0)]), -mm(8), mm(8), mm(0.8), steps=1)


def _receiver_cuts(bm):
    half, mag = frame.RECEIVER, MAG_AT[1]
    mesh.box(bm, (-frame.CHANNEL, Y(926.6), Z(SHELF)), (frame.CHANNEL, Y(505), Z(60)))
    mesh.box(bm, (-frame.WELL, Y(918), Z(FLOOR)), (frame.WELL, Y(507), Z(SHELF - 4)))
    mesh.box(bm, (-frame.WELL, mag - mm(68.4), Z(230)), (frame.WELL, mag + mm(7.4), Z(FLOOR - 5)))
    mesh.box(bm, (-mm(4.2), Y(654), Z(230)), (mm(4.2), Y(606), Z(FLOOR - 5)))
    side_slab(bm, -1, pts(LATCH), half - mm(3.2), half + mm(4), segs=5)
    across(bm, P(*LATCH_HOLE), mm(4.1), -mm(9), -mm(16), 12)
    for s in (1, -1):
        mesh.flared_cut(bm, pts(DIMPLE), s * (half - mm(1.7)), s * half, mm(1.2), steps=1, segs=4)


def _rivets(bm):
    half = frame.RECEIVER
    for s, places in ((-1, RIVETS), (1, LEFT_RIVETS)):
        for at in places:
            stud(bm, s, half, P(*at), RIVET, mm(1.25), 10)
        stud(bm, s, mm(15.4), P(*TRUNNION_RIVET), mm(3.4), mm(1.25), 10)


def _pins(bm):
    for s, places in ((-1, PINS), (1, LEFT_PINS)):
        for at in places:
            stud(bm, s, frame.RECEIVER, P(*at), PIN, mm(1.05), 10)


def _latch(bm):
    inner = [(472.2, 138.4, 0.8), (510.8, 137.4, 4.2), (510.8, 154.6, 4.2), (473.2, 156.2, 0.8)]
    side_slab(bm, -1, pts(inner), mm(13), frame.RECEIVER - mm(1.2), mm(0.4), segs=5)


def _latch_cuts(bm):
    across(bm, P(*LATCH_HOLE), mm(2.8), -mm(12), -mm(22), 14)


def _rail(bm):
    """The rail on its riveted plate, with the notch the sight's clamp locks in."""
    c0, c1, row = RAIL
    half = frame.RECEIVER
    side_slab(bm, 1, pts([(c0 - 4, row - 12, 2), (c1 + 4, row - 12, 2), (c1 + 4, row + 12, 2), (c0 - 4, row + 12, 2)]),
              half - mm(0.6), half + mm(1.3), mm(0.4))
    pso1.rail(bm, half, Y(c1), Y(c0), Z(row))


def _rail_cuts(bm):
    c0, c1, row = RAIL
    x0, x1 = frame.RECEIVER + mm(3.6), frame.RECEIVER + mm(9)
    side_slab(bm, 1, pts([(676, row - 30, 0), (676, row - 6, 1), (692, row - 6, 1), (692, row - 30, 0)]), x0, x1)
    for c in (c0 + 22, (c0 + 676) / 2 + 6, c1 - 30):
        across(bm, P(c, row), mm(3.2), x0, x1, 12)


def _rail_rivets(bm):
    c0, c1, row = RAIL
    for c in (c0 + 22, (c0 + 676) / 2 + 6, c1 - 30):
        across(bm, P(c, row), mm(2.4), frame.RECEIVER + mm(2.6), frame.RECEIVER + mm(4.8), 10, mm(0.5))


def _cover(bm):
    COVER.build(bm)
    side_slab(bm, -1, pts(PANEL_RIGHT), *PANEL_X, mm(0.5), segs=2)
    side_slab(bm, 1, pts(PANEL_LEFT), *PANEL_X, mm(0.5), segs=2)


def _cover_cuts(bm):
    COVER.hollow(bm)
    side_slab(bm, -1, pts(PORT), mm(3), mm(30), segs=5)


def _catch(bm):
    ak_cover.catch(bm, P(*CATCH))
    mesh.slab(bm, pts(CATCH_STOP), -mm(3.4), mm(3.4), mm(0.4), steps=1)


def _carrier(bm):
    controls.carrier(bm, Y(CARRIER[0]), Y(CARRIER[1]), BORE_Z, P(*HANDLE), back=(mm(9.8), mm(25.6)), low=mm(0.6),
                     shoulder=mm(14.0))


def _carrier_cuts(bm):
    # the breech stands in its front end
    turned(bm, [(Y(CARRIER[0] + 4), mm(10.7)), (Y(CARRIER[0] - 14), mm(10.7))], BORE_Z, 16)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.35, angle=50, merge=mm(0.1), segments=1, cut=_receiver_cuts)
    crease(made("Rivets", _rivets, shading.PINS, 0.2, angle=179, segments=1), 40)
    crease(made("Pins", _pins, shading.BRIGHT, 0.2, angle=179, segments=1), 40)
    made("StockLatch", _latch, shading.LATCH, 0.2, angle=179, sharp=40, segments=1, cut=_latch_cuts)
    made("SightRail", _rail, steel, 0.25, angle=179, sharp=30, segments=1, cut=_rail_cuts)
    crease(made("SightRailRivets", _rail_rivets, shading.PINS, 0.2, angle=179, segments=1), 40)
    made("TopCover", _cover, shading.COVER, 0.25, angle=60, segments=1, cut=_cover_cuts, merge=mm(0.12))
    made("CoverCatch", _catch, shading.PINS, 0.2, segments=1)
    crease(made("BoltCarrier", _carrier, shading.BLUED, 0.3, (0.0, Y(CARRIER[0]), BORE_Z), segments=1,
                cut=_carrier_cuts), 45)
