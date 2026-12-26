"""The steel frame: rails, dust cover, squared trigger guard, front strap, foot and the long curved tang."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fine_cut, fuse, magazine
from weapon_kit.pistol.curve import curve

from . import frame, shading
from .creases import crease
from .frame import COLUMN, FRAME_HALF, FRAME_TOP, RELIEF, P, Y, Z, made, mm
from .slide import ROD_AT, ROD_R

F, G, H = FRAME_HALF, 6.0, 14.2  # half widths of the frame's sides, the trigger guard and the handle

# the outline, from the rear of the top forwards and round underneath: (column, row, half width in mm, how
# far in the edge's rounding reaches in mm, how much it takes off the half width in mm)
TOP = tuple((c, FRAME_TOP, F, 0.15, 0.2) for c in (668, 560, 440, 320, 180, 62.4))
NOSE = ((60.4, 141.4, F, 0.3, 0.8),)
UNDER = tuple((c, r, F, 1.9, 8.2) for c, r in ((62.6, 145.2), (120, 145.4), (190, 145.4), (260, 145.2)))
BOW = ((288, 145.4, F, 1.9, 8.2), (300, 146.2, F, 2.0, 8.0), (312, 148.4, F, 2.1, 7.4), (324, 152.2, F, 2.2, 6.6), (334.6, 157.6, F, 2.2, 5.8), (343, 164.6, 14.6, 2.0, 5.0),
       (349.8, 173, 14.4, 1.7, 4.2), (352.6, 177.6, 13.4, 1.5, 3.6), (354.7, 181.6, 9.8, 1.3, 2.4), (356.6, 185.8, 6.8, 1.2, 1.6), (358, 189.4, 6.2, 1.1, 1.5), (361.2, 199, G + 0.1, 1.1, 1.5), (363.2, 208, G, 1.1, 1.5), (364.0, 217, G, 1.1, 1.5),
       (363.6, 226, G, 1.1, 1.5), (362.7, 234, G, 1.1, 1.5), (362.2, 240.6, G, 1.1, 1.5), (363.4, 245.2, G, 1.1, 1.5), (367.6, 247.2, G, 1.1, 1.5))
BAR = ((375, 247.4, G, 1.1, 1.5), (400, 247.4, G, 1.1, 1.5), (425, 247.4, G, 1.1, 1.5), (444, 247.3, G, 1.1, 1.5))
STRAP = ((452, 246.6, G + 0.1, 1.1, 1.5), (459, 244.6, 6.9, 1.2, 1.8), (466, 243.2, 8.4, 1.6, 2.7), (473, 243.4, 10.4, 2.2, 4.0), (479.4, 245.6, 12.2, 3.0, 5.6), (485, 249.4, 13.4, 3.9, 7.0),
         (489.4, 255, H, 4.6, 8.0), (492.4, 262, H, 5.0, 8.6), (494.6, 272, H, 5.2, 8.8), (496.8, 286, H, 5.2, 8.8), (499.4, 302, H, 5.2, 8.8), (502.4, 320, H, 5.2, 8.8), (505.6, 338, H, 5.2, 8.8),
         (508.8, 355, H, 5.2, 8.8), (511.2, 369, H, 5.2, 8.8), (512.2, 380, H, 5.2, 8.8), (510.8, 389.4, H, 5.2, 8.6), (507.6, 398.6, H, 5.2, 8.2), (504.4, 407, H, 5.2, 7.8))
# (column, row, the same where the rounding ends, half width, drop)
TOE = ((503, 412, 518.4, 412.4, 14.4, 7.4), (504.6, 415.4, 519.2, 413, 14.5, 6.6), (509, 417.6, 520.2, 413.6, 14.7, 5.2), (516, 418.6, 521.6, 414.2, 15.1, 3.6), (521, 418.9, 523.6, 415.2, 15.5, 2.4))
FOOT = ((526, 419.2, 15.8, 1.0, 1.4), (560, 420.4, 15.9, 0.8, 0.8), (610, 420.7, 15.9, 0.8, 0.8), (655, 420.7, 15.9, 0.9, 1.0), (670, 420.6, 15.8, 1.3, 2.0), (679.4, 419, 672.6, 411.5, 15.8, 4.6),
        (686, 415.6, 670.6, 408.6, 15.8, 7.4), (690.2, 410.4, 669.6, 406, 15.8, 10.0), (691.2, 405.6, 669.4, 403.6, 15.8, 11.4), (691.0, 400.1, 669.6, 401.2, 15.8, 11.8))
# hidden inside the rubber
INSIDE = tuple((c, r, 13.0, 0.3, 0.3) for c, r in ((676, 399.2), (671, 372), (655, 330), (637, 284), (627, 248)))
TANG = ((639, 239, H, 4.2, 8.6), (641.4, 229.4, H, 4.2, 8.6), (640.9, 219, H, 4.6, 9.0), (640.2, 209, H, 4.8, 9.2), (640.8, 199, H, 5.0, 9.4), (643, 189, H, 5.2, 9.6), (647, 180, H, 5.2, 9.6),
        (653, 172.6, 14.0, 5.0, 9.4), (661, 166.8, 13.6, 4.4, 8.8), (671, 163, 13.0, 3.8, 7.8), (683, 161, 12.2, 3.2, 6.6), (697, 160.4, 11.4, 2.6, 5.6), (711, 160.4, 10.6, 2.1, 4.8),
        (725, 160.7, 9.8, 1.5, 4.2), (735, 160.6, 9.2, 1.0, 3.6), (740.4, 159.2, 8.8, 0.6, 3.0), (742.4, 156.2, 8.8, 0.5, 2.8), (740, 153, 9.0, 0.6, 3.0), (733, 148.6, 9.6, 1.0, 3.2),
        (723, 143.6, 10.4, 1.4, 3.2), (711, 139.4, 11.4, 1.5, 2.8), (699, 136.4, 12.4, 1.4, 2.2), (687, 135.6, 13.4, 1.0, 1.4), (677, 135.8, 14.0, 0.7, 0.8), (671.4, 137.4, 14.4, 0.4, 0.4))
HOLE = ((400, 238.9, G, 0.9, 1.2), (425, 238.9, G, 0.9, 1.2), (444, 238.6, G, 0.9, 1.2), (454, 237, G, 0.9, 1.2), (462, 233.6, 6.8, 1.0, 1.6), (468.6, 228.6, 8.4, 1.3, 2.6), (473.4, 222, 10.8, 2.0, 4.2),
        (476.8, 214, 13.0, 3.0, 6.0), (478.8, 205, F, 3.8, 7.4), (479.4, 196, F, 4.1, 7.8), (478.4, 187.4, F, 4.1, 7.8), (475.6, 180, F, 3.8, 7.4), (470.4, 173.4, F, 3.0, 6.4), (463, 168, F, 1.9, 4.6),
        (454, 163.8, F, 1.0, 2.6), (444, 161.4, F, 0.8, 1.6), (430, 160.2, F, 0.8, 1.4), (416, 159.9, F, 0.8, 1.4), (404, 161.0, F, 0.8, 1.4), (394, 164.6, F, 0.8, 1.6),
        (386, 170.6, 14.5, 0.9, 1.6), (381.8, 176, 13.6, 0.9, 1.8), (379.4, 180.4, 9.8, 0.9, 1.6), (377.6, 185, 6.7, 0.9, 1.2), (376.6, 189, 6.2, 0.9, 1.2), (375.0, 198, G + 0.1, 0.9, 1.2), (374.4, 210, G, 0.9, 1.2), (374.8, 221, G, 0.9, 1.2),
        (376.8, 229.4, G, 0.9, 1.2), (381, 235.2, G, 0.9, 1.2), (388, 238.3, G, 0.9, 1.2))

# lines the sides bend along: (column, row, half width in mm)
WEDGE = ((612, 150, F), (616, 172, F), (620, 194, 14.6))
# the foot stands out from the handle as far as the rubber above it
FLARE = [tuple((c, 397.4, H) for c in (551, 580, 615, 650, 668)), ((538, 403.4, 15.9), (543, 401.6, 15.9), *((c, 400.8, 15.9) for c in (549, 580, 615, 640, 660)))]
# the frame ends in a round chin under the takedown pin, and the guard goes on much thinner
CHIN = [tuple((c, r, 14.5) for c, r in ((358.4, 174.6), (361.6, 178), (366, 180.2), (370, 180.8), (374, 179.8), (377, 177))),
        tuple((c, r, 6.6) for c, r in ((361.2, 182.6), (365, 184.6), (369, 185.2), (373, 184)))]

RAILS = ((88.2, 664.0), 129.6, 11.2)
WELL_HALF = 8.35
TRIGGER_SLOT = ((445.6, 146), (486, 146), (486, 186), (476, 200), (445.6, 175))
TRIGGER_SLOT_HALF = 4.35
HAMMER_SLOT = ((642, 110), (716, 110), (716, 139), (704, 141), (688, 149.5), (678, 158), (672, 160.2), (642, 160.2))
HAMMER_SLOT_HALF = 4.95


def _body(bm):
    points = [*TOP, *NOSE, *UNDER, *curve([*BOW, *BAR[:1]], 0.12), *BAR[1:-1], *curve([BAR[-1], *STRAP], 0.12), *TOE, *FOOT, *INSIDE, *curve(TANG, 0.12)]
    RELIEF.both(bm, [RELIEF.edge(points, 2), RELIEF.edge(curve([*HOLE, HOLE[0]], 0.12)[:-1], 2, -1.0)], [WEDGE, *FLARE, *CHIN])


def _rails(bm):
    (c0, c1), row, half = RAILS
    mesh.box(bm, (-mm(half), Y(c0), Z(FRAME_TOP + 2)), (mm(half), Y(c1), Z(row)))


def _ramp(bm):
    """The lug the back of the barrel stands on, with the feed ramp behind it."""
    mesh.prism(bm, [P(*p) for p in ((320, 134), (320, 106.6), (348, 106.6), (348, 134))], -mm(7.6), mm(7.6))
    mesh.prism(bm, [P(*p) for p in ((412, 134), (412, 106.6), (430, 106.6), (468, 127), (468, 134))], -mm(7.6), mm(7.6))


def _well(bm):
    half = mm(WELL_HALF)
    magazine.body(bm, COLUMN, [(Z(row), half, -gap, -gap, mm(4.6), mm(2.2)) for row, gap in ((440, mm(0.45)), (90, mm(0.45)))])


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -mm(TRIGGER_SLOT_HALF), mm(TRIGGER_SLOT_HALF))


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in HAMMER_SLOT], -mm(HAMMER_SLOT_HALF), mm(HAMMER_SLOT_HALF))


def _rods(bm):
    x, row = ROD_AT
    for s in (1, -1):
        mesh.lathe(bm, [(0.0, mm(ROD_R - 0.3)), (mm(0.3), mm(ROD_R)), (Y(321) - Y(89.2), mm(ROD_R))], (s * mm(x), Y(89.2), Z(row)), (0, 1, 0), 10)


def build():
    body = made("Frame", fuse(_body, _rails, _ramp), shading.FRAME, 0.25, angle=TURNED, segments=1)
    for cut in (_well, _trigger_slot, _hammer_slot):
        fine_cut(body, cut)
    crease(body, 62)
    made("SpringRods", _rods, shading.BOLT, 0.2, angle=TURNED, segments=1)
