"""The polymer receiver and handguard in one, what shows inside it, and its fittings."""
import math

from weapon_kit import mesh
from weapon_kit.hk_rifle import TURNED, points
from weapon_kit.hk_rifle.furniture import _ring as ring
from weapon_kit.hk_rifle.furniture import at
from weapon_kit.hk_rifle.lower import hollow_pin

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm

# (col, bottom row, bottom corner's x and radius, side's row, radius and half width)
FLAT, ROUND = (20.0, 3.0, 188.0, 8.0, 21.4), (8.0, 16.0, 180.0, 26.0, 20.6)
STATIONS = [(558, 217, FLAT), (621, 216, FLAT), (633, 205, FLAT), (1036.4, 205, FLAT),
            (1075.6, 205, FLAT), (1076.4, 231.5, (19.0, 4.0, 200.0, 8.0, 21.4)),
            (1086, 231.5, (18.6, 4.5, 200.0, 8.0, 21.4)),
            (1110, 220.5, (15.0, 7.0, 192.0, 10.0, 21.0)), (1131, 211, ROUND), (1386, 211, ROUND)]
STEPS = (4, 3, 1, 1, 1, 2)
CREST = [(558, 14.0, 84.0), (1106, 14.0, 84.0), (1108, 9.0, 91.0), (1386, 9.0, 91.0)]
FRONT_LEAN = 0.055  # cols a row: the front face leans back towards the top

PORT = [(868, 139, 2), (1010.5, 139, 1), (1010.5, 190, 5), (868, 190, 5)]
RIM = [(853, 132.5, 1), (1009, 132.5, 0), (1012, 126, 1), (1030.5, 126, 1.5), (1030.5, 200, 7),
       (853, 200, 7)]
RIM_X = mm(24.4)
VENTS = ((1123, 1213), (1250, 1340))
VENT_ROWS = (139.5, 151.0)
SLOT = (1109, 1326, 102, 113)
NOTCH = (1109, 1146, 81.5, 113)
PLATE = (1049, 1105, 161, 180)
WINDOW = (1346, 1373, 102, 112.5)
LUG = (150.0, 194.0)
LUG_X = (-mm(9.5), mm(11.0))
KNUCKLES = ((79.5, 113.0), (184.0, 216.5))
HINGE_BAY = (113.0, 184.0)
CAVITY = (612, 1094)
BOLTS = (P(1148, 173), P(1371, 173))
SCREW, REAR_PIN = P(1103, 193), P(597, 204.5)
PIN_CREASE = 0.6
BOLT_FACE_Y = frame.MUZZLE_Y + frame.BARREL


def _side(col, bottom, low):
    xb, rb, belt, rm, w = low
    crown, corner = at(CREST, col), at(CREST, col, 2)
    upper = frame.UPPER_HALF
    return [(mm(xb), Z(bottom), mm(rb)), (mm(w), Z(belt), mm(rm)), (mm(w), Z(131.5), mm(0.8)),
            (upper, Z(126), mm(0.8)), (upper - mm(0.4), Z(corner), mm(1.5)),
            (mm(crown), Z(78), mm(2.0))]


def _shell(bm):
    rings = [ring(Y(c), _side(c, *rest), STEPS) for c, *rest in STATIONS[:-1]]
    c, *rest = STATIONS[-1]
    for col, inset in ((c, 0.0), (c + 2.5, mm(1.2))):
        side = [(x - inset, z + (inset if i == 0 else -inset if i == 5 else 0), r)
                for i, (x, z, r) in enumerate(_side(c, *rest))]
        rings.append([(x, y + (z - Z(211)) * FRONT_LEAN, z)
                      for x, y, z in ring(Y(col), side, STEPS)])
    mesh.loft(bm, rings)


def _receiver(bm):
    _shell(bm)
    mesh.slab(bm, points(FRAME, RIM), -RIM_X, -mm(19), mm(2.0), steps=2)
    lug = [(Y(566), Z(LUG[1]), 0), (Y(566), Z(LUG[0]), 0), (frame.LUG_END_Y, Z(LUG[0]), mm(2)),
           (frame.LUG_END_Y, Z(LUG[1]), mm(5))]
    mesh.slab(bm, lug, *LUG_X, mm(1.5), steps=1)
    x, y = frame.HINGE
    for top, bottom in KNUCKLES:
        mesh.cylinder(bm, (x, y, Z(bottom)), (x, y, Z(top)), frame.HINGE_R, 16)
        arm = [(y, Z(bottom), 0), (Y(588), Z(bottom), mm(1)), (Y(588), Z(top), mm(1)), (y, Z(top), 0)]
        mesh.slab(bm, arm, x - frame.HINGE_R + mm(0.2), -mm(16), mm(1.0), steps=1)
    for y, z in BOLTS:
        for s in (1, -1):
            mesh.lathe(bm, [(-mm(4), 0), (-mm(4), mm(7.0)), (mm(0.2), mm(7.0)), (mm(1.4), mm(5.6)),
                            (mm(1.4), 0)], (s * frame.GUARD_HALF, y, z), (s, 0, 0), 20)


