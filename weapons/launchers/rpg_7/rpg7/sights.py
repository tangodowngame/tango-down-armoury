"""The folding iron sights: each a leaf hinged in a channel on two feet."""
import math

from weapon_kit import mesh

from . import frame, shading
from .frame import Y, made, mm
from .shapes import across, crop, joined, outline, screw, turned

FRONT_WALL, REAR_WALL = (mm(8.0), mm(10.0)), (mm(10.2), mm(12.2))
FRONT_CHEEK = [(126, 357, 1), (125, 300, 6), (142, 276, 5), (346, 276, 5), (358, 292, 3),
               (358, 357, 1)]
FRONT_HOLES = ((208, 298), (283, 298))
FRONT_HINGE = (157, 312)
FRONT_FEET = ((146, 206), (306, 374))
REAR_FEET = ((1096, 1146), (1310, 1390))
REAR_HINGE = (1341, 288)

LEAF_HALF = mm(6.8)
# the leaf's flanges, hooked to the rear at the top
FLANGE = [(145, 318, 2), (145, 284, 1), (149, 187, 0), (180, 128, 0), (200, 121, 2), (214, 127, 0),
          (212, 150, 0), (202, 158, 0), (202, 178, 0), (191, 192, 0), (188, 300, 3), (176, 322, 3)]
WEB = [(145, 306), (145, 284), (149, 187), (180, 128), (186, 131), (156, 189), (152, 284),
       (152, 306)]
CAP = [(172, 142, 0.3), (180, 128, 0.5), (200, 121, 1), (214, 127, 1), (212, 146, 0.5)]
POST = [(188, 130), (206, 130), (205, 113), (197, 113)]

LEAF_Y = 1368
SLIDE_ROW = 176


def _channel(bm, cheeks, walls, floor, feet):
    inner, outer = walls
    for s, cheek in zip((1, -1), cheeks):
        x0, x1 = sorted((s * inner, s * outer))
        mesh.slab(bm, outline(cheek), x0, x1, mm(0.4), steps=1)
    mesh.slab(bm, outline(floor), -outer + mm(0.2), outer - mm(0.2), mm(0.3), steps=1)
    for x0, x1 in feet:
        foot = [(x0, floor[0][1] + 3, 0.5), (x1, floor[0][1] + 3, 0.5), (x1, floor[0][1] + 75, 0),
                (x0, floor[0][1] + 75, 0)]
        mesh.slab(bm, outline(foot), -mm(9.0), mm(9.0), mm(0.6), steps=1)


FRONT_FLOOR = [(127, 344, 0.5), (357, 344, 0.5), (357, 356, 0.5), (127, 356, 0.5)]
REAR_FLOOR = [(1106, 322, 0.5), (1384, 322, 0.5), (1384, 334, 0.5), (1106, 334, 0.5)]


# the right cheek dips to let the folded leaf's knob through; the left is pressed out there
DIP = [(1186 + 128 * k / 10, 253 + 58 * math.sin(math.pi * k / 10) ** 1.4, 0) for k in range(11)]


def _rear_cheek(top):
    return [(1105, 335, 1), (1108, 270, 3), (1126, 253, 4)] + top + \
        [(1362, 253, 5), (1384, 290, 4), (1385, 335, 1)]


PRESSING = mesh.fillet([(1184, 256), (1212, 306, 26), (1282, 306, 26), (1312, 256)], 0.0, segs=5,
                       closed=False)
SPRING = [(365, 296, 1), (373, 291, 2), (380, 300, 2), (380, 357, 1), (365, 357, 1)]
# room below the hinge for the front leaf's hooked end to fold into
POCKET, POCKET_HALF = [(162, 330), (364, 330), (364, 374), (162, 374)], mm(7.4)


def _front(bm):
    _channel(bm, (FRONT_CHEEK, FRONT_CHEEK), FRONT_WALL, FRONT_FLOOR, FRONT_FEET)
    mesh.slab(bm, outline(SPRING), -mm(6.0), mm(6.0), mm(0.5), steps=1)


def _front_cuts(bm):
    turned(bm, [(Y(470), frame.TUBE_R - mm(0.4)), (Y(570), frame.TUBE_R - mm(0.4))])
    for at in FRONT_HOLES:
        across(bm, *crop(*at), mm(3.7), -mm(14), mm(14), 16)
    mesh.prism(bm, [crop(*p) for p in POCKET], -POCKET_HALF, POCKET_HALF)


def _rear(bm):
    _channel(bm, (_rear_cheek([]), _rear_cheek(DIP)), REAR_WALL, REAR_FLOOR, REAR_FEET)
    rib = mesh.strip([crop(*p) for p in PRESSING], mm(2.6))
    mesh.slab(bm, rib, REAR_WALL[1] - mm(1), REAR_WALL[1] + mm(1.4), mm(0.8), steps=1)


