"""The heavy barrel with its recessed muzzle, the recoil lug behind it and the base for a front sight."""
from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import crease, turned

from . import frame, shading
from .frame import BORE_Z, Y, made, mm

BORE = mm(3.9)
PROFILE = [(1558.5, 11.9), (1480, 12.2), (1150, 13.5), (900, 14.2), (770, 14.75), (738, 14.9)]
RECESS = mm(6.9)
SIGHT_COLS = (1494.0, 1532.0)
SIGHT = [(4.6, 9.8), (4.6, 14.2), (3.4, 15.0), (3.4, 16.6), (5.1, 17.4), (5.1, 19.8), (4.5, 20.4)]  # x and height over the bore
SLOT_COLS, SLOT_FLOOR = (1511.0, 1517.6), 17.8


def _barrel(bm):
    end = frame.MUZZLE_Y
    line = [(end + mm(38), BORE), (end + mm(3.0), BORE), (end + mm(2.2), BORE + mm(0.7)), (end + mm(2.0), RECESS - mm(0.3)), (end + mm(1.5), RECESS),
            (end + mm(0.35), RECESS), (end, RECESS + mm(0.5)), (end + mm(0.1), mm(9.0)), (end + mm(0.9), mm(10.4)), (end + mm(2.4), mm(11.4))]
    line += [(Y(c), mm(r)) for c, r in PROFILE] + [(Y(737), mm(11.8)), (Y(729), mm(11.8))]
    # the bore ends blind, well out of sight
    turned(bm, [(end + mm(38), 0.0)] + line, BORE_Z, 36)


def _lug(bm):
    turned(bm, [(Y(738), mm(13)), (Y(738), mm(15.4)), (Y(737.4), mm(15.8)), (Y(731.8), mm(15.8)), (Y(731.2), mm(15.4)), (Y(731.2), mm(13))],
           BORE_Z, 36, closed=True)


def _sight(bm):
    ring = SIGHT + [(-x, z) for x, z in reversed(SIGHT)]
    c0, c1 = SIGHT_COLS
    mesh.loft(bm, [[(mm(x), Y(c), BORE_Z + mm(z)) for x, z in ring] for c in (c0, c1)])


def _sight_cuts(bm):
    s0, s1 = SLOT_COLS
    mesh.box(bm, (-mm(9), Y(s1), BORE_Z + mm(SLOT_FLOOR)), (mm(9), Y(s0), BORE_Z + mm(25)))
    y = (Y(s0) + Y(s1)) / 2
    mesh.cylinder(bm, (0, y, BORE_Z + mm(15.5)), (0, y, BORE_Z + mm(19)), mm(1.7), 12)


def build():
    dark = shading.PHOSPHATE
    crease(made("Barrel", _barrel, dark, 0.2, angle=TURNED, segments=1), 30)
    crease(made("RecoilLug", _lug, dark, 0.2, angle=TURNED, segments=1), 30)
    made("FrontSightBase", _sight, dark, 0.3, angle=40, segments=1, cut=_sight_cuts)
