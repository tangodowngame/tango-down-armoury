"""The stamped receiver with the swell over its heavier front trunnion, the smooth top cover and the
bright bolt carrier."""
from weapon_kit import mesh
from weapon_kit.ak import controls
from weapon_kit.ak import cover as ak_cover
from weapon_kit.shapes import crease, side_slab, stud, turned

from . import frame, shading
from .frame import BORE_Z, MAG_AT, P, Y, Z, made, mm, pts

# column, floor row, roof row, from the rear
BODY = [(241.5, 130.9, 93.4), (300, 130.3, 93.4), (330, 129.4, 93.4), (400, 127.4, 93.4), (498, 126.0, 93.4)]
BEND = (mm(1.7), mm(3.0))
TRUNNION = [(498.4, 95, 0), (498.4, 80, 1.2), (496, 78.4, 1.2), (483.4, 78.4, 1.2), (481.6, 80, 1.2), (481.6, 95, 0)]
BULGE = [(499.4, 95.0, 0), (426, 95.0, 2.5), (422.6, 98.2, 2), (422.6, 102.6, 2), (426, 105.4, 2.5), (499.4, 105.4, 0)]
FLOOR, SHELF = 116.0, 101.0
DIMPLE = [(405.5, 110, 5.2), (426, 110, 5.2), (426, 121, 5.2), (405.5, 121, 5.2)]
RIVETS = ((246.8, 98.2, 2.6), (255.6, 95.4, 3.4), (287, 104.2, 2.6), (292.4, 123.2, 2.6), (438.5, 115.2, 2.6),
          (486, 111.2, 2.8))
BULGE_RIVET = (470, 99.8, 2.4)
TRUNNION_RIVET = (488.5, 87.2, 2.9)
PINS = ((323.3, 124.9, 3.2), (379, 110, 3.4))

SECTION = (*ak_cover.SMOOTH[:-1], (31.4, 16.0))
COVER = ak_cover.Cover(Z(61.7), Y(465), P(269.8, 61.7), Y(243.6), SECTION)
# the port and the slot behind it that the handle runs back in, which the selector closes
PORT = [(315, 99.3, 0), (315, 96.3, 0), (328.6, 83.3, 2), (394.6, 83.3, 0), (397.6, 76.4, 3), (402.8, 69.2, 5),
        (472, 69.2, 0), (472, 99.3, 0)]

CARRIER = (478.0, 353.0)
HANDLE = (475.2, 85.5)


def _section(y, foot, top, half):
    a, b = BEND
    e = mm(0.9)
    side = [(half - a, foot), (half, foot + b), (half, top - e), (half - e, top)]
    return [(x, y, z) for x, z in side + [(-x, z) for x, z in reversed(side)]]


def _receiver(bm):
    half = frame.RECEIVER
    mesh.loft(bm, [_section(Y(c), Z(foot), Z(top), half) for c, foot, top in BODY])
    mesh.slab(bm, pts(TRUNNION), -mm(15.4), mm(15.4), mm(0.9), steps=1)
    for s in (1, -1):
        side_slab(bm, s, pts(BULGE), mm(16.9), frame.BULGE, mm(1.7), steps=1)
    # the lug at the back that the cover's end sits against
    mesh.slab(bm, pts([(239.6, 97, 0), (239.8, 88.4, 1.4), (244.2, 88, 1.4), (245, 97, 0)]), -mm(8), mm(8), mm(0.8), steps=1)


def _receiver_cuts(bm):
    half, mag = frame.RECEIVER, MAG_AT[1]
    front, back = mag - mm(67.6), mag + mm(7.4)  # with room for the magazine's back lug
    mesh.box(bm, (-frame.CHANNEL, Y(479), Z(SHELF)), (frame.CHANNEL, Y(252), Z(60)))
    mesh.box(bm, (-frame.WELL, Y(476.6), Z(FLOOR)), (frame.WELL, Y(253), Z(SHELF - 2.5)))
    mesh.box(bm, (-frame.WELL, front, Z(160)), (frame.WELL, back, Z(FLOOR - 3)))
    mesh.box(bm, (-mm(4.2), Y(335.5), Z(160)), (mm(4.2), Y(311), Z(FLOOR - 3)))
    for s in (1, -1):
        mesh.flared_cut(bm, pts(DIMPLE), s * (half - mm(1.7)), s * half, mm(1.2), steps=1, segs=4)


def _rivets(bm):
    half = frame.RECEIVER
    for s in (1, -1):
        for c, r, size in RIVETS:
            stud(bm, s, half, P(c, r), mm(size), mm(1.25), 9)
        stud(bm, s, frame.BULGE, P(*BULGE_RIVET[:2]), mm(BULGE_RIVET[2]), mm(1.25), 9)
        stud(bm, s, mm(15.4), P(*TRUNNION_RIVET[:2]), mm(TRUNNION_RIVET[2]), mm(1.25), 9)
        for c, r, size in PINS:
            stud(bm, s, half, P(c, r), mm(size), mm(1.05), 11)


def _cover_cuts(bm):
    COVER.hollow(bm)
    side_slab(bm, -1, pts(PORT), mm(3), mm(30), segs=4)


def _catch(bm):
    """The recoil spring's button, and the cross latch that holds the cover on under a rifle grenade."""
    ak_cover.catch(bm, P(244.4, 78.4))
    mesh.slab(bm, pts([(251, 76, 0.6), (251, 72.6, 1), (258.2, 72.6, 1), (258.2, 76, 0.6)]), -mm(8.4), mm(8.4), mm(0.6), steps=1)


def _carrier(bm):
    controls.carrier(bm, Y(CARRIER[0]), Y(CARRIER[1]), BORE_Z, P(*HANDLE))


def _carrier_cuts(bm):
    # the groove along its shoulder that the receiver's rail runs in
    y0, y1 = Y(485), Y(325)
    mesh.box(bm, (-mm(20), y0, BORE_Z + mm(9.6)), (-mm(12.9), y1, BORE_Z + mm(10.8)))
    # the breech stands in its front end
    turned(bm, [(y0, mm(10.7)), (Y(463), mm(10.7))], BORE_Z, 18)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.35, angle=50, merge=mm(0.1), segments=1, cut=_receiver_cuts)
    crease(made("Rivets", _rivets, shading.PINS, 0.2, angle=179, segments=1), 40)
    made("TopCover", COVER.build, steel, 0.25, angle=60, segments=1, cut=_cover_cuts, merge=mm(0.15))
    made("CoverCatch", _catch, steel, 0.2, segments=1)
    crease(made("BoltCarrier", _carrier, shading.BRIGHT, 0.3, (0.0, Y(CARRIER[0]), BORE_Z), segments=1,
                cut=_carrier_cuts), 45)
