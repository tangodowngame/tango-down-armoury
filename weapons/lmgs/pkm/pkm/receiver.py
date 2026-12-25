"""The stamped receiver and what is riveted to it, the trigger's housing, the feed tray, the ejection
port's cover, the charging handle and the bolt carrier behind it, and the gas tube in front."""
from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.ak import controls as ak
from weapon_kit.belt_fed import feed
from weapon_kit.shapes import across, crease, side_slab, stud, turned

from . import frame, shading
from .frame import BODY, BORE_Z, GAS_Z, HOUSING, K, B, L, TRIGGER_BOX, WALL, b, k, left, line, made, mm
from .shapes import along, block, hole, rod_barrels

# the plate riveted over the charging handle's slot, scalloped round its rivets
EARS = (512.5, 588.0, 678.0)
PLATE = [(496, 104.5, 5), (521, 104.5, 3), (528, 114, 2), (574, 114, 2), (580, 104.5, 3), (596, 104.5, 3), (602, 114, 2),
         (664, 114, 2), (670, 104.5, 3), (686, 104.5, 3), (692, 114, 2), (746, 114, 3), (746, 152.5, 3), (688, 152.5, 2),
         (682, 161, 3), (666, 161, 3), (660, 152.5, 2), (602, 152.5, 2), (596, 161, 3), (580, 161, 3), (574, 152.5, 2),
         (527, 152.5, 2), (520, 161, 3), (496, 161, 5)]
SLOT = (501.0, 740.0, 128.6, 136.6)
PORT = (437.0, 489.0, 131.0, 146.0)
PORT_COVER = [(430, 129.2, 1), (496.5, 129.2, 1), (496.5, 148.4, 5), (430, 148.4, 5)]
PORT_PANEL = [(434, 132.2, 3), (492.5, 132.2, 3), (492.5, 145.8, 3), (434, 145.8, 3)]
PORT_ROD = (BODY + mm(1.9), L.Z(126.6))
RIVETS = [(466.8, 101), (482.5, 104.5), (466.8, 123.5), (482.5, 141.5)]
RIGHT_RIVETS = [(652, 101), (697, 101)]
LEFT_RIVETS = [(351, 123), (351, 143), (400, 124), (412, 124), (505, 142)]
TUBE = (1043.5, 143.5)
GUARD = [(273, 122, 0), (274, 129, 6), (279, 140.5, 9), (289, 146.6, 8), (311, 141.6, 7), (317.4, 133, 5), (317.4, 118, 0)]


def _receiver(bm):
    mesh.slab(bm, k([(445, 96, 0), (987.2, 96, 0), (987.2, 168.4, 2), (445, 168.4, 2)]), -BODY, BODY, mm(2.2), steps=2)
    # the round head the barrel seats in
    turned(bm, line(K, [(985.8, 13.6), (984.2, 14.8), (929, 14.8)]), BORE_Z, 28)
    for s in (1, -1):
        block(bm, K, 930, 985.6, 88, 100, s * mm(8), s * mm(17.4), mm(1.2))
        # ears for the feed cover's hinge
        side_slab(bm, s, k([(899, 100, 0), (901, 62, 6), (906, 53, 5), (917, 53, 5), (924, 66, 6), (938, 86, 6), (946, 100, 0)]),
                  mm(20.0), mm(22.2), mm(0.6))
        side_slab(bm, s, k([(895, 97, 0), (950, 97, 0), (950, 104, 1), (895, 104, 1)]), mm(17), mm(20.4), mm(0.6))
        # the long fold along the foot of each side
        side_slab(bm, s, k([(448, 162.6, 0.6), (985, 162.6, 0.6), (985, 166.6, 0.4), (448, 166.6, 0.4)]), mm(18), mm(20.1),
                  mm(0.6))
    side_slab(bm, -1, k(PLATE), mm(18), mm(20.4), mm(0.8))
    for r0, r1 in ((123.6, 127.6), (137.6, 141.6)):
        side_slab(bm, -1, k([(497, r0, 1.2), (743, r0, 1.2), (743, r1, 1.2), (497, r1, 1.2)]), mm(18), mm(21.7), mm(0.9))
    # the tube under the barrel, with the bush a tripod holds it by
    shell = [(983, 122.4, 0), (1046, 122.4, 1.5), (1053, 125.8, 2), (1137, 125.8, 3), (1156, 131.6, 4), (1160, 146, 3),
             (1149, 163.6, 4), (983, 163.6, 0)]
    mesh.slab(bm, k(shell), -HOUSING, HOUSING, mm(3.0), steps=2)
    for s in (1, -1):
        across(bm, K.P(*TUBE), mm(6.4), s * mm(9), s * mm(18.6), 20, mm(0.7))
        block(bm, K, 1015, 1052, 131, 136, s * mm(12), s * mm(15.6), mm(0.6))


