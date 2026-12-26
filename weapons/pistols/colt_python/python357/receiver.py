"""The frame: the ring the barrel screws into, the strap over the cylinder, the recoil shield, the round
trigger guard and the tang the grips cover."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fine_cut, fuse
from weapon_kit.pistol.curve import curve
from weapon_kit.revolver import polish

from . import frame, shading
from .frame import BORE_ROW, CYL, FRAME_HALF, GUARD_HALF, HINGE, HUB_ROW, MM, RELIEF, P, Y, Z, ellipse, made, mm

F, G = FRAME_HALF, GUARD_HALF
TOP_ROW, FOOT_ROW, SIDE_FRONT = 22.8, 191.4, 302.0
RING_R, GROOVE = 9.2, 84.4
GROOVE_HALF = math.sqrt(RING_R ** 2 - ((GROOVE - BORE_ROW) / MM) ** 2)
# the bevel along the front of the strap, and the long rounding under the frame: reach and drop in mm
STRAP_EDGE, FOOT_EDGE = (2.1, 2.1), (3.6, 5.4)

# the front of the frame in section below the barrel ring: (half width, row), down to the hub's bulge
CRANE = ((7.0, 86.2), (7.8, 88.8), (8.35, 92.6), (8.6, 97.5), (8.7, 105.0), (8.7, 126.0), (8.5, 133.0), (8.0, 139.4), (7.2, 144.6), (6.35, 148.2), (5.7, 149.6), (6.05, 150.8), (6.75, 152.8))
# how far the strap is cut in towards the rib at the joint: (column, half width)
NECK = ((243.0, 4.35), (247.0, 4.55), (252.0, 5.0), (257.0, 5.65), (262.0, 6.4), (266.5, 7.0), (302.0, 7.0))
SLOPE = ((243.0, 100), (243.0, 113.0), (244.4, 119), (246.6, 127), (249.2, 136), (251.8, 144), (254.0, 150.4), (256.0, 158), (257.4, 166), (258.4, 175), (259.0, 184), (259.2, 200))

# the outline from the front of the top backwards: (column, row, half width, reach, drop)
TOP = ((301.4, TOP_ROW, F, *STRAP_EDGE), (322, TOP_ROW, F, *STRAP_EDGE), (334, TOP_ROW, F, 1.7, 1.7), (344, TOP_ROW, F, 1.0, 1.0), (353, 22.6, F, 0.45, 0.45),
       (366, 22.5, F, 0.35, 0.35), (400, 22.4, F, 0.35, 0.35), (431, 22.4, F, 0.35, 0.35), (431.05, 31, F, 0.35, 0.35), (451, 31, F, 0.4, 0.4))
BACK = ((451, 31, F, 0.4, 0.4), (454.4, 35.6, F, 0.5, 0.6), (457.8, 43, F, 0.6, 0.8), (461, 52, F, 0.7, 1.0), (464.8, 62, F, 0.8, 1.2), (469.4, 71, F, 0.9, 1.4), (475, 79, F, 1.0, 1.6),
        (482, 86, F, 1.1, 1.8), (490.6, 92, F, 1.3, 2.0), (500, 96.6, F, 1.6, 2.4), (510, 99.8, F, 1.9, 2.8), (521, 101.6, F, 2.1, 3.2), (533, 102.3, F, 2.2, 3.4), (545, 102.6, F, 2.3, 3.5),
        (556, 103.0, F, 2.4, 3.6), (564, 104.8, F, 2.6, 3.7), (570.6, 108.6, F, 2.7, 3.8), (575.4, 114.4, F, 2.7, 3.8), (578.8, 122, F, 2.6, 3.8), (582, 132, F, 2.5, 3.6), (586, 144, F, 2.4, 3.4))
# under the grips, where it stops short of the wood's own shape
TANG = ((589.6, 158, F, 1.6, 2.4), (594, 172, F, 0.4, 0.4), (474, 199, F, 0.4, 0.4), (464, 205, F, 1.0, 2.0))
# up the back of the guard to the frame, then down and round it to the front
BOW = ((457.0, 207, 6.4, 1.0, 2.0), (457.8, 214, 5.4, 1.0, 1.9), (458.4, 222, G, 0.88, 1.9), (458.0, 231, G, 0.92, 1.9), (456.0, 239.6, G, 0.97, 1.9), (452.2, 248, G, 1.01, 1.9), (446.8, 256, G, 1.06, 1.9), (439.6, 263, G, 1.10, 1.9),
       (431, 268.6, G, 1.14, 1.9), (421, 273, G, 1.14, 1.9), (410, 276.2, G, 1.14, 1.9), (398, 278, G, 1.14, 1.9), (386, 278.2, G, 1.14, 1.9), (374, 276.8, G, 1.14, 1.9), (363, 273.8, G, 1.14, 1.9),
       (353, 269.2, G, 1.14, 1.9), (344.4, 262.8, G, 1.14, 1.9), (337.4, 254.6, G, 1.14, 1.9), (332, 245.4, G, 1.14, 1.9), (328.4, 236, G, 1.14, 1.9), (326.4, 226, G, 1.14, 1.9), (325.4, 216, G, 1.14, 1.9),
       (323.8, 207.6, G + 0.3, 1.4, 2.2), (320.4, 200.6, 5.9, 1.7, 3.0), (315.2, 195.6, 6.7, 2.4, 4.1), (308.6, 192.4, F, 3.2, 5.0))
FOOT = ((301.4, FOOT_ROW, F, *FOOT_EDGE),)
HOLE = ((333.4, 222, G, 1.06, 1.9), (334.8, 212.6, G, 1.06, 1.9), (337.8, 204.4, G + 0.3, 1.3, 2.2), (342.6, 197.4, 5.7, 1.6, 2.8), (349, 192, 6.5, 2.1, 3.6), (356.6, 188.6, F, 2.6, 4.2), (365, 187.0, F, 2.8, 4.4),
        (376, 187.0, F, 2.6, 4.0), (390, 187.4, F, 2.4, 3.6), (404, 187.4, F, 2.4, 3.6), (416, 187.8, F, 2.5, 3.8), (426, 190.0, F, 2.3, 3.8), (435, 194.4, 6.6, 1.9, 3.2), (442.2, 200.6, 5.9, 1.5, 2.6),
        (447.6, 208, 5.2, 1.2, 2.1), (450.8, 216.6, G, 0.92, 1.9), (451.6, 225.4, G, 0.88, 1.9), (450.4, 234.4, G, 0.88, 1.9), (447, 243, G, 0.92, 1.9), (441.6, 250.6, G, 0.97, 1.9), (434.4, 257.2, G, 1.01, 1.9),
        (425.6, 262.4, G, 1.06, 1.9), (415.4, 266.4, G, 1.06, 1.9), (404, 269.2, G, 1.06, 1.9), (392.6, 270.2, G, 1.06, 1.9), (381, 269.6, G, 1.06, 1.9), (370, 267, G, 1.06, 1.9), (360, 262.6, G, 1.06, 1.9),
        (351.4, 256.6, G, 1.06, 1.9), (344.4, 249, G, 1.06, 1.9), (339, 240.4, G, 1.06, 1.9), (335.2, 231.4, G, 1.06, 1.9))

SHIELD_R, SHIELD_RIGHT = 14.2, 17.8
HAMMER_HALF, HAMMER_ROOM = 3.75, 60.6  # the hammer's slot: half width, and radius round its pin in columns
TRIGGER_HALF = 4.2
TRIGGER_SLOT = ((372.8, 196), (372.8, 179), (383, 163), (391, 160.4), (412, 160.4), (432.4, 168), (432.4, 196))


def ring_points(half, steps=8):
    """The barrel ring's side from the strap's foot down to the groove, as (half width, row)."""
    a0 = math.acos(half / RING_R)
    a1 = math.asin((BORE_ROW - GROOVE) / MM / RING_R)
    return [(RING_R * math.cos(a), BORE_ROW - RING_R * math.sin(a) * MM) for a in (a0 + (a1 - a0) * k / steps for k in range(steps + 1))]


def hub_points(steps=7):
    """The bulge over the crane's hub, down to the step above the foot."""
    r = HINGE.hub * 1000
    x0 = HINGE.x * 1000
    a0, a1 = math.radians(48), math.radians(-70)
    return [(x0 + r * math.cos(a), HUB_ROW - r * math.sin(a) * MM) for a in (a0 + (a1 - a0) * k / steps for k in range(steps + 1))]


