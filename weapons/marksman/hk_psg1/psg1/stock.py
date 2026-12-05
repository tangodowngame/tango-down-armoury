import bisect

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import P, Y, Z, mm

TOP = [(47, 99), (196, 97), (225, 97), (240, 92), (254, 86), (264, 79), (272, 70), (280, 70)]
FLOOR = [(47, 234), (160, 227), (167, 225), (171, 221), (173, 210), (174, 190), (178, 180),
         (191, 170), (224, 152), (254, 138), (280, 138)]
HALF = [(47, 24.0), (165, 23.0), (200, 18.0), (240, 17.0), (262, 19.0), (280, 20.0)]
COLS = [47, 60, 80, 100, 120, 140, 160, 167, 171, 173, 174, 178, 184, 191, 200, 210, 225,
        232, 240, 247, 254, 259, 264, 268, 272, 276, 280]
BUTT = [(5, 91, 3), (47, 96, 3), (48, 235, 3), (6, 241, 3), (11, 215, 30), (14, 180, 60),
        (14, 140, 60), (12, 110, 30)]
CHEEK = [(50, 100, 0), (50, 87, 4), (56, 85, 6), (186, 84, 6), (193, 89, 4), (194, 100, 0)]
CHEEK_FLOOR_ROW = 104.0
SLOT = (139.0, 149.0, 119.0, 152.0)
SLOT_DEPTH = mm(3.0)
HOLLOW = mm(4.0)


def _at(points, col):
    cols = [c for c, _ in points]
    i = max(1, min(len(points) - 1, bisect.bisect_left(cols, col)))
    (c0, v0), (c1, v1) = points[i - 1], points[i]
    return v0 + (v1 - v0) * (col - c0) / (c1 - c0)


def _stock(bm):
    rings = []
    for col in COLS:
        bottom, top = _at(FLOOR, col), _at(TOP, col)
        rings.append(mesh.rounded_rect(Y(col), mm(_at(HALF, col)), Z(bottom), Z(top), mm(9.0),
                                       mm(8.0), corner=3))
    mesh.loft(bm, rings)


def _butt(bm):
    half = frame.STOCK_HALF + mm(1.0)
    flat = [P(c, r) for c, r, _ in BUTT]
    radii = [mm(k) for _, _, k in BUTT]
    steps = mesh.fillet_steps(flat, 3)
    rear = [c < 30 for c, _, _ in BUTT]
    rings = []
    for t in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0):
        x = half * t
        dip = HOLLOW * (1.0 - t * t)
        pts = [(y - dip, z) if r else (y, z) for (y, z), r in zip(flat, rear)]
        outline = mesh.fillet([(y, z, rad) for (y, z), rad in zip(pts, radii)], 0.0, 3,
                              steps=steps)
        rings.append([(x, y, z) for y, z in outline])
    mesh.loft(bm, rings)


def _slot_cuts(bm):
    c0, c1, r0, r1 = SLOT
    half = mm(_at(HALF, (c0 + c1) / 2))
    w = (c1 - c0) / 2
    stadium = [(*P(c0, r0 + w), mm(4.9)), (*P(c1, r0 + w), mm(4.9)), (*P(c1, r1 - w), mm(4.9)),
               (*P(c0, r1 - w), mm(4.9))]
    for side in (1, -1):
        x0, x1 = side * (half - SLOT_DEPTH), side * (half + mm(3.0))
        mesh.slab(bm, stadium, min(x0, x1), max(x0, x1), mm(1.0), steps=2)


def _slot_screws(bm):
    c0, c1, r0, r1 = SLOT
    half = mm(_at(HALF, (c0 + c1) / 2))
    y, z = P((c0 + c1) / 2, r0 + (r1 - r0) * 0.35)
    for side in (1, -1):
        mesh.cylinder(bm, (side * (half - SLOT_DEPTH - mm(0.5)), y, z),
                      (side * (half - mm(1.2)), y, z), mm(4.2), 16)


def _cheek(bm):
    with mesh.material(1):
        _slot_screws(bm)
    pts = [(*P(c, r), mm(k)) for c, r, k in CHEEK]
    pts[0] = (*P(50, CHEEK_FLOOR_ROW), 0.0)
    pts[-1] = (*P(194, CHEEK_FLOOR_ROW), 0.0)
    mesh.slab(bm, pts, -frame.CHEEK_HALF, frame.CHEEK_HALF, mm(5.0), steps=3)


def build():
    angle = frame.BEVEL_ANGLE
    finish(part("PSG1_Stock", "Base", _stock, shading.FURNITURE), mm(1.5),
           angle=angle, cut=_slot_cuts)
    finish(part("PSG1_ButtPlate", "Base", _butt, shading.RUBBER), mm(1.0), angle=angle)
    finish(part("PSG1_CheekPiece", "Base", _cheek, [shading.FURNITURE, shading.STEEL],
                origin=(0.0, *P(194, CHEEK_FLOOR_ROW))), mm(1.0), angle=angle)
