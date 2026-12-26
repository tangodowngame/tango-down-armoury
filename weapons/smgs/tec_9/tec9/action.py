"""The barrel with the block that holds it, the bolt, its cocking handle, the trigger and the magazine catch."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import attach, fuse
from weapon_kit.shapes import across, crease

from . import frame, shading
from .frame import BARREL, BORE_Z, BREECH, MUZZLE, P, Y, made, mm, pts, radial
from .receiver import WINDOW_ARC, WINDOWS

BORE_R = mm(4.5)
MUZZLE_R, ROOT_R, CREST_R, BODY_R, BLOCK_R = mm(7.1), mm(7.9), mm(8.8), mm(7.2), mm(16.7)
BOLT_R = mm(16.4)
BAND = (mm(171.7), mm(178.2))  # the groove round the bolt, measured back from the muzzle on the right side picture
SCREW = (mm(163.3), 129.0)

TRIGGER = ((490, 158, 0), (491.8, 166, 0), (492.7, 175, 0), (492.2, 183, 0), (489.6, 191.5, 0), (484.5, 198.6, 0), (477, 204.2, 0), (468, 209, 0), (459.6, 213.2, 0),
           (458.4, 215.4, 0), (459.4, 217.4, 0), (462, 217.4, 0), (475, 213.6, 0), (485.5, 209.2, 0), (493, 203.5, 0), (498, 196.5, 0), (501.2, 187, 0), (502.6, 176, 0), (503.4, 158, 0))
CATCH = ((416, 262, 0), (417, 275, 0), (418.6, 281.5, 0), (422, 285.4, 0), (426, 286.2, 0), (430, 283.6, 0), (431.6, 279, 0), (430.4, 274.8, 0), (425.5, 271.6, 0), (421.6, 268, 0), (421, 262, 0))


def _barrel(bm):
    def at(col):
        return Y(col) - MUZZLE
    line = [(0, BORE_R + mm(1.0)), (0, MUZZLE_R - mm(1.0)), (mm(0.8), MUZZLE_R - mm(0.2)), (mm(1.4), MUZZLE_R), (at(29.6), MUZZLE_R), (at(30.4), ROOT_R)]
    for k in range(2):
        c = 31.4 + 4.6 * k
        line += [(at(c), ROOT_R), (at(c + 1.2), CREST_R), (at(c + 2.4), CREST_R), (at(c + 3.6), ROOT_R)]
    line += [(at(82), ROOT_R), (at(83.5), BODY_R), (at(248.5), BODY_R), (at(248.5), BLOCK_R - mm(0.8)), (at(250.5), BLOCK_R), (BARREL - mm(0.8), BLOCK_R), (BARREL, BLOCK_R - mm(0.8)),
             (BARREL, mm(6.2)), (BARREL - mm(1.2), mm(5.0)), (BARREL - mm(19), mm(4.95)), (BARREL - mm(20), BORE_R), (mm(0.9), BORE_R)]
    mesh.lathe(bm, line, (0, MUZZLE, BORE_Z), (0, 1, 0), 26, closed=True)


def _pad(window):
    """The block shows, nearly flush, through each slot in the tube."""
    c0, c1 = window
    a0, a1 = WINDOW_ARC

    def build(bm):
        steps = [math.radians(a0 + 0.9 + (a1 - a0 - 1.8) * k / 6) for k in range(7)]
        rings = []
        for y in (Y(c0) + mm(0.28), Y(c1) - mm(0.28)):
            rings.append([(r * math.cos(a), y, BORE_Z + r * math.sin(a)) for r, line in ((mm(15), steps), (mm(18.6), steps[::-1])) for a in line])
        mesh.loft(bm, rings)
    return build


def _bolt(bm):
    n = frame.BOLT_LENGTH
    b0, b1 = (b - BARREL - mm(0.3) for b in BAND)
    r, e = BOLT_R, mm(0.7)
    mesh.lathe(bm, [(mm(1.6), 0), (mm(1.6), mm(5.2)), (0, mm(5.2)), (0, r - e), (e, r), (b0, r), (b0 + mm(0.3), r - mm(1.2)), (b1 - mm(0.3), r - mm(1.2)), (b1, r),
                    (n - e, r), (n, r - e), (n, 0)], (0, BREECH + mm(0.3), BORE_Z), (0, 1, 0), 32)


def _bolt_cuts(bm):
    y0 = BREECH - mm(1)
    mesh.box(bm, (-mm(13.4), y0, BORE_Z - mm(20)), (mm(13.4), BREECH + mm(46), frame.FEED_Z))
    with radial(bm, SCREW[1], MUZZLE + SCREW[0]):
        mesh.lathe(bm, [(0, mm(1.4)), (mm(3.4), mm(1.4)), (mm(3.4), mm(3.2)), (mm(9), mm(3.2))], (mm(11), 0, 0), (1, 0, 0), 14)


def _handle(bm):
    line = ((14.5, 1.95), (20.4, 1.95), (20.5, 3.6), (21.3, 5.3), (22.8, 6.8), (24.6, 7.65), (26.6, 7.85), (28.4, 7.6), (30.4, 6.7), (32.6, 5.75), (34.6, 5.4), (35.9, 5.5), (36.5, 6.2),
            (37.1, 6.4), (39.8, 6.4), (40.5, 5.8), (40.5, 0.0))
    with radial(bm, frame.HANDLE_ANGLE, frame.HANDLE_Y):
        mesh.lathe(bm, [(0, 0)] + [(mm(d - 14.5), mm(r)) for d, r in line], (mm(14.5), 0, 0), (1, 0, 0), 24)


def _trigger(bm):
    mesh.slab(bm, [p[:2] for p in pts(TRIGGER)], -mm(3.1), mm(3.1), mm(0.6), steps=1)


def _trigger_hub(bm):
    mesh.box(bm, (-mm(2.4), Y(491), P(0, 160)[1]), (mm(2.4), Y(502.6), P(0, 139)[1]))


def _catch(bm):
    mesh.slab(bm, [p[:2] for p in pts(CATCH)], -mm(3.4), mm(3.4), mm(0.6), steps=1)


def build():
    crease(made("Barrel", fuse(_barrel, *(_pad(w) for w in WINDOWS)), shading.BARREL, 0.2, (0.0, MUZZLE, BORE_Z), 179, segments=1), 28)
    pivot = (0.0, frame.HANDLE_Y, BORE_Z)
    bolt = made("Bolt", _bolt, shading.BOLT, 0.2, pivot, angle=179, sharp=32, segments=1, cut=_bolt_cuts)
    attach(crease(made("CockingHandle", _handle, shading.HANDLE, 0.2, pivot, angle=179, segments=1), 38), bolt)
    crease(made("Trigger", fuse(_trigger, _trigger_hub), shading.CONTROLS, 0.2, (0.0, *frame.TRIGGER), 179, segments=1), 40)
    crease(made("MagCatch", _catch, shading.CONTROLS, 0.2, (0.0, *frame.CATCH_PIN), 179, segments=1), 40)
