"""The housing ahead of the receiver that carries the grip, the trigger and the barrel, and the carry handle over it
with its two sights."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.shapes import across, crease, side_slab, stud, turned

from . import frame, shading
from .frame import BORE_Z, P, SIGHT, U, Y, Z, made, mm, pts

HALF = frame.BODY
HOUSING = [(997, 373, 1), (1457, 380.4, 2), (1459, 459, 0.6), (1443, 460, 0), (1443, 504, 1), (997, 500.5, 1)]
RAIL = [(1055, 450, 2), (1443.8, 457.4, 0.6), (1443.8, 502.6, 0.6), (1055, 501.8, 0.6)]
PANEL = [(1019, 380.5, 5), (1441, 388.6, 5), (1441, 446, 5), (1019, 437, 5)]
GROOVE = 5.0  # its width in pixels
PANEL_PIN = (1392, 393)
RAIL_PIN = U(700, 208)

# the block over the receiver's front end that the cover and the handle stand on
TRUNNION = [(938.6, 393, 0), (938.6, 312, 1), (947, 312, 0.6), (947, 327, 1), (1022, 329, 0.6), (1022, 309, 0.6), (1048, 309.6, 0.8), (1048, 358, 0),
            (1062, 374, 0), (998, 374, 0), (998, 393, 0)]
TRUNNION_HALF = mm(15.6)
SADDLE = [(944, 300, 0.6), (1034, 300.6, 0.6), (1034, 345, 0), (944, 345, 0)]
CHEEK = [(948, 338, 1), (996, 351, 0.8), (996, 388, 0.8), (958, 386, 3), (948, 374, 2)]
CHEEK_PIN = P(965, 371)
HINGE = [(833, 297, 0), (836, 277, 1), (843, 271.5, 1), (900, 271.5, 3), (957, 231.5, 1.5), (977, 245, 1.5), (974, 262, 1), (984, 268, 0.6), (984, 303, 0),
         (939, 303, 0), (939, 297, 0)]
HINGE_PIN = P(955, 254)

BAR = mm(8.6)
HANDLE = [(986, 296, 0.6), (986, 243, 3), (974, 226, 3), (974, 129, 4.4), (1034, 130.6, 6), (1190, 147, 0), (1436, 178, 6), (1455, 168, 4), (1456, 146, 4),
          (1468, 133.4, 3), (1504, 133.4, 2.4), (1504, 265, 0.4), (1452, 265, 0), (1452, 206, 12.5), (1240, 200.5, 0), (1039, 199.5, 10.5), (1037, 296, 0.6)]
BLOCK = [(1452, 267, 0.4), (1504, 267, 0.4), (1504, 398, 1), (1483, 400, 0.6), (1483, 458, 0.8), (1460, 457, 0.6), (1460, 392, 0), (1452, 390, 0)]
BLOCK_HALF = mm(9.4)
WINDOW = [(1464, 221, 2), (1490, 221, 3), (1490, 258, 2), (1464, 258, 2)]
CROSS_BOLT, SIDE_HOLE = P(1026, 160), P(1075, 175)
POST_BOLT, BLOCK_PIN, FOOT_PIN = P(1478, 191), P(1479, 285), P(1472, 445)
# the rail pressed along the handle's upper edges, and its deeper notches
RAIL_SIDE = [(1191, 120, 0), (1191, 162.6, 0), (1434, 193.6, 0), (1434, 150, 0)]
NOTCHES = ((1190, 1198), (1252, 1294), (1394, 1428))

EAR_GAP, CHANNEL = mm(4.4), mm(3.5)
LINE = 147.0  # the row the eye looks along, from the rear hole to the post's tip
POST_COL = 1480.0
DISC = (954.6, 966.0, 36.0)
KNOB = (943.6, 14.5)


def _groove(points, by):
    """An outline moved in by some pixels."""
    flat = mesh.offset([p[:2] for p in points], by)
    return [(c, r, max(0.4, k - by * 0.32)) for (c, r), (_, _, k) in zip(flat, points)]


def _housing(bm):
    mesh.slab(bm, pts(HOUSING), -HALF, HALF, mm(1.8), steps=2)
    for s in (1, -1):
        side_slab(bm, s, pts(RAIL), HALF - mm(1), HALF + mm(1.25), mm(0.5))


def _housing_cuts(bm):
    for s in (1, -1):
        side_slab(bm, s, pts(PANEL), HALF - mm(1.5), HALF + mm(3), segs=4)


def _panels(bm):
    for s in (1, -1):
        side_slab(bm, s, pts(_groove(PANEL, GROOVE)), HALF - mm(2.2), HALF + mm(0.25), mm(0.6), segs=4)


def _trunnion(bm):
    mesh.slab(bm, pts(TRUNNION), -TRUNNION_HALF, TRUNNION_HALF, mm(1.0), steps=1)
    mesh.slab(bm, pts(SADDLE), -mm(10.4), mm(10.4), mm(3.0), steps=2)
    for s in (1, -1):
        side_slab(bm, s, pts(CHEEK), TRUNNION_HALF - mm(1), TRUNNION_HALF + mm(1.5), mm(0.4))


def _hinge(bm):
    mesh.slab(bm, pts(HINGE), -mm(7.4), mm(7.4), mm(1.0), steps=1)


def _pins(bm):
    for s in (1, -1):
        across(bm, CHEEK_PIN, mm(3.4), s * mm(13), s * (TRUNNION_HALF + mm(2.7)), 16, mm(0.4))
        across(bm, HINGE_PIN, mm(2.5), s * mm(5), s * mm(8.8), 14, mm(0.4))
        across(bm, CROSS_BOLT, mm(4.7), s * mm(6), s * (BAR + mm(2.0)), 20, mm(0.7))
        across(bm, POST_BOLT, mm(4.4), s * mm(6), s * (BAR + mm(1.7)), 18, mm(0.7))
        across(bm, BLOCK_PIN, mm(3.3), s * mm(6), s * (BLOCK_HALF + mm(1.4)), 16, mm(0.6))
        across(bm, FOOT_PIN, mm(2.3), s * mm(6), s * (BLOCK_HALF + mm(1.2)), 12, mm(0.4))
        across(bm, P(*PANEL_PIN), mm(2.6), s * mm(16), s * (HALF + mm(1.5)), 14, mm(0.4))
        across(bm, RAIL_PIN, mm(2.6), s * mm(16), s * (HALF + mm(2.4)), 14, mm(0.4))


def _handle(bm):
    mesh.slab(bm, pts(HANDLE), -BAR, BAR, mm(1.6), steps=2, segs=5)


def _handle_cuts(bm):
    reach = mm(20)
    mesh.slab(bm, pts(WINDOW), -reach, reach, 0.0)
    # between the front sight's ears, and the channel the eye looks along
    mesh.box(bm, (-EAR_GAP, Y(1530), P(1480, 184)[1]), (EAR_GAP, Y(1440), Z(60)))
    mesh.box(bm, (-CHANNEL, Y(1430), Z(158)), (CHANNEL, Y(974) + mm(2), Z(60)))
    for s in (1, -1):
        side_slab(bm, s, pts(RAIL_SIDE), BAR - mm(1.3), reach)
        for c0, c1 in NOTCHES:
            drop = [147 + (c - 1190) * 31 / 246 + 12 for c in (c0, c1)]
            side_slab(bm, s, pts([(c0, 120, 0), (c0, drop[0], 0), (c1, drop[1], 0), (c1, 120, 0)]), BAR - mm(3.2), reach)
        across(bm, SIDE_HOLE, mm(2.0), s * mm(5.5), s * reach, 14)


def _block(bm):
    """The gas block under the handle's front, round the barrel at its foot."""
    mesh.slab(bm, pts(BLOCK), -BLOCK_HALF, BLOCK_HALF, mm(1.4), steps=2)
    # joins it to the handle behind the seam
    mesh.slab(bm, pts([(1456, 250, 0), (1500, 250, 0), (1500, 290, 0), (1456, 290, 0)]), -mm(7.2), mm(7.2), 0.0)
    turned(bm, [(Y(1498), mm(11.4)), (Y(1496), mm(12.2)), (Y(1458), mm(12.2)), (Y(1446), mm(12.2))], BORE_Z, 26)


