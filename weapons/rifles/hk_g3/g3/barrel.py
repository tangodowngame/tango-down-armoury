import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import Y, mm
from .settle import settle

BORE_R = mm(3.9)
BORE_DEPTH = mm(60)
HIDER_BORE = mm(6.4)
SLOTS = 6
SLOT_COLS = (13.0, 62.0)
SLOT_WIDTH = mm(4.6)
TEETH = 12


def _barrel(bm):
    y = frame.BARREL_MUZZLE_Y
    at = lambda col: Y(col) - y
    mesh.lathe(bm, [(BORE_DEPTH, 0), (BORE_DEPTH, BORE_R), (mm(1.2), BORE_R), (0, mm(4.9)),
                    (0, mm(6.3)), (mm(0.6), mm(6.9)), (at(150), mm(6.9)), (at(240), mm(7.4)),
                    (at(243), mm(9.4)), (at(245.5), mm(10.3)), (at(257), mm(10.3)),
                    (at(260), mm(9.4)), (at(260.5), mm(8.6)), (at(300), mm(8.6)),
                    (frame.BARREL, mm(8.6)), (frame.BARREL, 0)],
               (0, y, frame.BORE_Z), (0, 1, 0), 20)


def _hider(bm):
    y, r = frame.MUZZLE_Y, frame.HIDER_R
    at = lambda col: Y(col) - y
    end = frame.HIDER_LENGTH
    mesh.lathe(bm, [(0, HIDER_BORE + mm(0.8)), (0, r - mm(2.2)), (mm(0.8), r - mm(0.9)),
                    (mm(2.6), r - mm(0.25)), (mm(5), r), (at(62), r), (at(64), r - mm(0.55)),
                    (at(74), r - mm(0.55)), (at(75.5), r - mm(0.2)), (at(91), r - mm(0.2)),
                    (at(92.5), r), (end - mm(5.0), r), (end - mm(1.6), r - mm(1.2)),
                    (end, r - mm(3.0)), (end, mm(6.6)), (at(66), mm(6.6)),
                    (at(66), HIDER_BORE), (mm(0.8), HIDER_BORE)],
               (0, y, frame.BORE_Z), (0, 1, 0), 24, closed=True)


def _hider_cuts(bm):
    """Six oval slots, the two notches in the rim and the serrated rear collar."""
    y0, y1 = Y(SLOT_COLS[0]), Y(SLOT_COLS[1])
    w = SLOT_WIDTH / 2
    slot = mesh.fillet([(y0, -w * 0.5, mm(1.1)), (y0 + mm(7), -w, mm(9)), (y1 - mm(7), -w, mm(9)),
                        (y1, -w * 0.5, mm(1.1)), (y1, w * 0.5, mm(1.1)), (y1 - mm(7), w, mm(9)),
                        (y0 + mm(7), w, mm(9)), (y0, w * 0.5, mm(1.1))], 0.0, 3)
    for k in range(SLOTS):
        turn = mesh.about((0, 0, frame.BORE_Z), (0, 1, 0), 360.0 * k / SLOTS)
        with mesh.transformed(bm, turn):
            mesh.prism(bm, [(y, frame.BORE_Z + z) for y, z in slot], mm(4.6), mm(14))
    for degrees in (30.0, 210.0):
        with mesh.transformed(bm, mesh.about((0, 0, frame.BORE_Z), (0, 1, 0), degrees)):
            notch = [(frame.MUZZLE_Y - mm(2), -mm(2.4), 0), (frame.MUZZLE_Y + mm(3.2), -mm(2.4),
                     mm(1.6)), (frame.MUZZLE_Y + mm(3.2), mm(2.4), mm(1.6)),
                     (frame.MUZZLE_Y - mm(2), mm(2.4), 0)]
            mesh.prism(bm, mesh.fillet([(y, frame.BORE_Z + z, r) for y, z, r in notch], 0.0, 3),
                       mm(5.0), mm(14))
    rear = frame.MUZZLE_Y + frame.HIDER_LENGTH
    for k in range(TEETH):
        with mesh.transformed(bm, mesh.about((0, 0, frame.BORE_Z), (0, 1, 0), 360.0 * (k + 0.5) / TEETH)):
            z = frame.BORE_Z + frame.HIDER_R + mm(0.3)
            mesh.cylinder(bm, (0, rear - mm(5.4), z), (0, rear + mm(1), z - mm(2.6)), mm(1.2), 4)


def build():
    finish(part("G3A3_Barrel", "Base", _barrel, shading.BLUED), mm(0.35), segments=1,
           angle=frame.BEVEL_ANGLE)
    hider = finish(part("G3A3_FlashHider", "Base", _hider, shading.BLUED,
                        origin=(0.0, frame.MUZZLE_Y, frame.BORE_Z)), mm(0.3), segments=1,
                   angle=frame.TURNED, cut=_hider_cuts)
    settle(hider, sharp=40)