def _rear_cuts(bm):
    turned(bm, [(Y(775), frame.CHAMBER_R - mm(0.7)), (Y(885), frame.CHAMBER_R - mm(0.7))])


def _pins(bm):
    for at, (_, wall) in ((FRONT_HINGE, FRONT_WALL), (REAR_HINGE, REAR_WALL)):
        for s in (1, -1):
            screw(bm, s, wall, *crop(*at), mm(2.4), mm(1.1), 10)


def _front_leaf(bm):
    for s in (1, -1):
        x0, x1 = sorted((s * (LEAF_HALF - mm(1.5)), s * LEAF_HALF))
        mesh.slab(bm, outline(FLANGE), x0, x1, mm(0.3), steps=1)
    mesh.prism(bm, [crop(*p) for p in WEB], -LEAF_HALF + mm(0.4), LEAF_HALF - mm(0.4))
    mesh.slab(bm, outline(CAP), -LEAF_HALF + mm(0.4), LEAF_HALF - mm(0.4), mm(0.3), steps=1)
    mesh.prism(bm, [crop(*p) for p in POST], -mm(1.0), mm(1.0))
    across(bm, *crop(*FRONT_HINGE), mm(2.0), -mm(7.6), mm(7.6), 12)


def _rear_leaf(bm):
    y, low = crop(LEAF_Y, 272)
    top = crop(LEAF_Y, 53)[1]
    t = mm(1.3)
    for s in (1, -1):
        x0, x1 = sorted((s * mm(5.4), s * mm(8.4)))
        mesh.box(bm, (x0, y - t, low), (x1, y + t, top - mm(1.0)))
    mesh.box(bm, (-mm(8.4), y - t, top - mm(4.0)), (mm(8.4), y + t, top))
    mesh.box(bm, (-mm(8.4), y - t, low), (mm(8.4), y + t, low + mm(5.0)))
    hy, hz = crop(*REAR_HINGE)
    arm = [(hy - mm(3), hz - mm(3), mm(2.8)), (hy + mm(3), hz - mm(3), mm(2)),
           (y + t, low - mm(0.5), mm(1)), (y + t, low + mm(3), 0), (y - t, low + mm(3), 0),
           (hy - mm(3), hz + mm(3), mm(2.8))]
    mesh.slab(bm, arm, -mm(8.0), mm(8.0), mm(0.4), steps=1)


def _slide(bm):
    """The range slide: a notched plate round the ladder, a knob on its right end."""
    y, z = crop(LEAF_Y, SLIDE_ROW)
    a, t = mm(1.6), mm(3.3)
    for d0, d1 in ((-t, -a), (a, t)):
        up = [(-9.2, -6), (9.2, -6), (9.2, 5.5), (1.2, 5.5), (0, 2.5), (-1.2, 5.5), (-9.2, 5.5)]
        mesh.extrude_y(bm, [(mm(u), z + mm(v)) for u, v in up], y + d0, y + d1)
    for s in (1, -1):
        x0, x1 = sorted((s * mm(8.7), s * mm(9.9)))
        mesh.box(bm, (x0, y - t + mm(0.3), z - mm(5.6)), (x1, y + t - mm(0.3), z + mm(5.1)))
    mesh.lathe(bm, [(0, mm(3.0)), (mm(3.4), mm(3.0)), (mm(3.4), mm(5.2)), (mm(8.6), mm(5.2)),
                    (mm(9.2), mm(4.6))], (-mm(9.4), y - mm(1.0), z), (-1, 0, 0), 16)


def build():
    made("FrontSightBase", _front, shading.BLACK, 0.25, sharp=32, segments=1, cut=_front_cuts)
    made("RearSightBase", _rear, shading.BLACK, 0.25, sharp=32, segments=1, cut=_rear_cuts)
    made("SightPins", _pins, shading.STEEL, 0.2, angle=179.0, segments=1)
    made("FrontSightLeaf", _front_leaf, shading.BLACK, 0.2, (0.0, *crop(*FRONT_HINGE)), sharp=32,
         segments=1, cut=joined)
    leaf = made("RearSightLeaf", _rear_leaf, shading.BLACK, 0.2, (0.0, *crop(*REAR_HINGE)),
                sharp=32, segments=1, cut=joined)
    made("RearSightSlide", _slide, shading.STEEL, 0.2, (0.0, *crop(LEAF_Y, SLIDE_ROW)),
         segments=1, parent=leaf, sharp=32, cut=joined)