def _box(bm, c0, c1, r0, r1, x0, x1, r=0.0):
    rect = [(*P(c, w), r) for c, w in ((c0, r1), (c1, r1), (c1, r0), (c0, r0))]
    mesh.prism(bm, mesh.fillet(rect, 0.0, segs=4), x0, x1)


def mag_pocket(bm, top_row, bottom_row):
    """The way through for the magazine, along its lean; its section is the magazine's with
    0.7 mm all round."""
    lean = math.tan(math.radians(frame.MAG_TILT))
    _, y0, z0 = frame.MAG_CATCH
    c = math.cos(math.radians(frame.MAG_TILT))
    rear, front = y0 + mm(0.8) / c, y0 - mm(41.5) / c
    line = [(y - (z0 - Z(row)) * lean, Z(row)) for y, row in
            ((rear, bottom_row), (front, bottom_row), (front, top_row), (rear, top_row))]
    mesh.prism(bm, line, -mm(14.0), mm(14.0))


def _cuts(bm):
    mesh.extrude_y(bm, [(-mm(17.4), Z(201.5)), (mm(17.4), Z(201.5)), (mm(17.4), Z(136)),
                        (mm(14.6), Z(130)), (mm(14.6), Z(86)), (-mm(14.6), Z(86)),
                        (-mm(14.6), Z(130)), (-mm(17.4), Z(136))], Y(CAVITY[0]), Y(CAVITY[1]))
    mesh.cylinder(bm, (0, Y(1088), frame.BORE_Z), (0, Y(1382), frame.BORE_Z), mm(15.5), 28)
    mesh.cylinder(bm, (0, Y(1370), frame.BORE_Z), (0, Y(1395), frame.BORE_Z), mm(8.6), 24)
    mag_pocket(bm, 190, 240)
    mesh.prism(bm, mesh.fillet(points(FRAME, PORT), 0.0, segs=4), -mm(30), -mm(12))
    for c0, c1 in VENTS:
        _box(bm, c0, c1, *VENT_ROWS, -mm(30), mm(30), mm(2.7))
    _box(bm, *SLOT, mm(12), mm(30), mm(1))
    _box(bm, *NOTCH, mm(10.5), mm(30), mm(0.8))
    _box(bm, *PLATE, frame.BODY_HALF - mm(1.8), mm(30), mm(4.2))
    _box(bm, *WINDOW, -mm(30), -frame.UPPER_HALF + mm(3.2), mm(0.8))
    x, y = frame.HINGE
    r0, r1 = HINGE_BAY
    _box(bm, 540, 591, r0 - 0.6, r1 + 0.6, -mm(40), -mm(16.4))
    # the hinge pin's gap down the knuckles, on the outside
    _box(bm, 550.5, 555, 70, 225, x - mm(8), x - frame.HINGE_R + mm(1.2))


def _bolt(bm):
    """The bolt, long enough to close the port."""
    h = mm(16.4)

    def section(y, k):
        side = [(h - k, Z(192) + k, mm(2)), (h - k, Z(141) - k, mm(2))]
        loop = mesh.fillet(side + [(-x, z, r) for x, z, r in reversed(side)], 0.0, segs=2)
        return [(x, y, z) for x, z in loop]
    y0, y1 = Y(800), Y(1001)
    mesh.loft(bm, [section(y0, mm(0.8)), section(y0 - mm(0.8), 0.0), section(y1 + mm(0.8), 0.0),
                   section(y1, mm(0.8))])
    mesh.cylinder(bm, (0, Y(990), frame.BORE_Z), (0, BOLT_FACE_Y + mm(0.3), frame.BORE_Z), mm(10.0), 20)


def _bolt_cuts(bm):
    r, length, x = mm(9.6), mm(9.8), -mm(20.6)
    prof = [(0, 0)] + [(length * (1 - math.cos(a)), r * math.sin(a))
                       for a in (math.radians(90 * k / 6) for k in range(1, 7))] + [(length, 0)]
    mesh.lathe(bm, prof, (x, Y(937.5), Z(163)), (0, -1, 0), 24)
    y, z = P(967, 172)
    mesh.cylinder(bm, (-mm(20), y, z), (-mm(11), y, z), mm(2.0), 12)
    _box(bm, 840, 897, 170.2, 173.4, -mm(20), -mm(14.5))


