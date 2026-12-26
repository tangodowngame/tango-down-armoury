"""The steel action and what moves on it: the top lever, the two triggers and the safety."""
import math

from weapon_kit import mesh
from weapon_kit.mesh import Vector

from . import barrels, frame, shading
from .frame import BORE_Z, BREECH_Y, HALF, KNUCKLE, PIN, P, line, made, mm, pts

# (col, top row, floor row, half width in mm)
BODY = [(302, 35.6, 70.8, 22.0), (310, 33.8, 70.2, 22.3), (318, 31.8, 69.6, 22.5), (326, 30.0, 69.0, 22.5), (334, 28.6, 68.4, 22.5),
        (346, 28.0, 67.4, 22.5), (384, 28.0, 63.6, 22.5), (402, 28.0, 61.9, 22.5)]
FLOOR_R = mm(6.0)
# where the wood meets the steel, from the top down
JOINT = [(310.6, 23.0), (311.4, 28.0), (313.0, 31.6), (315.8, 34.4), (319.3, 37.7), (322.0, 41.2), (323.5, 46.0), (323.6, 50.5), (322.6, 55.5),
         (320.6, 61.5), (318.6, 66.5), (317.0, 72.5)]
TABLE = P(384.0, 41.3)[1]
SLOT = mm(7.6)
BOSS = [(334.5, 20.6, 0), (340, 18.4, 3), (345, 17.35, 0), (345, 40, 0), (334.5, 40, 0)]
BOSS_HALF = mm(9.0)
FENCE = mm(13.0), mm(4.2), mm(11.0)  # radius, straight part, whole depth

TANG = [(337, 25.4), (325, 27.6), (315, 29.9), (306, 32.4), (298, 35.3), (290, 38.4), (280, 42.4), (268, 47.4), (260, 51.0), (256.5, 53.6)]
PLATE = [(335.0, 66.6), (331.0, 70.4), (320, 72.0), (309, 74.2), (300, 76.1), (285, 79.7), (270, 83.2), (258, 87.0), (248.5, 90.6)]
BOW = [(326, 69.4), (330.6, 70.7), (334.4, 74.2), (337.2, 79.4), (338.7, 85.6), (338.6, 92.0), (336.4, 97.2), (332.0, 101.0), (325.6, 103.5),
       (317.5, 104.8), (308.5, 105.0), (299.6, 104.2), (291.6, 102.1), (285.4, 98.6), (281.2, 94.0), (278.3, 89.0), (275.0, 85.2),
       (270.6, 82.6), (265, 82.4)]
SPUR = [(281.6, 94.8), (280.5, 91), (280.0, 87), (280.2, 83.6)]
FRONT = [(314.6, 65), (314.8, 71), (312.0, 77), (309.7, 83), (308.8, 89), (309.4, 94.5), (311.0, 99.2)]
REAR = [(300.5, 69), (297.2, 75), (292.8, 79.4), (289.3, 84), (287.8, 88.8), (288.0, 93), (289.3, 96.8)]
BLADE = [mm(w) for w in (6.0, 5.0, 3.9, 3.1, 2.7, 2.4, 1.7)]
SHOE = mm(3.0)
OFFSET = mm(3.4)
PULL = 11.0

LEVER_TOP = [(337, 20.9), (333, 21.5), (326, 23.7), (320, 25.7), (312, 28.7), (306, 31.0), (302, 31.0), (298, 29.6), (294.5, 28.3), (291.5, 28.6),
             (289.6, 31.4), (288.9, 36.0)]
SAFETY_COL = 278.0
SAFETY_SLIDE = mm(5.0)


def curve(points, n):
    """A smooth line through (y, z) points: evenly divided into n, or with one point between each two."""
    p = [Vector(q) for q in points]
    p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(12 if n else 2):
            t = k / (12 if n else 2)
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return mesh.resample([*out, p[-2]], n) if n else [tuple(q) for q in (*out, p[-2])]


def row_at(points, col):
    points = sorted(points)
    for (a, u), (b, v) in zip(points, points[1:]):
        if col <= b:
            return u + (v - u) * (max(col, a) - a) / (b - a)
    return points[-1][1]


def joint(shift):
    """The line where wood meets steel, moved back by `shift`."""
    return [(y + shift, z) for y, z in curve(line(JOINT), 26)]


