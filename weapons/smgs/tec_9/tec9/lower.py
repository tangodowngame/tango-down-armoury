"""The black plastic lower, moulded in one: a trough the tube lies in, the magazine housing, the trigger
guard and the grip."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import fuse, plan
from weapon_kit.shapes import across, lerp_line

from . import frame, shading
from .frame import BORE_Z, MAG_AT, SIDE, TUBE, P, Y, Z, made, mm, pts

RAIL = 21.6  # half widths in mm; both side pictures hide them, so they are judged from the tube and magazine
FRONT_HALF = 14.2
FRONT_COL, REAR_COL = 249.5, 724.0

# the trough's edge, (col, row): level, then up beside the tube's rear end
EDGE = ((249.5, 88.0), (634, 88.0), (641, 87.0), (649, 83.6), (700, 57.6), (708, 54.4), (716, 53.6), (724, 54.2))
FOOT = ((249.5, 146.0), (251.5, 153.0), (255.5, 158.8), (261.0, 161.8), (690, 161.8), (700, 157.2), (712, 155.8), (718, 153.6), (721.5, 150.0), (724, 144.5))
# where the sloping side meets the flat one
SLOPE = ((249.5, 134.0), (321.4, 134.0), (322.0, 131.0), (395, 118.5), (724, 118.5))
STATIONS = (249.5, 251.5, 255.5, 261.0, 321.0, 322.0, 395, 634, 641, 649, 675, 700, 708, 716, 720, 722.6, 724)
NARROWER = ((716, 0.0), (720, 0.5), (722.6, 1.7), (724, 3.4))  # the rear corners, mm taken off each side
TAIL = 5.5  # columns the upper half reaches further back

WELL = (308.0, 409.0)  # columns at its front and back
WELL_FOOT = 268.2
LIP = ((250.5, 0.0), (253.0, 0.35), (254.6, 1.5), (257.2, 2.25), (262.8, 2.35), (266.4, 1.6), (WELL_FOOT, 0.2))
# up inside the body its front corner draws back
SHOULDER = ((151, 0.0, 5.6), (143, 3.2, 4.6), (136, 7.8, 2.8), (131, 12.5, 1.2))
INNER = (Y(320.6), Y(400.6), mm(11.7))

POST = ((402, 156, 0), (450, 156, 0), (447, 162.2, 0), (440.5, 164.8, 0), (435, 169.6, 0), (431.2, 176, 0), (429.6, 184, 0), (429.4, 222, 0), (431, 227.4, 0), (434.8, 231.2, 0), (440, 233, 0),
        (440, 240, 0), (429.6, 242, 0), (429.6, 256, 0), (402, 256, 0))
POST_HALF, POST_LIP = mm(6.4), (404.0, 437.4, 6.4)
GUARD = ((402, 232.2, 0), (584, 232.2, 0), (584, 243.4, 0), (402, 243.4, 0))
CORNER = ((523.6, 146, 0), (524.4, 161.4, 0), (529.5, 166, 0), (533, 173, 0), (546.4, 214, 0), (547.4, 221, 0), (545.8, 227, 0), (541.6, 231.4, 0), (532, 233.0, 0), (532, 242.4, 0),
          (553, 243.6, 0), (558, 247.4, 0), (561.6, 254, 0), (566, 264, 0), (590, 264, 0), (590, 146, 0))

# the grip, station by station: front (col, row), back (col, row), half width, front and back radii in mm
GRIP = ((524, 150, 700, 150, 13.8, 6, 8), (529.6, 164.5, 681, 163.2, 14.3, 7, 9), (533.6, 175, 667, 174.8, 14.5, 7.5, 9.5), (537.6, 187, 661.4, 186.5, 14.6, 8, 10),
        (541.6, 199, 660.2, 198.5, 14.6, 8, 10), (545.4, 210, 664.6, 209.5, 14.7, 8, 10), (550.4, 224, 674.4, 224, 14.9, 8, 10), (557, 243, 686.2, 245.5, 15.2, 8, 10), (565.4, 264, 698.8, 270.5, 15.4, 8, 10),
        (578, 295.4, 714.3, 303, 15.5, 8, 10), (592.6, 331.5, 729.6, 336, 15.5, 8, 10), (604.6, 361.6, 739.8, 361.4, 15.5, 8, 10), (610.8, 379, 743, 373.6, 15.6, 7.6, 9.6),
        (608.4, 388, 743, 378.4, 16.1, 7.4, 9.4), (609.2, 394.4, 741.4, 382.6, 16.0, 7, 9), (614.6, 399.6, 736.6, 385.6, 14.6, 5.6, 7.6))

WEB = ((262, 154, 0), (273.6, 162.8, 0), (309, 198, 0), (318, 198, 0), (318, 154, 0))
BOSS = ((266.4, 124.0), (266.4, 142.5), (293.8, 142.5), (293.8, 124.0))  # the flat the front pin comes out on
PIN_BOSS = (P(414.4, 188.0), mm(6.05), mm(7.8))
# pins through both sides: middle, radius, half length in mm
PINS = ((P(280, 136), 3.0, 16.3), (P(421.5, 127.5), 2.95, 15.7), (frame.TRIGGER, 1.95, 15.7), (frame.CATCH_PIN, 1.6, 7.4))
SERIAL = (442.6, 127.4, 485.2, 146.6)
PLATE = (446.4, 131.8, 482.0, 142.4)
BACK = ((712, 70, 0), (720, 66.5, 0), (729.6, 66.2, 0), (735.6, 69.6, 0), (738.8, 74.6, 0), (739.6, 80, 0), (739.6, 130.4, 0), (724.4, 145.4, 0), (712, 145.4, 0))


def _section(col):
    top, foot, meet = (lerp_line(line, col) for line in (EDGE, FOOT, SLOPE))
    s = FRONT_HALF if col < 321.5 else SIDE * 1000
    off = lerp_line(NARROWER, col)
    drop = 161.8 - foot
    line = [(0.0, top), (RAIL - 2.3, top), (RAIL - 1.0, top + 0.9), (RAIL - 0.2, top + 3.0), (RAIL, top + 5.4), (RAIL, 98.4), (RAIL - 0.35, 101.4), (RAIL - 1.4, 104.0),
            (s + (20.0 - s) * 0.52, 109.0), (s + (20.0 - s) * 0.16, 104.5 + (meet - 104.5) * 0.76), (s, meet),
            (s, 150.6 - drop), (s - 0.7, 155.6 - drop), (s - 2.4, 159.6 - drop), (s - 4.8, foot), (0.0, foot)]
    half = [(max(0.0, x - off) if x else 0.0, r) for x, r in line]
    back = max(0.0, min(1.0, (col - 700) / 24.0)) * TAIL
    points = half + [(-x, r) for x, r in reversed(half[1:-1])]
    return [(mm(x), Y(col + (back if r < 102 else 0.0)), Z(r)) for x, r in points]


def _body(bm):
    mesh.loft(bm, [_section(c) for c in STATIONS])


def _back(bm):
    """The block that closes the trough behind the tube."""
    mesh.slab(bm, [p[:2] for p in pts(BACK)], -mm(11.5), mm(11.5), mm(1.6), steps=2)


def _housing(bm):
    y0, y1 = Y(WELL[0]), Y(WELL[1])
    rings = [plan(y0 - mm(k), y1 + mm(k), SIDE + mm(k), mm(5.6 + k), mm(4.4 + k), Z(row), 4) for row, k in reversed(LIP)]
    rings += [plan(y0 + mm(k), y1, SIDE, mm(r), mm(4.4), Z(row), 4) for row, k, r in SHOULDER]
    rings.append(plan(y0 + mm(16), y1 - mm(1), SIDE - mm(2.5), mm(1), mm(3), Z(127), 4))
    mesh.loft(bm, rings)


def _post(bm):
    mesh.slab(bm, [p[:2] for p in pts(POST)], -POST_HALF, POST_HALF, mm(1.2), steps=2)


def _post_lip(bm):
    c0, c1, half = POST_LIP
    rings = [plan(Y(c0), Y(c1) + mm(k - 2.35), mm(half + k), mm(1), mm(5.2 + k), Z(row - 0.9), 4) for row, k in reversed(LIP)]
    mesh.loft(bm, rings)


def _post_boss(bm):
    at, r, half = PIN_BOSS
    mesh.lathe(bm, [(0, r - mm(0.6)), (mm(0.6), r), (2 * half - mm(0.6), r), (2 * half, r - mm(0.6))], (-half, *at), (1, 0, 0), 28)


def _web(bm):
    """The brace between the trough and the front of the housing."""
    mesh.slab(bm, [p[:2] for p in pts(WEB)], -mm(4.6), mm(4.6), mm(0.9), steps=1)


def _guard(bm):
    mesh.slab(bm, [p[:2] for p in pts(GUARD)], -mm(7.2), mm(7.2), mm(2.2), steps=3)


def _corner(bm):
    """Fills in round the guard's rear corners, in front of the grip."""
    mesh.slab(bm, [p[:2] for p in pts(CORNER)], -mm(7.0), mm(7.0), mm(1.7), steps=2)


