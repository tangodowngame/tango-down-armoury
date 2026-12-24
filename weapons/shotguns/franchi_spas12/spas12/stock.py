"""The pistol grip with the folding stock, and the one-piece fixed stock that replaces them.

To fold: add 180 degrees to Stock's X rotation, which turns it about the hinge, and 90 to that of
ButtPlate, its child. The hook stands in the butt plate and swivels about its rod."""
import math

from weapon_kit import hk, mesh
from weapon_kit.shotgun import TURNED, attach, furniture, points

from . import frame, shading
from .frame import FIXED, FRAME, P, Y, Z, fixed, folding, mm

HALF = frame.GRIP_HALF
FRONT_STRAP = [(389, 132), (384.5, 141), (376, 157), (367.5, 176), (361, 197), (357.5, 215),
               (356.8, 232)]
BACK_STRAP = [(330.6, 129), (329.6, 139), (320.6, 152), (308.4, 175), (298.4, 195), (293.8, 210),
              (294.8, 224), (300, 232)]
GRIP = hk.Grip([P(*p) for p in FRONT_STRAP], [P(*p) for p in BACK_STRAP], mm(14.6),
               groove_depth=0.0, swell=mm(1.4), flare=mm(1.8),
               foot=((mm(0.7), mm(0.7)), (mm(2.2), mm(1.3))))
HEAD = [(371, 41.6, 0), (383.5, 101, 0), (393.5, 139, 1), (388, 141.5, 4), (345, 141, 8),
        (331, 133, 8), (330, 123, 8), (322, 115, 10), (310, 108, 10), (303, 97, 10),
        (302.5, 74, 14), (308, 57.5, 9), (320, 51.6, 6), (345, 46, 20)]
RIBS = [((340, 146.6), (368, 148.4)), ((329, 159.4), (361, 161.4)), ((319, 172.4), (356, 174.6)),
        ((312, 185), (350, 187.2)), ((306, 197.6), (347, 200)), ((302, 210.6), (346, 213.4))]
RIB_IN = mm(13.0)
SCREWS = ((359, 125.0), (327, 205.2))
STUD = (316.5, 75.0)
LOOP = [(321, 54), (321.8, 47), (326, 42), (333.5, 40.2), (341, 42), (345.5, 46.5), (346.5, 51)]

ARM_HALF, SHEET = mm(21.4), mm(2.0)
ARM_TOP = [(349.0, 44.0), (200, 89.4), (185, 92), (50, 92)]
ARM_FLOOR = [(50, 131), (183, 131), (200, 127.6), (358, 76.4)]
WEB_END = 286.0
ARM_R = mm(14.6)
HOLES = [(86, 112.6), (116, 112.6), (146, 112.6), (175, 112.6)]
HOLE_R, STUD_HOLE_R = mm(9.2), mm(5.0)
RIDGE_UP = ((336, 55.4), (210, 93.6))
RIDGE_DOWN = ((212, 117.4), (300, 88.6))

PLATE = [(18, 100.5, 1.5), (50, 100, 3), (56, 107, 2), (57.5, 131, 1), (61.5, 134, 1),
         (61.5, 206, 2), (22, 206, 3), (20.2, 198, 4), (21.8, 150, 20)]
PLATE_HALF, PLATE_SHEET = mm(24.4), mm(1.8)
HOOK = [(42, 176), (42, 221), (50, 243), (68, 258.5), (100, 266), (132, 261), (159, 245),
        (176, 222), (180.5, 200), (180, 178.6)]
HOOK_R = mm(6.3)


def Q(c, r):
    """The fixed stock is on another picture (imfdb-05), matched at the receiver's rear."""
    return P(384 + (c - 507) * 0.74, 36.5 + (r - 48) * 0.77)


COMB = ((11, 92), (120, 90.5), (280, 87.5), (345, 82), (400, 73.5), (425, 67.4), (470, 57.5),
        (500, 50))
BELLY = ((11, 284), (60, 275), (140, 249), (200, 222), (250, 196), (290, 179), (330, 166),
         (400, 148), (435, 142), (500, 140))
