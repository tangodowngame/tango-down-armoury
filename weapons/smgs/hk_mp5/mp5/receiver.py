import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, magazine
from .frame import P, Y, Z, mm, px

HALF = mm(18)
TUBE_R = px(8)
ARC_R = Z(37) - frame.TUBE_Z
FRONT_COL, REAR_COL = 178, 425
CHANNEL = (66, 84)
CHANNEL_DEPTH = (mm(3.6), mm(0.9))
CHANNEL_WALL = mm(1.2)
LIP_R = mm(1.2)
END_STEPS = 8
LEFT_CHANNEL = (254, 412)
RIGHT_CHANNEL = (294, 412)
PORT = (240, 290, 69, 85)
BOLT_BORE_R = mm(14.5)
NECK = math.radians(-50)
SIDE_TOP = 64.0
ARC_POINTS = 17
RECESS_COLS = (276, 358)
RECESS_LENGTH = mm(6)
RECESS_R = mm(2.5)
RECESS_DEPTH = mm(1.5)
RECESS_ANGLE = math.radians(-30)


def _arc(a):
    return ARC_R * math.cos(a), frame.TUBE_Z + ARC_R * math.sin(a)


def shoulder():
    (x0, z0), (x2, z2) = _arc(NECK), (HALF, Z(SIDE_TOP))
    x1, z1 = HALF - mm(0.5), z0 - mm(3)
    pts = []
    for k in range(5):
        t = k / 4
        pts.append(((1 - t) ** 2 * x0 + 2 * t * (1 - t) * x1 + t * t * x2,
                    (1 - t) ** 2 * z0 + 2 * t * (1 - t) * z1 + t * t * z2))
    return pts


def recess(col, side=1):
    x, z = _arc(RECESS_ANGLE)
    return (side * x, z), (side * math.cos(RECESS_ANGLE), math.sin(RECESS_ANGLE))
WELL_HALF = mm(15)


def _section(col):
    y = Y(col)
    zb = Z(100)
    up = shoulder()[::-1]
    left = [(HALF - mm(2.4), zb), (HALF - mm(0.9), Z(98.5)), (HALF - mm(0.25), Z(90)),
            (HALF, Z(CHANNEL[1] + 2)), *up]
    right = [(-x, z) for x, z in left]
    pts = left
    for i in range(1, ARC_POINTS - 1):
        t = NECK + (math.pi - 2 * NECK) * i / (ARC_POINTS - 1)
        pts.append(_arc(t))
    pts += right[::-1]
    return [(x, y, z) for x, z in pts]


def _receiver(bm, front=FRONT_COL):
    mesh.loft(bm, [_section(c) for c in (front, REAR_COL)])
    well = mesh.fillet([P(232, 99), P(290, 99), P(290, 140), P(271, 140), P(234, 124)], mm(2))
    mesh.slab(bm, well, -WELL_HALF, WELL_HALF, mm(1.2), steps=2)
    catch = mesh.fillet([P(258, 107), P(268, 107), P(268, 117), P(258, 117)], mm(1.5))
    mesh.slab(bm, catch, WELL_HALF - mm(1), WELL_HALF + mm(1.4), mm(0.5), steps=1)


def _recess_cuts(bm):
    for col in RECESS_COLS:
        for side in (1, -1):
            (x, z), (nx, nz) = recess(col, side)
            c = RECESS_R - RECESS_DEPTH
            cx, cz = x + nx * c, z + nz * c
            y = Y(col)
            mesh.cylinder(bm, (cx, y - RECESS_LENGTH / 2, cz), (cx, y + RECESS_LENGTH / 2, cz),
                          RECESS_R, 8)


def _channel(cols, inset):
    (c0, c1), (r0, r1) = cols, CHANNEL
    half = (Z(r0) - Z(r1)) / 2 - inset
    zm = (Z(r0) + Z(r1)) / 2
    y0, y1 = Y(c0) + inset, Y(c1) - inset
    out = []
    for k in range(END_STEPS + 1):
        a = math.pi / 2 + math.pi * k / END_STEPS
        out.append((y1 - half + half * -math.cos(a), zm + half * math.sin(a)))
    for k in range(END_STEPS + 1):
        a = -math.pi / 2 + math.pi * k / END_STEPS
        out.append((y0 + half + half * -math.cos(a), zm + half * math.sin(a)))
    return out


def _channel_cut(bm, cols, side):
    (top, bottom), zt, zb = CHANNEL_DEPTH, Z(CHANNEL[0]), Z(CHANNEL[1])

    def depth(z):
        return bottom + (top - bottom) * (z - zb) / (zt - zb)
    rings = [[(side * (HALF - depth(z)), y, z) for y, z in _channel(cols, CHANNEL_WALL)]]
    for t in (90, 55, 20):
        a = math.radians(t)
        inset, d = LIP_R * (math.sin(a) - 1), LIP_R * (1 - math.cos(a))
        rings.append([(side * (HALF - d), y, z) for y, z in _channel(cols, inset)])
    rings.append([(side * (HALF + mm(3)), y, z) for _, y, z in rings[-1]])
    mesh.loft(bm, rings if side > 0 else rings[::-1])