def _fittings(bm):
    for side in (1, -1):
        for at_ in BOLTS:
            hollow_pin(bm, side, frame.GUARD_HALF + mm(0.6), at_, mm(4.4), mm(1.7))
        hollow_pin(bm, side, frame.BODY_HALF - mm(0.6), SCREW, mm(3.4), mm(1.4))
        hollow_pin(bm, side, frame.BODY_HALF - mm(0.4), REAR_PIN, mm(3.4), mm(1.6))
    c0, c1, r0, r1 = PLATE
    _box(bm, c0 + 1.5, c1 - 1.5, r0 + 1.5, r1 - 1.5, mm(18.8), frame.BODY_HALF - mm(0.7), mm(3.6))
    _box(bm, WINDOW[0] + 5, WINDOW[1] - 9, WINDOW[2] - 1, WINDOW[3] + 1, -frame.UPPER_HALF + mm(1.2),
         -mm(13), 0.0)
    for c in (708, 1002):  # the two nuts a rail screws to
        mesh.box(bm, (-mm(5.5), Y(c + 9.5), Z(81.5)), (mm(5.5), Y(c - 9.5), Z(72.5)))


def _catch(bm):
    """The bolt catch: its button on the receiver and the lever down the housing's side."""
    y, z = P(918, 193)
    face = frame.BODY_HALF
    mesh.lathe(bm, [(-mm(2), 0), (-mm(2), mm(4.8)), (mm(2.4), mm(4.8)), (mm(2.4), mm(3.4)),
                    (mm(1.3), mm(3.4)), (mm(1.3), mm(2.4)), (mm(3.4), mm(2.4)), (mm(3.8), mm(2.0)),
                    (mm(3.8), 0)], (face, y, z), (1, 0, 0), 16)
    side = frame.LOWER_HALF
    lever = [(902, 207, 1), (934, 207, 1), (934, 230, 1.5), (925, 232, 1), (925, 256, 1),
             (911, 256, 1), (911, 232, 1), (902, 230, 1.5)]
    mesh.slab(bm, points(FRAME, lever), side - mm(1), side + mm(3.4), mm(0.8), steps=1)
    for k in range(3):
        row = 240 + 5 * k
        mesh.box(bm, (side + mm(3), Y(923), Z(row + 2)), (side + mm(4.6), Y(913), Z(row)))


def _handle(bm):
    """The cocking handle: a foot in the slot, a folding plate and the finger piece."""
    x = frame.UPPER_HALF
    foot = [(1283, 103, 0.5), (1320, 103, 0.5), (1320, 112, 0.5), (1283, 112, 0.5)]
    mesh.slab(bm, points(FRAME, foot), mm(13), x + mm(1.5), mm(0.4), steps=1)
    plate = [(1278, 94, 2), (1323.5, 91.5, 2), (1323.5, 118, 2), (1278, 116, 2)]
    mesh.slab(bm, points(FRAME, plate), x + mm(0.5), x + mm(4.2), mm(1.2), steps=2)
    y0, y1 = Y(1323), Y(1300)
    rings = []
    for out, grow, slide in ((3.2, 0.0, 0.0), (8.0, 0.2, -0.6), (12.2, 0.0, -1.4),
                             (13.4, -1.2, -1.6)):
        g, s = mm(grow), mm(slide)
        loop = mesh.fillet([(y0 - g + s, Z(117) - g), (y1 + g + s, Z(117) - g),
                            (y1 + g + s, Z(92.5) + g), (y0 - g + s, Z(92.5) + g)], mm(2.4), segs=3)
        rings.append([(x + mm(out), y, z) for y, z in loop])
    mesh.loft(bm, rings)


def _sling(bm):
    """The front sling bracket under the muzzle end, with its loop."""
    plate = [(1354, 196, 1), (1388, 196, 1), (1391, 212, 2), (1386, 244, 3), (1378, 250, 2),
             (1377.5, 267, 1.5), (1353.5, 266, 1.5), (1354.5, 236, 2)]
    mesh.slab(bm, points(FRAME, plate), -mm(4.2), mm(4.2), mm(1.4), steps=2)
    y, z = P(1369, 234)
    r, w, n = mm(9.6), mm(1.7), 8
    prof = [(w * math.cos(2 * math.pi * k / n), r + w * math.sin(2 * math.pi * k / n))
            for k in range(n)]
    mesh.lathe(bm, prof, (0, y, z), (0, 1, 0), 24, closed=True)


def build():
    polymer, steel = shading.POLYMER, shading.STEEL
    made("Receiver", _receiver, polymer, 0.4, segments=1, cut=_cuts)
    made("Bolt", _bolt, shading.CARRIER, 0.2, (0.0, BOLT_FACE_Y, frame.BORE_Z), segments=1,
         cut=_bolt_cuts)
    pins = made("Fittings", _fittings, steel, 0.2, segments=1, angle=TURNED)
    pins.data.set_sharp_from_angle(angle=PIN_CREASE)
    made("BoltCatch", _catch, steel, 0.25, (frame.BODY_HALF, *P(918, 193)), segments=1)
    made("CockingHandle", _handle, polymer, 0.3, (frame.UPPER_HALF, *P(1301, 107.5)), segments=1)
    made("SlingBracket", _sling, steel, 0.3, segments=1)