def _side(half):
    """Half the front of the frame in section, from the middle of the top to the middle of the foot."""
    reach, drop = STRAP_EDGE
    strap = [(half - d, TOP_ROW + i * MM) for i, d in ellipse(reach, min(drop, half - 3.0), 2)]
    foot = [(F - d, FOOT_ROW - i * MM) for i, d in reversed(ellipse(*FOOT_EDGE, 4))]
    return [(0.0, TOP_ROW), *strap, *ring_points(half), *CRANE, *hub_points(), (5.6, 173.2), (6.3, 174.6), (F, 176.4), *foot, (0.0, FOOT_ROW)]


def _front(bm):
    rings = []
    for col, half in NECK:
        side = _side(half)
        ring = side + [(-x, r) for x, r in reversed(side[1:-1])]
        rings.append([(mm(x), Y(col), Z(r)) for x, r in ring])
    mesh.loft(bm, rings)


def _body(bm):
    points = [*TOP, *curve(BACK, 0.3)[1:], *TANG, *curve(BOW, 0.17), *FOOT]
    RELIEF.both(bm, [RELIEF.edge(points, 2), RELIEF.edge(curve([*HOLE, HOLE[0]], 0.17)[:-1], 2, -1.0)])


def _shield(side, r, line):
    """Half of the recoil shield, a round boss behind the cylinder that runs back into the frame's side."""
    def build(bm):
        a = mesh.axis_angle((0, 1, 0), (side, 0, 0))
        profile = [(0.0, mm(4)), (0.0, mm(r)), *((Y(c) - Y(416), mm(x)) for c, x in line), (Y(line[-1][0]) - Y(416), mm(4))]
        mesh.lathe_arc(bm, profile, (0, Y(416), CYL.z), (0, 1, 0), a - math.radians(84), a + math.radians(84), 18)
    return build


