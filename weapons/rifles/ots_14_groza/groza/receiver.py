"""The stamped receiver behind the grip, its top cover with the pressed bands, and the bolt carrier."""
from weapon_kit import mesh
from weapon_kit.ak import controls
from weapon_kit.ak import cover as ak_cover
from weapon_kit.shapes import across, crease, side_slab, stud, turned

from . import frame, shading
from .frame import MAG_AT, P, Y, Z, made, mm, pts

# column at the foot and at the roof, foot row, roof row
BODY = [(185, 177, 519.5, 390.5), (560, 560, 509.5, 391), (999, 999, 497.5, 392)]
BEND = (mm(1.7), mm(3.0))
SHELF, FLOOR = 411.0, 447.0
DIMPLE = [(684, 452, 5.5), (762, 452, 5.5), (762, 487, 5.5), (684, 487, 5.5)]
DIMPLE_FLOOR = [(700, 460.5, 2.4), (758, 460.5, 2.4), (758, 478, 2.4), (700, 478, 2.4)]
STIFFENER = [(339, 455, 1), (388, 455, 1), (388, 470, 2.4), (379, 480, 2.6), (349, 480, 2.6), (339, 470, 2.4)]
LATCH_SLOT = [(190, 438, 0.6), (232, 433, 4), (249, 436, 4), (249, 462, 4), (232, 468, 4), (191, 472, 0.6)]
LATCH = P(234, 450)
RIVETS = ((219, 405), (235, 493.5), (316, 450), (801, 471), (903, 413), (963, 413))
PINS = ((430, 498), (552, 478), (608, 453))
RIVET, PIN = mm(3.3), mm(2.7)
FLOOR_PLATE = [(366, 505, 0), (480, 505, 0), (480, 521, 1), (468, 527, 1), (366, 527, 1)]

# the AK's cover with its foot let 1.3 mm into the receiver, which closes the seam
PROFILE = (*ak_cover.SMOOTH[:-1], (34.6, 16.0))
COVER = ak_cover.Cover(Z(287), Y(938), P(283, 287), Y(192), PROFILE, 0.92)
BANDS = ((421, 437), (630, 648))
RIB = [(240, 355, 1.4), (398, 354, 2.8), (405, 361, 2.8), (398, 376, 2.8), (222, 378, 1.4)]
RIB_X = (mm(16.4), mm(18.7))
PORT = [(592, 398, 0), (592, 353.5, 0.6), (668, 351, 3), (686, 322, 9), (712, 306.5, 9), (945, 306.5, 0), (945, 398, 0)]
CATCH_AT = (213, 336)

CARRIER_Z = Z(401)  # what the carrier's flat side and round back stand from
CARRIER = (934.0, 556.0)
HANDLE = (896.0, 364.0)


def _section(cols, foot, top, half):
    a, b = BEND
    e = mm(0.9)
    y0, y1, z0, z1 = Y(cols[0]), Y(cols[1]), Z(foot), Z(top)

    def y(z):
        return y0 + (y1 - y0) * (z - z0) / (z1 - z0)
    side = [(half - a, z0), (half, z0 + b), (half, z1 - e), (half - e, z1)]
    return [(x, y(z), z) for x, z in side + [(-x, z) for x, z in reversed(side)]]


def _receiver(bm):
    half = frame.RECEIVER
    mesh.loft(bm, [_section((a, b), foot, top, half) for a, b, foot, top in BODY])
    side_slab(bm, -1, pts(STIFFENER), half - mm(1), half + mm(1.2), mm(0.6), steps=1)
    mesh.slab(bm, pts(FLOOR_PLATE), -mm(9), mm(9), mm(0.8), steps=1)