def _body(bm):
    mesh.loft(bm, [mesh.rounded_rect(P(c, 40)[0], mm(h), P(c, f)[1], P(c, t)[1], FLOOR_R, mm(10), 5) for c, t, f, h in BODY])
    mesh.slab(bm, pts(BOSS), -BOSS_HALF, BOSS_HALF, mm(2.6), steps=3)
    r, straight, deep = FENCE
    arc = [(straight + (deep - straight) * math.sin(a), r * math.cos(a)) for a in (math.pi / 2 * k / 8 for k in range(9))]
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1), 0.0), (-mm(1), r), *arc[:-1], (deep, 0.0)], (side * barrels.spacing(0), BREECH_Y, BORE_Z), (0, 1, 0), 44)


def _planes(bm):
    """The breech face with the table in front of it, and the round front that the barrels hinge about."""
    y = BREECH_Y - mm(90)
    mesh.box(bm, (-mm(60), y, TABLE), (mm(60), BREECH_Y, BORE_Z + mm(60)))
    arc = [(PIN[0] - KNUCKLE * math.sin(a), PIN[1] + KNUCKLE * math.cos(a)) for a in (math.radians(150) * k / 20 for k in range(21))]
    mesh.prism(bm, [(PIN[0], PIN[1] + mm(40)), *arc, (arc[-1][0], PIN[1] - mm(40)), (y, PIN[1] - mm(40)), (y, PIN[1] + mm(40))], -mm(60), mm(60))


def _wood_line(bm):
    back = P(280, 40)[0]
    mesh.prism(bm, [*joint(0.0), (back, P(280, 90)[1]), (back, P(280, 10)[1])], -mm(60), mm(60))


def _action_cuts(bm):
    """The slot for the barrels' lumps, the firing pins in the breech, and the lever's round seat."""
    y, z = PIN
    mesh.box(bm, (-SLOT, y - mm(11.0), z - mm(6.2)), (SLOT, y + mm(39.3), TABLE + mm(5)))
    for side in (1, -1):
        x = side * barrels.spacing(0)
        mesh.lathe(bm, [(-mm(4), 0.0), (-mm(4), mm(1.5)), (mm(4.5), mm(1.5)), (mm(5), 0.0)], (x, BREECH_Y, BORE_Z), (0, 1, 0), 14)
        mesh.lathe(bm, [(-mm(4), mm(5.0)), (-mm(4), mm(5.7)), (mm(1.3), mm(5.6)), (mm(1.3), mm(5.1))], (x, BREECH_Y, BORE_Z), (0, 1, 0), 28,
                   closed=True)
    ly, lz = frame.LEVER_AT
    mesh.cylinder(bm, (0, ly, P(329, 26.9)[1]), (0, ly, lz + mm(20)), mm(7.1), 28)


def _hinge(bm):
    mesh.cylinder(bm, (-SLOT - mm(2), *PIN), (SLOT + mm(2), *PIN), mm(5.0), 28)


def _tang(bm):
    top = line(TANG)
    rings = []
    for k, (y, z) in enumerate(top):
        h = (7.4, 7.2, 6.8, 6.3, 5.9, 5.6, 5.4, 5.2, 4.6, 2.6)[k]
        rings.append([(x * mm(h), y, z + dz) for x, dz in ((-1, -mm(6)), (1, -mm(6)), (1, -mm(0.9)), (0.8, -mm(0.3)), (0.3, 0.0), (-0.3, 0.0),
                                                           (-0.8, -mm(0.3)), (-1, -mm(0.9)))])
    mesh.loft(bm, rings)


def _plate(bm):
    rings = []
    for k, (y, z) in enumerate(line(PLATE)):
        h = (7.0, 7.6, 7.6, 7.6, 7.6, 7.4, 6.2, 5.0, 2.6)[k]
        rings.append([(x * mm(h), y, z + dz) for x, dz in ((-1, mm(5)), (1, mm(5)), (1, mm(0.8)), (0.86, 0.0), (-0.86, 0.0), (-1, mm(0.8)))])
    mesh.loft(bm, rings)


def _plate_cuts(bm):
    for x, c0, c1 in ((-OFFSET, 304.5, 321.5), (OFFSET, 284.5, 303.0)):
        mesh.box(bm, (x - SHOE - mm(0.45), P(c1, 60)[0], P(c1, 92)[1]), (x + SHOE + mm(0.45), P(c0, 60)[0], P(c0, 60)[1]))


def _ribbon(bm, points, thick, halves):
    """A strap bent along a side view line, flat across the gun, with its corners taken off."""
    p = [Vector(q) for q in points]
    rings = []
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        n, t = Vector((-d.y, d.x)), thick / 2
        h, c = halves[i], thick * 0.3
        ring = [(h, t - c), (h - c, t), (-h + c, t), (-h, t - c), (-h, c - t), (c - h, -t), (h - c, -t), (h, c - t)]
        rings.append([(x, *(q + n * s)) for x, s in ring])
    mesh.loft(bm, rings)