WIDTH = ((11, 21.5), (120, 20.5), (260, 18.0), (380, 16.4), (440, 16.4), (500, 16.4))
BUTT_COLS = (20, 60, 120, 200, 280, 345, 400, 425, 450)
FIXED_HEAD = [(371, 41.6, 0), (383.5, 101, 0), (393.5, 139, 1), (388, 141.5, 4), (345, 141, 8),
              (331, 133, 8), (326, 118, 8), (326, 60, 8), (330, 51.6, 4), (350, 46, 20)]


def _grip(bm, head):
    mesh.slab(bm, points(FRAME, head), -HALF, HALF, mm(5.0), steps=3)
    GRIP.build(bm)


def _grip_cuts(bm):
    furniture.grip_ribs(bm, [(P(*a), P(*b)) for a, b in RIBS], RIB_IN)


def _fittings(bm):
    for at in SCREWS:
        half = HALF if at[1] < 140 else mm(15.9)
        for side in (1, -1):
            hk.pin_head(bm, side, half - mm(0.6), *P(*at), r=mm(3.6), proud=mm(1.8), segs=14)
    _sling_loop(bm)


def _sling_loop(bm):
    pts = mesh.resample(mesh.fillet([P(*p) for p in LOOP], mm(8), 5, closed=False), 15)
    mesh.sweep(bm, [(0.0, y, z) for y, z in pts], mm(1.6), 8)


def _pin(bm):
    """The hinge pin, its washers against the grip and its dished heads, and the sprung stud that
    locks the arm open."""
    y, z = frame.HINGE
    face = ARM_HALF - HALF
    washer = face - SHEET + mm(0.8)
    for side in (1, -1):
        mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(9.0)), (washer, mm(9.0)), (washer, mm(5.0)),
                        (face + mm(1.3), mm(5.0)), (face + mm(1.3), mm(7.0)),
                        (face + mm(2.6), mm(7.0)), (face + mm(3.0), mm(6.2)),
                        (face + mm(2.0), mm(4.6)), (face + mm(2.0), mm(2.6)),
                        (face + mm(1.2), 0.0)],
                   (side * (HALF - mm(1.0)), y, z), (side, 0, 0), 20)
        hk.pin_head(bm, side, HALF, *P(*STUD), r=mm(3.8), proud=mm(3.6), segs=14)


def _arm_outline():
    """The arm in side view, round about the hinge."""
    y, z = frame.HINGE
    up, down = [P(*p) for p in ARM_TOP], [P(*p) for p in ARM_FLOOR]
    n = 10
    turn = [math.radians(-112 - 180 * k / n) for k in range(n + 1)]
    arc = [(y + ARM_R * math.cos(a), z + ARM_R * math.sin(a)) for a in turn]
    return up[1:] + down[:-1] + arc


def _arm(bm):
    mesh.slab(bm, _arm_outline(), -ARM_HALF, ARM_HALF, mm(1.2), steps=2)
    for side in (1, -1):
        face = ARM_HALF - mm(0.6)
        y, z = frame.HINGE
        mesh.lathe(bm, [(0.0, mm(9.6)), (mm(1.4), mm(10.4)), (mm(1.8), mm(11.4)),
                        (mm(1.4), mm(12.4)), (0.0, mm(13.2))],
                   (side * face, y, z), (side, 0, 0), 24, closed=True)
        x0, x1 = sorted((side * face, side * (face + mm(1.8))))
        mesh.slab(bm, _ridge(), x0, x1, mm(0.8), steps=1)


def _ridge():
    a, b = P(*RIDGE_UP[0]), P(*RIDGE_UP[1])
    c, d = P(*RIDGE_DOWN[0]), P(*RIDGE_DOWN[1])
    y, z = (b[0] + c[0]) / 2, (b[1] + c[1]) / 2
    r = math.hypot(b[0] - y, b[1] - z)
    a0 = math.atan2(b[1] - z, b[0] - y)
    arc = [(y + r * math.cos(a0 - math.pi * k / 8), z + r * math.sin(a0 - math.pi * k / 8))
           for k in range(9)]
    return mesh.strip([a] + arc + [d], mm(3.6))