def _grip(bm):
    rings = []
    for c0, r0, c1, r1, half, front, back in GRIP:
        y0, y1, z0, z1 = Y(c0), Y(c1), Z(r0), Z(r1)
        rings.append(plan(y0, y1, mm(half), mm(front), mm(back), lambda y, a=(y0, y1, z0, z1): a[2] + (a[3] - a[2]) * (y - a[0]) / (a[1] - a[0]), 4))
    mesh.loft(bm, rings)


def _bosses(bm):
    (c0, r0), (_, r1), (c1, _), _ = BOSS
    y0, y1, z = Y(c0), Y(c1), Z(r1)
    r = (y1 - y0) / 2
    line = [(y0, Z(r0)), *[(y0 + r - r * math.cos(a), z - r * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))], (y1, Z(r0))]
    mesh.slab(bm, line, -mm(16.6), mm(16.6), mm(0.5), steps=1)


def _trough(bm):
    n = Y(716.4) - Y(240)
    r = TUBE + mm(0.2)
    mesh.lathe(bm, [(0, r), (n - mm(3.4), r), (n - mm(1.6), mm(17.2)), (n - mm(0.5), mm(14.5)), (n, mm(11.2))], (0, Y(240), BORE_Z), (0, 1, 0), 36)


def _well(bm):
    y0, y1, half = INNER
    rings = [(Z(WELL_FOOT) - mm(1), 1.2), (Z(WELL_FOOT) + mm(1.2), 0.0), (Z(108), 0.0)]
    mesh.loft(bm, [plan(y0 - mm(k), y1 + mm(k), half + mm(k), mm(2.6), mm(1.8), z, 3) for z, k in rings])


