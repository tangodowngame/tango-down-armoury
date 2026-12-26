"""The G3's pressed receiver on a longer front, with the feed housing welded under it where the
magazine would go; the end cap; and the bolt."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.hk_rifle import lower as group
from weapon_kit.hk_rifle import receiver as rifle
from weapon_kit.shapes import side_slab, stud, turned

from . import frame, shading, stock
from .frame import BORE_Z, FEED_HALF, G3, K, TUBE_Z, made, mm, pts

Y, Z = K.Y, K.Z
PRESS = rifle.Press(frame.SECTION, BORE_Z, G3.Z(118))
CHANNEL = (G3.Y(1300), G3.Y(1516), G3.Z(138.5), G3.Z(118.5), mm(3.4))
CLAWS = ((G3.Y(1200), G3.Y(1235)), (G3.Y(1338), G3.Y(1371)))
ARMS = [(1421, 157, 1), (1541, 157, 1), (1541, 194, 2), (1421, 194, 2)]
ARM_PINS = (G3.P(1444, 178), G3.P(1493, 178))
FEED = [(1950, 425, 1), (2330, 425, 1), (2330, 672, 1.5), (1950, 672, 1.5)]
WINDOW = (2046.0, 2300.0, 441.0, 512.0)  # on the right, where the links and rounds can be seen
CARRIER_Y = frame.BREECH_Y + mm(2.2)
TRAVEL = mm(80)  # uncovers the port, and stops short of where the end cap slopes down


def _rect(c0, c1, r0, r1, r=0.0):
    return pts([(c0, r0, r), (c1, r0, r), (c1, r1, r), (c0, r1, r)])


def _receiver(bm):
    rifle.shell(bm, PRESS, Y(1932), G3)
    turned(bm, [(Y(1936), 0.0), (Y(1936), mm(19.4)), (Y(2418), mm(19.4)), (Y(2422), mm(18.4)), (Y(2422), 0.0)], BORE_Z, 32)
    # the plates pressed over the bolt's channels behind the port
    for side in (1, -1):
        a = [mesh.axis_angle((0, 1, 0), (side * c, 0, s)) for c, s in ((0.790, 0.613), (0.972, -0.235))]
        if abs(a[1] - a[0]) > 3.2:
            a = [v % 6.283185 for v in a]
        lo, hi = sorted(a)
        length = Y(2900) - Y(2414)
        mesh.lathe_arc(bm, [(0, mm(14.0)), (0, mm(19.2)), (mm(0.8), mm(20.2)), (length - mm(0.8), mm(20.2)), (length, mm(19.2)), (length, mm(14.0))], (0, Y(2414), BORE_Z),
                       (0, 1, 0), lo, hi, 7)
    mesh.slab(bm, pts(FEED), -FEED_HALF, FEED_HALF, mm(1.2), steps=1)
    c0, c1, r0, r1 = WINDOW
    side_slab(bm, -1, _rect(c0 - 12, c1 + 12, r0 - 11, r1 + 11, 4.0), mm(16.0), mm(20.2), mm(1.0))
    side_slab(bm, -1, _rect(2224, 2316, 548, 628, 2.0), mm(17.0), mm(20.0), mm(0.6))


def _receiver_cuts(bm):
    rifle.channel(bm, frame.RECEIVER_HALF, *CHANNEL)
    rifle.hollow(bm, frame.BREECH_Y - mm(6), G3.Y(1434), BORE_Z, TUBE_Z)
    mesh.cylinder(bm, (0, Y(1900), BORE_Z), (0, Y(1960), BORE_Z), mm(11.4), 28)
    rifle.port(bm, frame.RECEIVER_HALF, G3.Y(1000), G3.Y(1152), G3.Z(105), G3.Z(75))
    rifle.claw_dents(bm, CLAWS, G3.Z(85), G3.Z(71))
    # the feedway: open on the left behind the cover, and through the window on the right
    half = FEED_HALF - mm(2.4)
    mesh.prism(bm, _yz(_rect(1990, 2308, 412, 660)), -half, half)
    mesh.prism(bm, _yz(_rect(2012, 2306, 440, 650)), 0.0, mm(30))
    c0, c1, r0, r1 = WINDOW
    mesh.prism(bm, mesh.fillet(_rect(c0, c1, r0, r1, 3.2), 0.0, 4), -mm(30), 0.0)
    # the panel for the maker's name
    mesh.slab(bm, _rect(2074, 2290, 366, 404, 0.6), mm(18.75), mm(24), 0.0)


def _yz(line):
    return [p[:2] for p in line]


def _studs(bm):
    for c, r, k in ((2242, 566, 1.7), (2262, 562, 1.7), (2294, 562, 1.7), (2242, 610, 2.2), (2296, 612, 1.7)):
        stud(bm, -1, mm(20.0), K.P(c, r), mm(k), mm(1.4), segs=7)
    side_slab(bm, -1, _rect(2256, 2284, 584, 602, 1.0), mm(19.4), mm(23.0), mm(0.6))


def _cap(bm):
    rifle.end_cap(bm, PRESS, G3, stock.cap_edge, ARMS, frame.ARM_HALF)


def _cap_cuts(bm):
    rifle.channel(bm, frame.RECEIVER_HALF, *CHANNEL, inset=rifle.CAP_GROW)
    for at in ARM_PINS:
        group.pin_hole(bm, at, mm(4.4))
    rifle.cap_dimples(bm, G3)
    # room for the carrier to come back into
    y0, y1 = G3.Y(1425), G3.Y(1330) + TRAVEL + mm(2)
    mesh.cylinder(bm, (0, y0, BORE_Z), (0, y1, BORE_Z), mm(13.6), 16)
    mesh.cylinder(bm, (0, y0, TUBE_Z), (0, y1, TUBE_Z), mm(8.6), 12)
    mesh.box(bm, (-mm(6.4), y0 + mm(0.5), BORE_Z + mm(6)), (mm(6.4), y1 - mm(0.5), TUBE_Z - mm(2)))


def _hollow(bm, side, surface, at, r, hole):
    """The G3's hollow cross pin, open to the eye only as deep as can be seen."""
    mesh.lathe(bm, [(-mm(1.6), r), (mm(1.1), r), (mm(2.0), r - mm(0.9)), (mm(2.0), hole + mm(0.8)), (mm(1.3), hole), (-mm(3.5), hole)], (side * surface, *at), (side, 0, 0), 10)