def _arm_cuts(bm):
    inner = ARM_HALF - SHEET
    room = [P(*p) for p in ((30, 80), (30, 131), (183, 131), (200, 127.6), (WEB_END, 99.7))]
    room = [(y, z + SHEET) if i else (y, z) for i, (y, z) in enumerate(room)]
    room += [P(WEB_END, 125), P(380, 125), P(380, 30), P(200, 30)]
    mesh.prism(bm, room, -inner, inner)
    for at in HOLES:
        _through(bm, at, HOLE_R, 24)
    _through(bm, STUD, STUD_HOLE_R, 16)
    y, z = frame.HINGE
    mesh.cylinder(bm, (-mm(30), y, z), (mm(30), y, z), mm(5.4), 16)


def _through(bm, at, r, segs):
    y, z = P(*at)
    mesh.cylinder(bm, (-mm(30), y, z), (mm(30), y, z), r, segs)


def _plate(bm):
    mesh.slab(bm, points(FRAME, PLATE), -PLATE_HALF, PLATE_HALF, mm(2.4), steps=2)
    for at in ((33, 109), (48, 108.4)):
        for side in (1, -1):
            hk.pin_head(bm, side, PLATE_HALF, *P(*at), r=mm(3.9), proud=mm(1.4), segs=14)
    mesh.cylinder(bm, (0, Y(HOOK[0][0]), Z(204)), (0, Y(HOOK[0][0]), Z(180)), HOOK_R + mm(2.4), 20)


def _plate_cuts(bm):
    inner = PLATE_HALF - PLATE_SHEET
    room = [P(*p) for p in ((21.4, 80), (24.8, 150), (23.4, 203.4), (80, 203.4), (80, 80))]
    mesh.prism(bm, room, -inner, inner)
    _through(bm, (31, 125), mm(3.6), 14)
    y = Y(HOOK[0][0])
    mesh.cylinder(bm, (0, y, Z(215)), (0, y, Z(174)), HOOK_R + mm(0.15), 20)


def _hook(bm):
    line = mesh.fillet([P(*p) for p in HOOK], mm(60), 10, closed=False)
    pts = mesh.resample(line, 40)
    mesh.sweep(bm, [(0.0, y, z) for y, z in pts], HOOK_R, 14)


def _fixed(bm):
    mesh.slab(bm, points(FRAME, FIXED_HEAD), -HALF, HALF, mm(5.0), steps=3)
    GRIP.build(bm)
    furniture.butt(bm, [_butt(c) for c in reversed(BUTT_COLS)])


def _butt(col, grow=0.0):
    f = furniture.at
    half = mm(f(WIDTH, col, 1)) + grow
    y, comb = Q(col, f(COMB, col, 1))
    floor = Q(col, f(BELLY, col, 1))[1]
    return y, floor - grow, comb + grow, half, half * 0.8, half * 0.72


def _pad(bm):
    seam, heel = Q(20.8, 0)[0], Q(11, 0)[0]
    rings = []
    for y, grow in ((seam, 0.0), (seam + mm(0.5), mm(0.5)), (heel - mm(2.4), mm(0.5)),
                    (heel - mm(0.7), -mm(0.4)), (heel, -mm(2.4))):
        _, *rest = _butt(20, grow)
        rings.append((y, *rest))
    furniture.butt(bm, rings)


def build():
    furn, steel, sheet = shading.FURNITURE, shading.STEEL, shading.SHIELD
    folding("Grip", lambda bm: _grip(bm, HEAD), furn, 0.4, segments=1, cut=_grip_cuts)
    folding("GripFittings", _fittings, steel, 0.2, segments=1)
    folding("StockPin", _pin, steel, 0.2, (0.0, *frame.HINGE), angle=TURNED)
    arm = folding("Stock", _arm, sheet, 0.3, (0.0, *frame.HINGE), merge=mm(0.15), sharp=35,
                  segments=1, cut=_arm_cuts)
    plate = folding("ButtPlate", _plate, sheet, 0.3, (0.0, *frame.BUTT_HINGE), segments=1,
                    cut=_plate_cuts)
    hook = folding("ButtHook", _hook, sheet, 0.6, (0.0, Y(HOOK[0][0]), Z(204)), segments=1)
    attach(plate, arm)
    attach(hook, plate)
    fixed("FixedStock", _fixed, furn, 0.4, segments=1, cut=_grip_cuts)
    fixed("FixedPad", _pad, shading.RUBBER, 0.3, segments=1)
    fixed("FixedFittings", _fittings, steel, 0.2, segments=1)