def _guard(bm):
    n = 56
    middle = [mm(3.6 + 1.9 * math.sin(math.pi * min(1.0, max(0.0, (k / (n - 1) - 0.04) / 0.9))) ** 0.7) for k in range(n)]
    _ribbon(bm, curve(line(BOW), n), mm(2.1), middle)
    m = 8
    _ribbon(bm, curve(line(SPUR), m), mm(1.5), [mm(3.6 - 1.2 * k / (m - 1)) for k in range(m)])


def _blade(points, x):
    def blade(bm):
        steps = 22
        at = [Vector((i / (len(BLADE) - 1), w)) for i, w in enumerate(BLADE)]
        widths = [mesh.resample([tuple(a) for a in at], steps)[k][1] for k in range(steps)]
        mesh.slab(bm, mesh.strip(curve(line(points), steps), widths), x - SHOE, x + SHOE, mm(0.8), steps=2)
    return blade


def _lever(bm):
    """Round over its spindle, a slim arm down the tang, and a thumb piece that stands up at the end."""
    ly = frame.LEVER_AT[0]
    r = mm(6.6)
    stations = []
    for a in (0, 25, 45, 65, 90, 115, 135):
        stations.append((ly - r * math.cos(math.radians(a)), max(mm(0.9), r * math.sin(math.radians(a)))))
    arm = [(318, 4.3), (312, 4.0), (306.5, 4.1), (303, 4.6), (300, 5.4), (297, 6.2)]
    thumb = [(294.3 - 5.6 * math.sin(math.radians(a)), 6.5 * math.cos(math.radians(a)) ** 0.8) for a in (0, 18, 34, 48, 60, 70, 78)]
    for col, h in arm + thumb:
        stations.append((P(col, 30)[0], mm(h)))
    rings = []
    for y, h in stations:
        col = frame.GRIP_COL - y / frame.px(1)
        top = P(col, row_at(LEVER_TOP, col))[1]
        low = P(col, row_at(TANG, col) - 0.45)[1]
        low = min(low, top - mm(1.0))
        c = min(mm(1.0), h * 0.45, (top - low) * 0.45)
        rings.append([(-h, y, low), (h, y, low), (h, y, top - c), (h - c * 0.3, y, top - c * 0.3), (h - c, y, top), (-h + c, y, top),
                      (-h + c * 0.3, y, top - c * 0.3), (-h, y, top - c)])
    mesh.loft(bm, rings)


def _safety(bm):
    """A ridged slide on the tang behind the lever."""
    y0, z0 = P(SAFETY_COL, row_at(TANG, SAFETY_COL))
    y1, z1 = P(SAFETY_COL - 6, row_at(TANG, SAFETY_COL - 6))
    along = Vector((y1 - y0, z1 - z0)).normalized()
    up = Vector((-along.y, along.x))
    if up.y < 0:
        up = -up
    profile = [(-6.6, -1.0), (-6.6, 0.7), (-5.6, 1.9)]
    for k in range(5):
        x = -4.6 + 2.0 * k
        profile += [(x, 1.9), (x + 0.5, 1.2), (x + 1.0, 1.9)]
    profile += [(5.6, 1.9), (6.6, 0.7), (6.6, -1.0)]
    mesh.prism(bm, [tuple(Vector((y0, z0)) + along * mm(a) + up * mm(b)) for a, b in profile], -mm(3.7), mm(3.7))


def build():
    steel = shading.ACTION
    made("Action", _body, steel, 0.3, merge=mm(0.06), sharp=33, first=(_planes, _wood_line), cut=_action_cuts)
    made("HingePin", _hinge, shading.BRIGHT, 0.3, (0.0, *PIN), angle=60, segments=1)
    made("TopTang", _tang, steel, 0.25, angle=179.0)
    made("TriggerPlate", _plate, steel, 0.25, segments=1, cut=_plate_cuts)
    made("TriggerGuard", _guard, shading.DARK, 0.2, angle=179.0)
    made("TriggerFront", _blade(FRONT, -OFFSET), shading.TRIGGER, 0.2, (-OFFSET, *P(*FRONT[0])), angle=179.0)
    made("TriggerRear", _blade(REAR, OFFSET), shading.TRIGGER, 0.2, (OFFSET, *P(*REAR[0])), angle=179.0)
    made("TopLever", _lever, shading.DARK, 0.3, (0.0, *frame.LEVER_AT), angle=40, segments=1)
    y, z = P(SAFETY_COL, row_at(TANG, SAFETY_COL))
    made("Safety", _safety, shading.DARK, 0.2, (0.0, y, z), angle=40, segments=1)