def _slots(bm):
    mesh.box(bm, (-mm(3.7), Y(486.5), Z(166)), (mm(3.7), Y(513), Z(120)))
    mesh.box(bm, (-mm(3.9), Y(412.4), Z(272)), (mm(3.9), Y(433), Z(243)))
    for at, r, half in PINS:
        for s in (1, -1):
            across(bm, at, mm(r + 0.18), s * mm(half - 4), s * mm(half + 4), 14)
    c0, r0, c1, r1 = SERIAL
    mesh.box(bm, (SIDE - mm(1.9), Y(c0), Z(r1)), (SIDE + mm(3), Y(c1), Z(r0)))


def _pins(bm):
    for at, r, half in PINS:
        e = mm(0.3)
        mesh.lathe(bm, [(0, mm(r) - e), (e, mm(r)), (mm(2 * half) - e, mm(r)), (mm(2 * half), mm(r) - e)], (-mm(half), *at), (1, 0, 0), 14)


def _serial(bm):
    c0, r0, c1, r1 = PLATE
    mesh.box(bm, (SIDE - mm(3.5), Y(c0), Z(r1)), (SIDE - mm(0.45), Y(c1), Z(r0)))


def build():
    made("Lower", fuse(_body, _back, _housing, _post, _post_lip, _post_boss, _web, _corner, _guard, _grip, _bosses), shading.POLYMER, 0.35, angle=48, segments=1,
         first=(_trough, _well), cut=_slots)
    made("Pins", _pins, shading.PINS, 0.2, angle=179, segments=1)
    made("SerialPlate", _serial, shading.PINS, 0.2, angle=50, segments=1)