def _receiver_cuts(bm):
    half = frame.RECEIVER
    mesh.box(bm, (-frame.CHANNEL, Y(938), Z(SHELF)), (frame.CHANNEL, Y(212), Z(300)))
    mesh.box(bm, (-frame.WELL, Y(928), Z(FLOOR)), (frame.WELL, Y(300), Z(SHELF - 4)))
    mesh.box(bm, (-frame.WELL, MAG_AT[1] - mm(66.6), Z(540)), (frame.WELL, MAG_AT[1] + mm(2.6), Z(FLOOR - 5)))
    for s in (1, -1):
        mesh.flared_cut(bm, pts(DIMPLE), s * (half - mm(1.9)), s * half, mm(1.4), steps=1, segs=4)
        side_slab(bm, s, pts(LATCH_SLOT), half - mm(2.4), half + mm(2))


def _rivets(bm):
    for s in (1, -1):
        for at in RIVETS:
            stud(bm, s, frame.RECEIVER, P(*at), RIVET, mm(1.3), 12)


def _pins(bm):
    for s in (1, -1):
        for at in PINS:
            stud(bm, s, frame.RECEIVER, P(*at), PIN, mm(1.05), 12)
        side_slab(bm, s, pts(DIMPLE_FLOOR), frame.RECEIVER - mm(2.4), frame.RECEIVER - mm(0.7), mm(0.4))


def _latch(bm):
    """The bright rear block behind the slot, with the button that holds the cover's spring."""
    half = frame.RECEIVER
    mesh.slab(bm, pts([(196, 443, 0), (241, 441, 2), (241, 459, 2), (196, 464, 0)]), -half + mm(1.2), half - mm(1.2), mm(0.4), steps=1)


def _latch_cuts(bm):
    for s in (1, -1):
        across(bm, LATCH, mm(2.9), s * mm(13), s * mm(20), 14)


def _cover(bm):
    COVER.build(bm)
    side_slab(bm, -1, pts(RIB), *RIB_X, mm(0.6), segs=2)
    side_slab(bm, 1, pts([(c, r, k) if c < 300 else (c + 300, r, k) for c, r, k in RIB]), *RIB_X, mm(0.6), segs=2)
    over = [p for p in PROFILE if p[0] < 12]
    for c0, c1 in BANDS:
        rings = []
        for col, grow in ((c0 - 1.5, 0.4), (c0 + 3, -1.15), (c1 - 3, -1.15), (c1 + 1.5, 0.4)):
            rings.append([(x, Y(col), z) for x, z in ak_cover._ring(over, COVER.crown, mm(grow))])
        mesh.loft(bm, rings)


def _cover_cuts(bm):
    COVER.hollow(bm)
    side_slab(bm, -1, pts(PORT), mm(3), mm(30), segs=5)


def _carrier(bm):
    controls.carrier(bm, Y(CARRIER[0]), Y(CARRIER[1]), CARRIER_Z, P(*HANDLE), back=(mm(9.4), mm(26.6)), low=mm(4.8), shoulder=mm(16.0))


def _carrier_cuts(bm):
    turned(bm, [(Y(CARRIER[0] + 4), mm(7)), (Y(CARRIER[0] - 20), mm(7))], CARRIER_Z + mm(14), 14)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.35, angle=50, merge=mm(0.1), segments=1, cut=_receiver_cuts)
    crease(made("Rivets", _rivets, shading.RIVETS, 0.2, angle=179, segments=1), 40)
    crease(made("Pins", _pins, steel, 0.2, angle=179, segments=1), 40)
    made("RearBlock", _latch, shading.BARE, 0.2, angle=179, sharp=40, segments=1, cut=_latch_cuts)
    made("TopCover", _cover, shading.COVER, 0.25, angle=60, segments=1, cut=_cover_cuts, merge=mm(0.12))
    made("CoverCatch", lambda bm: ak_cover.catch(bm, P(*CATCH_AT)), shading.RIVETS, 0.2, segments=1)
    crease(made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, Y(CARRIER[0]), CARRIER_Z), segments=1, cut=_carrier_cuts), 45)