def _pins(bm):
    for side in (1, -1):
        for at in ARM_PINS:
            _hollow(bm, side, frame.ARM_HALF, at, group.ARM_PIN_R, group.ARM_PIN_HOLE)
        _hollow(bm, side, frame.HOUSING_HALF, K.P(2352, 613), mm(4.4), mm(1.6))


def _carrier(bm):
    rifle.carrier(bm, CARRIER_Y, G3.Y(1330), Y(1949), BORE_Z, TUBE_Z)


def _bevel_outside(ob):
    """Leaves the edges of the carrier's room, and those against the stock, without a bevel."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    weight = bm.edges.layers.float.new("bevel_weight_edge")
    for e in bm.edges:
        p = (e.verts[0].co + e.verts[1].co) / 2
        room = math.hypot(p.x, p.z - BORE_Z) < mm(14) or math.hypot(p.x, p.z - TUBE_Z) < mm(9) or (abs(p.x) < mm(7) and BORE_Z < p.z < TUBE_Z)
        hidden = room or p.y > Y(3150)
        e[weight] = float(not hidden and e.is_manifold and e.calc_face_angle(0.0) > math.radians(50))
    bm.to_mesh(ob.data)
    bm.free()
    ob.modifiers["Bevel"].limit_method = "WEIGHT"


def build():
    lacquer = shading.LACQUER
    made("Receiver", _receiver, lacquer, 0.5, segments=1, cut=_receiver_cuts, merge=mm(0.12), sharp=38.0)
    made("ReceiverStuds", _studs, shading.STEEL, 0.25, angle=179.0)
    _bevel_outside(made("EndCap", _cap, lacquer, 0.6, segments=1, cut=_cap_cuts, merge=mm(0.12)))
    made("Pins", _pins, shading.STEEL, 0.25, angle=179.0)
    made("BoltCarrier", _carrier, shading.BRIGHT, 0.2, (0.0, CARRIER_Y, BORE_Z), segments=1)