def _receiver_cuts(bm):
    hole(bm, K, 470, 868, 80, 148, -WALL, WALL)
    mesh.cylinder(bm, (0, K.Y(850), BORE_Z), (0, K.Y(1010), BORE_Z), mm(12.4), 28)
    hole(bm, K, *SLOT, -mm(30), -mm(10))
    hole(bm, L, *PORT, mm(10), mm(30))
    # the oval pressed into the left side
    oval = left([(362, 121.4, 6.4), (393, 121.4, 6.4), (393, 130.8, 6.4), (362, 130.8, 6.4)])
    mesh.slab(bm, oval, BODY - mm(1.3), BODY + mm(4), 0.0, segs=4)
    for s in (1, -1):
        across(bm, K.P(*TUBE), mm(4.2), s * mm(10.5), s * mm(25), 18)


def _rivets(bm):
    for s in (1, -1):
        for p in RIVETS:
            stud(bm, s, BODY, K.P(*p), mm(2.9), mm(1.5), 8)
        stud(bm, s, mm(22.2), frame.HINGE, mm(3.4), mm(1.7), 12)
    for p in RIGHT_RIVETS:
        stud(bm, -1, BODY, K.P(*p), mm(2.7), mm(1.4), 8)
    for c in EARS:
        stud(bm, -1, mm(20.4), K.P(c, 111.0), mm(2.3), mm(1.2), 8)
        stud(bm, -1, mm(20.4), K.P(c, 154.6), mm(2.3), mm(1.2), 8)
    for p, r in (((965.5, 102), 1.9), ((855, 103), 2.1), ((890, 148.5), 2.1)):
        stud(bm, -1, BODY, K.P(*p), mm(r), mm(1.2), 8)
    for p in ((940, 149), (967, 149.5)):
        stud(bm, -1, BODY, K.P(*p), mm(4.4), mm(1.1), 12)
    for p in LEFT_RIVETS:
        stud(bm, 1, BODY, L.P(*p), mm(2.7), mm(1.4), 8)
    for c in (692, 741, 757, 926, 946):
        for x in (-mm(9), mm(9)):
            mesh.lathe(bm, [(-mm(1), mm(2.9)), (mm(1.2), mm(2.9)), (mm(2.0), mm(1.9))], (x, K.Y(c), K.Z(168.4)), (0, 0, -1), 8)
    along(bm, L, 423, 504, *PORT_ROD, mm(1.2), 8)
    for c in (422.5, 504.5):
        block(bm, L, c - 1.6, c + 1.6, 125, 128.4, BODY - mm(1), BODY + mm(3.2), mm(0.4))


def _port_cover(bm):
    side_slab(bm, 1, left(PORT_COVER), BODY + mm(0.3), BODY + mm(1.8), mm(0.5))
    side_slab(bm, 1, left(PORT_PANEL), BODY + mm(1.5), BODY + mm(3.0), mm(0.9))
    rod_barrels(bm, L, ((431, 449), (450, 476), (477, 495)), *PORT_ROD, mm(1.9))


def _trigger_box(bm):
    mesh.slab(bm, b([(273.5, 111.6, 0), (318.4, 111.6, 0), (318.4, 123.8, 1), (274.5, 123.8, 1)]), -TRIGGER_BOX, TRIGGER_BOX,
              mm(1.0), steps=1)
    mesh.slab(bm, b([(317, 111.8, 0), (324.4, 111.8, 0), (324.4, 119, 1), (322.8, 123.4, 1), (317, 123.4, 0)]), -mm(8.2),
              mm(8.2), mm(0.8), steps=1)
    ak.guard(bm, b(GUARD), half=mm(6.4), thick=mm(1.9))
    # the catch in front of the guard that lets the tripod's rear mount go
    mesh.slab(bm, b([(316.6, 131.6, 0), (322, 133, 1), (324.6, 131.6, 0.8), (324.6, 135.6, 0.8), (317, 135.8, 1)]), -mm(5),
              mm(5), mm(0.5), steps=1)
    for s in (1, -1):
        stud(bm, s, TRIGGER_BOX, frame.TRIGGER, mm(2.2), mm(1.0), 10)
        stud(bm, s, TRIGGER_BOX, B.P(313, 118), mm(2.0), mm(1.0), 10)


