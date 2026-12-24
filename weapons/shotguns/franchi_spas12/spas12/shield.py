"""The pressed steel heat shield over the barrel, and the rear sight folded up on it. The forend's
upper edges run in the channels along its sides. It is open underneath."""
import math

from weapon_kit import mesh
from weapon_kit.shotgun import points
from weapon_kit.shotgun.furniture import at
from weapon_kit.shotgun.receiver import stadium

from . import frame, receiver, shading
from .frame import FRAME, P, Y, Z, made, mm

HALF = mm(22.0)
SHEET = mm(1.5)
REAR, FRONT = 594.5, 964.5
TOP = ((594.5, 31), (715, 31), (721, 31.9), (732, 35.4), (739, 36.6), (964.5, 36.6))
FLOOR_ROW = 112.0
CHANNEL = (50.6, 71.6)
CHANNEL_DEPTH = mm(1.8)
CHANNEL_COLS = (600.0, 601.5)
SHOULDER = mm(8.5)
SHALLOW = 858.0
TOP_SLOTS = [(611 + 42.15 * i, 646 + 42.15 * i) for i in range(8)]
SIDE_SLOTS = [(75.6, 82.4, 631.5, 3), (86.8, 93.4, 611, 3), (99.2, 105.8, 631.5, 3)]
SCREW = (948.5, 36.6)

SIGHT_WING = [(626, 31.35, 0), (626, 14.5, 0.8), (629.5, 9, 0.8), (632, 8.6, 0.5), (633.5, 16, 2),
              (641.5, 23.4, 1), (653, 23.6, 0.8), (653, 31.35, 0)]
SIGHT_LEAF = [(627, 31.35, 0), (627, 12, 0.6), (630.2, 12, 0.6), (630.2, 31.35, 0)]
SIGHT_BASE = [(626.6, 31.35, 0), (626.6, 28.4, 0), (652.4, 28.4, 0), (652.4, 31.35, 0)]
APERTURE_ROW = 20.5


def _section(col, inset=0.0, hug=False):
    """The sheet's outline across the gun: over the outside, then back along the inside."""
    top, floor = Z(at(TOP, col)) - inset, Z(FLOOR_ROW) + inset
    w = HALF - inset
    t = min(1.0, max(0.0, (col - CHANNEL_COLS[0]) / (CHANNEL_COLS[1] - CHANNEL_COLS[0])))
    d = CHANNEL_DEPTH * t
    c1, c0 = Z(CHANNEL[0]), Z(CHANNEL[1])

    def side(x, z1, z0, r, lip):
        pts = [(x - lip, z0), (x - mm(1.2), z0 + mm(0.4)), (x, z0 + mm(2.4)), (x, c0 - mm(1)),
               (x - d, c0), (x - d, c1), (x, c1 + mm(1))]
        return pts + [(x - r + r * math.cos(a), z1 - r + r * math.sin(a))
                      for a in (math.pi / 2 * k / 5 for k in range(6))]
    outer = side(w, top, floor, SHOULDER - inset, mm(4.2) - inset)
    if hug:
        x = receiver.HALF + mm(0.35)
        inner = side(x, Z(36.7) + mm(0.35), floor + mm(1.2), mm(9.5), mm(1.5))
    else:
        inner = side(w - SHEET, top - SHEET, floor + SHEET, SHOULDER - SHEET, mm(4.2) - SHEET)
    ring = outer + [(-x, z) for x, z in reversed(outer)] + [(-x, z) for x, z in inner] + inner[::-1]
    return [(x, Y(col), z) for x, z in ring]


def _shield(bm):
    rings = [_section(REAR, mm(1.7), True), _section(REAR + 0.7, mm(0.5), True),
             _section(REAR + 2.0, 0.0, True), _section(REAR + 2.6)]
    rings += [_section(c) for c in (600, 601.5, 715, 721, 732, 739, FRONT)]
    mesh.loft(bm, rings)


def _shield_cuts(bm):
    for c0, c1 in TOP_SLOTS:
        mesh.prism(bm, stadium(P, c0, c1, 43.2, 49.4, 3.1, 4), -mm(30), mm(30))
    for r0, r1, first, n in SIDE_SLOTS:
        for i in range(n):
            c0 = first + 42.15 * i
            mesh.prism(bm, stadium(P, c0, c0 + 35, r0, r1, (r1 - r0) / 2, 4), -mm(30), mm(30))
    mesh.box(bm, (-mm(30), Y(FRONT + 5), Z(120)), (mm(30), Y(SHALLOW), Z(66)))
    nose = ((957.5, 25), (957.5, 36.7), (964.4, 51), (964.4, 70), (975, 70), (975, 25))
    mesh.prism(bm, [P(*p) for p in nose], -mm(30), mm(30))


def _screw(bm):
    y, z = P(*SCREW)
    mesh.lathe(bm, [(-mm(0.3), 0), (-mm(0.3), mm(5.4)), (mm(2.0), mm(5.4)), (mm(2.8), mm(4.6)),
                    (mm(2.8), 0)], (0, y, z), (0, 0, 1), 16)


def _rear_sight(bm):
    mesh.slab(bm, points(FRAME, SIGHT_BASE), -mm(8), mm(8), mm(0.5), steps=1)
    for side in (1, -1):
        x0, x1 = sorted((side * mm(6.6), side * mm(9.0)))
        mesh.slab(bm, points(FRAME, SIGHT_WING), x0, x1, mm(0.4), steps=1)
    mesh.slab(bm, points(FRAME, SIGHT_LEAF), -mm(7), mm(7), mm(0.4), steps=1)


def _rear_sight_cuts(bm):
    y, z = P(628.6, APERTURE_ROW)
    mesh.cylinder(bm, (0, y - mm(8), z), (0, y + mm(8), z), mm(2.4), 16)


def build():
    made("HeatShield", _shield, shading.SHIELD, 0.3, merge=mm(0.15), sharp=35,
         segments=1, cut=_shield_cuts)
    made("ShieldScrew", _screw, shading.STEEL, 0.2, angle=179.0)
    made("RearSight", _rear_sight, shading.STEEL, 0.2, (0.0, *P(640, 31)), sharp=35, segments=1,
         cut=_rear_sight_cuts)