def _front_post(bm):
    y, z = Y(POST_COL), P(1480, 184)[1]
    mesh.lathe(bm, [(-mm(1.5), mm(3.2)), (mm(1.6), mm(3.2)), (mm(2.2), mm(1.3)), (Z(LINE) - z, mm(1.0))], (0, y, z), (0, 0, 1), 12)


def _disc(bm):
    """The rear sight: a disc with four holes that turns on its knob to change the range."""
    back, front, r = DISC
    y, z = Y(back), SIGHT[1]
    r = frame.FRAME.px(r)
    turned(bm, [(Y(974.5), mm(4.4)), (Y(front - 1), mm(4.4))], z, 14)
    turned(bm, [(Y(front), r - mm(0.5)), (Y(front) + mm(0.5), r), (y - mm(0.5), r), (y, r - mm(0.5))], z, 36)
    k, kr = KNOB
    kr = frame.FRAME.px(kr)
    rings = []
    for at, small in ((y - mm(0.8), 0.0), (Y(k) - mm(0.5), 0.0), (Y(k), mm(0.6))):
        rings.append([((kr - small - (mm(0.6) if i % 3 == 0 else 0)) * math.cos(math.tau * i / 24), at,
                       z + (kr - small - (mm(0.6) if i % 3 == 0 else 0)) * math.sin(math.tau * i / 24)) for i in range(24)])
    mesh.loft(bm, rings)


def _disc_cuts(bm):
    y0, y1 = Y(974), Y(940)
    up = Z(LINE) - SIGHT[1]
    for k in range(4):
        with mesh.transformed(bm, Matrix.Translation((0, 0, SIGHT[1])) @ Matrix.Rotation(math.pi / 2 * k, 4, "Y")):
            mesh.cylinder(bm, (0, y0, up), (0, y1, up), mm(1.25), 12)


def build():
    steel = shading.STEEL
    made("Housing", _housing, steel, 0.3, angle=179, sharp=40, segments=1, cut=_housing_cuts)
    crease(made("Panels", _panels, steel, 0.2, angle=179, segments=1), 40)
    crease(made("Trunnion", _trunnion, steel, 0.25, angle=179, segments=1), 40)
    crease(made("CoverHinge", _hinge, steel, 0.25, angle=179, segments=1), 40)
    crease(made("BodyPins", _pins, shading.RIVETS, 0.2, angle=179, segments=1), 40)
    handle = made("Handle", _handle, steel, 0.25, angle=179, sharp=36, segments=1, cut=_handle_cuts)
    crease(made("GasBlock", _block, steel, 0.25, angle=179, segments=1), 36)
    crease(made("FrontSight", _front_post, shading.RIVETS, 0.1, (0.0, Y(POST_COL), P(1480, 184)[1]), 179, segments=1, parent=handle), 40)
    made("RearSight", _disc, steel, 0.15, (0.0, *SIGHT), 179, sharp=36, segments=1, parent=handle, cut=_disc_cuts)