def _trigger_box_cuts(bm):
    hole(bm, B, 274.4, 300, 110.4, 128, -mm(4.6), mm(4.6))


def _bracket(bm):
    """The bracket the box hangs from."""
    tray = [(371, 112.6, 0), (381, 116.4, 2), (385, 119.4, 1), (414, 119.4, 1), (418, 116.4, 2), (427, 112.6, 0)]
    mesh.slab(bm, b(tray), -mm(15), mm(15), mm(0.6), steps=1)
    mesh.slab(bm, b([(377.5, 118.7, 0.3), (421.0, 118.7, 0.3), (421.0, 120.4, 0.6), (377.5, 120.4, 0.6)]), -mm(18.2),
              mm(18.2), mm(0.5), steps=1)


def _safety(bm):
    """The safety on the left of the trigger's housing, turned forward to fire."""
    y, z = frame.SAFETY
    x = TRIGGER_BOX
    mesh.lathe(bm, [(-mm(1), mm(5.4)), (mm(2.6), mm(5.4)), (mm(3.6), mm(4.6)), (mm(3.9), mm(2.4))], (x, y, z), (1, 0, 0), 14)
    arm = [(y + mm(2.8), z + mm(4.4), mm(3)), (y - mm(6), z + mm(3.4), mm(2)), (y - mm(15), z + mm(1.8), mm(1.5)),
           (y - mm(15), z - mm(2.6), mm(1.5)), (y - mm(4), z - mm(4.8), mm(3)), (y + mm(2.8), z - mm(4.4), mm(3))]
    side_slab(bm, 1, arm, x + mm(0.4), x + mm(2.5), mm(0.4))
    tab = [(y - mm(9.4), z + mm(3.6), mm(1)), (y - mm(16.4), z + mm(2.6), mm(1)), (y - mm(16.4), z - mm(3.4), mm(1)),
           (y - mm(9.4), z - mm(4.2), mm(1))]
    side_slab(bm, 1, tab, x + mm(1.8), x + mm(6.8), mm(0.9))


def _handle(bm):
    """The charging handle: a slide in the slot and the pressed lever folded out from it."""
    side_slab(bm, -1, k([(704, 129.4, 1), (739, 129.4, 1), (739, 135.8, 1), (704, 135.8, 1)]), mm(12), mm(22.6), mm(0.5))
    y, z = K.P(727, 131.4)
    # x, how far forward, half its breadth, half its height
    arm = ((-22.3, 0.0, 8.0, 4.4), (-25.0, 0.0, 8.0, 4.4), (-34, 1.6, 6.6, 4.0), (-46, 4.2, 5.4, 3.5), (-58, 7.0, 4.8, 3.2),
           (-61.6, 7.8, 4.4, 2.9), (-63.0, 8.2, 3.0, 1.8))
    rings = []
    for x, ahead, u, v in arm:
        loop = mesh.fillet([(-u, -v), (u, -v), (u, v), (-u, v)], min(u, v) * 0.7, 3)
        rings.append([(mm(x), y - mm(ahead) + mm(p), z + mm(q)) for p, q in loop])
    mesh.loft(bm, rings)


def _handle_cuts(bm):
    """The hollow of the pressing, open below."""
    y, z = K.P(727, 131.4)
    rings = []
    for x, ahead, u in ((-28, 0.8, 5.0), (-58, 7.0, 2.9)):
        rings.append([(mm(x), y - mm(ahead) + mm(p), z + mm(q)) for p, q in ((-u, -7), (u, -7), (u, 0.6), (-u, 0.6))])
    mesh.loft(bm, rings)