def _receiver_cuts(bm):
    _recess_cuts(bm)
    _channel_cut(bm, LEFT_CHANNEL, 1)
    _channel_cut(bm, RIGHT_CHANNEL, -1)
    mesh.cylinder(bm, (0, frame.CHAMBER_Y - mm(4), frame.BORE_Z), (0, Y(405), frame.BORE_Z),
                  BOLT_BORE_R, 24)
    c0, c1, r0, r1 = PORT
    port = mesh.fillet([P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)], mm(2.5))
    mesh.prism(bm, port, -HALF - mm(6), -mm(4))
    front = [(c, r) for c, r in magazine.FRONT if r <= 150]
    rear = [(c, r) for c, r in magazine.REAR if r <= 160]
    outline = [P(front[0][0] + 1.0, 86)] + [P(c, r) for c, r in front] + \
        [P(c, r) for c, r in rear[::-1]] + [P(rear[0][0] - 1.0, 86)]
    mesh.prism(bm, mesh.offset(outline, -mm(1)), -magazine.HALF - mm(1),
               magazine.HALF + mm(1))


def _tube(bm):
    z = frame.TUBE_Z
    length = Y(182) - Y(43)
    mesh.lathe(bm, [(0, 0), (0, TUBE_R - mm(1.2)), (mm(0.8), TUBE_R), (length, TUBE_R),
                    (length, 0)], (0, Y(43), z), (0, 1, 0), 32)


SLOT = (115, 176)
NOTCH = 6.0


def _tube_cuts(bm):
    z = frame.TUBE_Z
    y0, y1 = Y(SLOT[0]), Y(SLOT[1])
    h = mm(2.7)
    slot = mesh.fillet([(y0, z - h), (y1, z - h), (y1, z + mm(7.5)), (y1 - px(NOTCH), z + mm(7.5)),
                        (y1 - px(NOTCH), z + h), (y0, z + h)], mm(1.2), segs=2)
    mesh.prism(bm, slot, mm(2.5), TUBE_R + mm(4))


HANDLE_RAISE, HANDLE_SWEEP = 30.0, 12.0


def _cocking_handle(bm):
    z = frame.TUBE_Z
    y = Y(120)
    mesh.box(bm, (mm(3.5), y - mm(2), z - mm(2)), (mm(9.5), y + mm(2), z + mm(2)))
    elbow = (mm(9), y, z)
    swing = mesh.about(elbow, (0, 0, 1), -HANDLE_SWEEP) @ mesh.about(elbow, (0, 1, 0),
                                                                     -HANDLE_RAISE)
    with mesh.transformed(bm, swing):
        arm = mesh.fillet([(y - mm(2.2), z - mm(2)), (y + mm(2.2), z - mm(2)),
                           (y + mm(2.2), z + mm(2)), (y - mm(2.2), z + mm(2))], mm(1))
        mesh.slab(bm, arm, mm(8.5), mm(19), mm(0.6), steps=1)
        mesh.lathe(bm, [(0, 0), (0, mm(2.4)), (mm(0.8), mm(3.2)), (mm(15.2), mm(3.2)),
                        (mm(16), mm(2.4)), (mm(16), 0)], (mm(20.5), y - mm(8), z),
                   (0, 1, 0), 16)


def _bolt(bm):
    y, z = frame.CHAMBER_Y, frame.BORE_Z
    tail = Y(PORT[1] + 3) - y
    mesh.lathe(bm, [(mm(1.2), 0), (mm(1.2), mm(5.2)), (0, mm(6)), (0, mm(9.5)),
                    (mm(18), mm(9.5)), (mm(18), mm(11.5)), (mm(21), mm(13)),
                    (tail, mm(13)), (tail, 0)], (0, y, z), (0, 1, 0), 16)
    mesh.extrude_y(bm, mesh.radial_block(0, z, math.radians(150), mm(8.6), mm(10.6), mm(3.6)),
                   y + mm(0.3), y + mm(15))
    mesh.lathe(bm, [(0, 0), (0, mm(3)), (mm(7), mm(3)), (mm(7), 0)],
               (-mm(9), y + mm(11), z - mm(3.5)), (0, 0, 1), 8)


def build():
    rec = part("MP5_Receiver", "Base", _receiver, "MP5_Steel")
    rec["rub"] = 0.4
    finish(rec, mm(0.7), segments=2, angle=50, cut=_receiver_cuts)
    tube = part("MP5_CockingTube", "Base", _tube, "MP5_Steel")
    finish(tube, mm(0.5), segments=1, angle=50, cut=_tube_cuts)
    bolt = part("MP5_Bolt", "Base", _bolt, "MP5_Steel", origin=(0.0, frame.CHAMBER_Y, frame.BORE_Z))
    finish(bolt, mm(0.4), segments=1, angle=50)
    handle = part("MP5_CockingHandle", "Base", _cocking_handle, "MP5_Steel",
                  origin=(0.0, Y(120), frame.TUBE_Z))
    handle["rub"] = 1.0
    finish(handle, mm(0.4), segments=2, angle=50)
