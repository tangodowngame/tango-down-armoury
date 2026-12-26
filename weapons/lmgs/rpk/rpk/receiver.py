"""The stamped receiver with the swell over its heavier front trunnion, the smooth top cover and the
bolt carrier."""
from weapon_kit import mesh
from weapon_kit.ak import controls
from weapon_kit.ak import cover as ak_cover
from weapon_kit.shapes import crease, side_slab, stud, turned

from . import frame, shading
from .frame import BORE_Z, MAG_AT, P, REAR, SELECTOR, Y, Z, made, mm, pts

# column, floor row, roof row, from the rear
BODY = [(REAR, 147.6, 80), (1210, 143.6, 80), (1120, 140.8, 80), (1085, 138.6, 80), (929.5, 131.8, 80), (929.1, 131.8, 74),
        (896.4, 130.2, 74)]
BEND = (mm(1.7), mm(3.0))
TRUNNION = [(896.4, 84, 0), (896.4, 57.5, 0.8), (923, 50, 1), (927.4, 50, 0.6), (927.4, 84, 0)]
BULGE = [(895, 76.4, 0), (1019, 76.4, 3.2), (1025.4, 82, 3), (1025.4, 97, 5), (1016, 102.4, 5), (895, 102.4, 0)]
FLOOR, SHELF = 113.6, 90.7
DIMPLE = [(1020, 111, 3), (1050, 111, 3), (1050, 121.4, 3), (1020, 121.4, 3)]
RIVETS = ((915, 110), (995, 117), (1300, 89), (1257, 109))
BULGE_RIVET = (944, 88.6)
TRUNNION_RIVET = (913.5, 65)
PINS = ((1094, 127.5), (1119, 122), (1186, 134))

COVER = ak_cover.Cover(Z(27.5), Y(932.5), P(1302, 52.5), Y(1323.5), (*ak_cover.SMOOTH[:-1], (34.0, 16.0)), 0.9)
# the port and the slot behind it that the handle runs back in, which the selector closes; mm from the selector
PORT = ((15.0, 4.8), (15.0, 7.9), (33.0, 25.2), (97.1, 25.2))

CARRIER = (942.0, 1140.0)
HANDLE = (P(939.5, 0)[0], BORE_Z + mm(14.5))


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
        side_slab(bm, s, pts(BULGE), mm(16.9), frame.BULGE, mm(1.9), steps=2)
    # the lug at the back that the cover's end sits against
    mesh.slab(bm, pts([(1329, 90, 0), (1328.6, 73.5, 1.2), (1321.6, 73, 1.2), (1320, 90, 0)]), -mm(8), mm(8), mm(0.8),
              steps=1)


def _receiver_cuts(bm):
    half, mag = frame.RECEIVER, MAG_AT[1]
    front, back = mag - mm(67.6), mag + mm(4.2)
    mesh.box(bm, (-frame.CHANNEL, Y(932), Z(SHELF)), (frame.CHANNEL, Y(1308), Z(40)))
    mesh.box(bm, (-frame.WELL, Y(933), Z(FLOOR)), (frame.WELL, Y(1307), Z(SHELF - 4)))
    mesh.box(bm, (-frame.WELL, front, Z(180)), (frame.WELL, back, Z(FLOOR - 5)))
    # room behind the well for the magazine's back lug
    mesh.box(bm, (-mm(12.6), back - mm(3), MAG_AT[2] + mm(14)), (mm(12.6), back + mm(3.4), Z(FLOOR - 22)))
    mesh.box(bm, (-mm(8.6), back - mm(3), Z(180)), (mm(8.6), back + mm(3.4), MAG_AT[2] + mm(15)))
    mesh.box(bm, (-mm(4.2), Y(1165), Z(180)), (mm(4.2), Y(1206), Z(FLOOR - 5)))
    for s in (1, -1):
        mesh.flared_cut(bm, pts(DIMPLE), s * (half - mm(1.7)), s * half, mm(1.2), steps=2, segs=4)


def _rivets(bm):
    half = frame.RECEIVER
    for s in (1, -1):
        for at in RIVETS:
            stud(bm, s, half, P(*at), mm(2.3), mm(1.25))
        stud(bm, s, frame.BULGE, P(*BULGE_RIVET), mm(2.3), mm(1.25))
        stud(bm, s, mm(15.4), P(*TRUNNION_RIVET), mm(3.0), mm(1.25))
        for at in PINS:
            stud(bm, s, half, P(*at), mm(3.7), mm(1.05), 14)


def _port():
    y, z = SELECTOR
    at = [(y + mm(-b), z + mm(up)) for b, up in PORT]
    front = Y(925)
    curve = [(1063, 54.6, 2), (1050, 42, 9), (1030, 37.4, 6)]
    return [(at[0][0] + mm(30), at[0][1], 0.0), (at[1][0] + mm(30), at[1][1], 0.0), (at[2][0] + mm(57.2), at[2][1], mm(2)),
            (Y(1066), at[2][1], 0.0), *pts(curve), (front, Z(37.4), 0.0), (front, at[0][1], 0.0)]


def _cover_cuts(bm):
    COVER.hollow(bm)
    side_slab(bm, -1, _port(), mm(3), mm(30), segs=4)


def _carrier(bm):
    controls.carrier(bm, Y(CARRIER[0]), Y(CARRIER[1]), BORE_Z, HANDLE)


def _carrier_cuts(bm):
    # the groove along its shoulder that the receiver's rail runs in
    y0, y1 = Y(925), Y(1190)
    mesh.box(bm, (-mm(20), y0, BORE_Z + mm(9.6)), (-mm(12.9), y1, BORE_Z + mm(10.8)))
    # the breech stands in its front end
    turned(bm, [(y0, mm(10.7)), (Y(967), mm(10.7))], BORE_Z, 24)


def build():
    steel = shading.STEEL
    made("Receiver", _receiver, steel, 0.35, angle=50, segments=1, cut=_receiver_cuts)
    crease(made("Rivets", _rivets, shading.CARRIER, 0.2, angle=179, segments=1), 40)
    made("TopCover", COVER.build, steel, 0.25, angle=60, segments=1, cut=_cover_cuts, merge=mm(0.15))
    made("CoverCatch", lambda bm: ak_cover.catch(bm, P(1322.5, 58)), steel, 0.2, segments=1)
    crease(made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, Y(CARRIER[0]), BORE_Z), segments=1,
                cut=_carrier_cuts), 45)