def _carrier(bm):
    mesh.slab(bm, k([(668, 104, 2), (742, 104, 2), (748, 112, 2), (748, 143, 1), (668, 143, 1)]), -mm(11.6), mm(11.6), mm(1.4),
              steps=1)
    turned(bm, line(K, [(844, 6.0), (842, 6.8), (740, 6.8)]), BORE_Z - mm(4), 18)


def _spring(bm):
    """The recoil spring behind the carrier."""
    z = K.Z(121)
    y, turns = K.Y(666), 10
    step = (K.Y(474) - y) / turns
    profile = [(y, mm(3.6))]
    for i in range(turns):
        profile += [(y + step * (i + 0.5), mm(5.2)), (y + step * (i + 1), mm(3.6))]
    turned(bm, profile, z, 6)


def _tray(bm):
    mirror = Matrix.Diagonal((-1, 1, 1, 1))
    y0, y1 = K.Y(881), K.Y(757)
    with mesh.transformed(bm, mirror):
        feed.tray(bm, y0, y1, frame.TRAY_Z, -mm(14.0), -frame.LIP_X, frame.LIP_R, mm(1.8), turn=62.0)
        feed.tray_guides(bm, mm(8), mm(26), frame.TRAY_Z, mm(1.0), [frame.HEAD_Y - mm(d) for d in (10, 58)])
    for c, foot in ((760.5, 93), (877.5, 81.6)):
        block(bm, K, c - 3, c + 3, 76, foot, -mm(14.0), mm(14.0), mm(0.6))


def _tray_cuts(bm):
    """The opening the round is drawn down through."""
    y0, y1 = K.Y(872), K.Y(767)
    z = frame.TRAY_Z
    ring = mesh.fillet([(-mm(6.6), y0), (mm(6.6), y0), (mm(6.6), y1), (-mm(6.6), y1)], mm(2), 2)
    mesh.loft(bm, [[(x, y, h) for x, y in ring] for h in (z - mm(8), z + mm(4))])


def _gas_tube(bm):
    """The tube round the piston. Its front sleeve is where the bipod would turn; here it is a plain ring."""
    turned(bm, line(B, [(668.4, 7.7), (668.4, 9.4), (667.4, 10.2), (657, 10.2), (656, 9.4), (653.4, 9.4), (652.4, 10.8),
                        (633.6, 10.8), (632.6, 9.6), (630, 9.6), (629, 10.8), (626, 10.8), (624.6, 9.6), (624.2, 8.2),
                        (556, 8.2), (552, 10.4), (545, 10.8), (545, 5.0), (640, 5.0), (640, 7.7)]), GAS_Z, 20, closed=True)


def build():
    steel, blued = shading.STEEL, shading.BLUED
    made("Receiver", _receiver, steel, 0.4, segments=1, cut=_receiver_cuts, merge=mm(0.12), sharp=38.0)
    crease(made("Rivets", _rivets, shading.WORN, 0.2, angle=179.0, segments=1), 40)
    crease(made("EjectionCover", _port_cover, steel, 0.2, (PORT_ROD[0], K.Y(722), PORT_ROD[1]), 179.0, segments=1), 38)
    made("TriggerHousing", _trigger_box, steel, 0.3, segments=1, cut=_trigger_box_cuts, sharp=38.0)
    crease(made("Trigger", lambda bm: ak.trigger(bm, frame.TRIGGER), blued, 0.25, (0.0, *frame.TRIGGER), 179.0, segments=1), 50)
    crease(made("Safety", _safety, blued, 0.2, (TRIGGER_BOX, *frame.SAFETY), 179.0, segments=1), 38)
    crease(made("BoxBracket", _bracket, steel, 0.2, angle=179.0, segments=1), 38)
    made("ChargingHandle", _handle, blued, 0.3, (frame.HANDLE_X, *K.P(727, 131.4)), segments=1, cut=_handle_cuts, sharp=38.0)
    crease(made("BoltCarrier", _carrier, shading.CARRIER, 0.3, (0.0, *K.P(727, 131.4)), 179.0, segments=1), 38)
    crease(made("RecoilSpring", _spring, shading.CARRIER, 0.2, angle=179.0, segments=1), 80)
    made("FeedTray", _tray, steel, 0.25, segments=1, cut=_tray_cuts, sharp=38.0)
    crease(made("GasTube", _gas_tube, blued, 0.2, (0.0, B.Y(600), GAS_Z), 179.0, segments=1), 32)