def _slope(bm):
    front = [P(*p) for p in curve(SLOPE, 0.08, 0.0)]
    mesh.prism(bm, [*front, P(200, 200), P(200, 100)], -mm(25), mm(25))


def _window(bm):
    c0, c1, r0, r1 = frame.WINDOW
    pts = [(*P(c, r), mm(1.5)) for c, r in ((c0, r0), (c1, r0), (c1, r1), (c0, r1))]
    mesh.prism(bm, mesh.fillet(pts, 0.0, 4), -mm(25), mm(25))


def _room(bm):
    """The gap at the left front that the crane fills."""
    section = HINGE.section([(mm(GROOVE_HALF), 0.0)], mm(-4.0), crane_top(), mm(2.95), slack=mm(0.12))
    mesh.extrude_y(bm, section, Y(238), Y(SIDE_FRONT + 2.0))


def crane_top():
    return math.hypot(mm(GROOVE_HALF) - HINGE.x, Z(GROOVE) - HINGE.z)


def _barrel_hole(bm):
    mesh.cylinder(bm, (0, Y(238), frame.BORE_Z), (0, Y(300), frame.BORE_Z), mm(6.5), 20)


def _hammer_slot(bm):
    c, r = 477.0, 141.0
    arc = [(c + HAMMER_ROOM * math.sin(math.radians(a)), r - HAMMER_ROOM * math.cos(math.radians(a))) for a in (134, 124, 114, 103, 92, 84, 76, 68, 60, 53, 46.6)]
    mesh.prism(bm, [P(*p) for p in ((453.6, 10), (453.6, 44), (456.4, 70), (460, 110), (463, 168), (487, 168), *arc, (521.6, 60), (521.6, 10))], -mm(HAMMER_HALF), mm(HAMMER_HALF))


def _trigger_slot(bm):
    mesh.prism(bm, [P(*p) for p in TRIGGER_SLOT], -mm(TRIGGER_HALF), mm(TRIGGER_HALF))


def _pin_hole(bm):
    mesh.cylinder(bm, (0, Y(415), frame.BORE_Z), (0, Y(424), frame.BORE_Z), mm(1.1), 10)


def build():
    left = _shield(1, SHIELD_R, ((424.6, SHIELD_R), (426, 13.6), (428.4, 11.8), (431.4, 9.9), (435, 8.4), (440, 7.2), (446, 6.2)))
    right = _shield(-1, SHIELD_RIGHT, ((421, SHIELD_RIGHT), (425, 17.3), (430, 16.0), (436, 13.8), (443, 10.8), (450, 7.6), (455, 5.6)))
    body = made("Frame", fuse(_body, _front, left, right), shading.FRAME, 0.2, angle=TURNED, segments=1)
    for cut in (_slope, _barrel_hole, _window, HINGE.round_edge(Y(296), Y(418)), _room, _hammer_slot, _trigger_slot, _pin_hole):
        fine_cut(body, cut)
    polish(body, 33)
