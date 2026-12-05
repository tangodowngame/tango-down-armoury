import os

import bpy
import numpy as np
from weapon_kit import review as kr
from weapon_kit.review import Beside, Review

from . import frame
from .frame import Y, Z

FLAT = os.path.join(frame.OUT, "refs", "left-flat.png")


def flat_reference():
    if not os.path.exists(FLAT):
        a = kr.load(frame.REFERENCE)
        rgb = a[..., :3] * a[..., 3:4] + (1 - a[..., 3:4])
        os.makedirs(os.path.dirname(FLAT), exist_ok=True)
        kr.save(FLAT, rgb)
    return FLAT


def mask(rgb):
    return np.abs(rgb - 1.0).max(axis=2) > 0.02


JOINS = {
    "join_mag_housing": ((0, Y(300), Z(240)), (0.16, -0.10, 0.08), 50),
    "join_bridge": ((0, Y(520), Z(250)), (0.16, 0.02, 0.10), 50),
    "join_rail_shell": ((0, Y(400), Z(330)), (0.14, -0.06, -0.04), 50),
    "join_hook": ((0, Y(200), Z(400)), (0.10, -0.14, -0.04), 50),
    "join_butt": ((0, Y(1170), Z(350)), (0.12, 0.16, 0.06), 50),
    "join_mag_rear": ((0, Y(850), Z(250)), (0.12, 0.10, 0.10), 50),
    "three_quarter": ((0, Y(633), Z(330)), (0.55, -0.48, 0.30), 50),
    "three_quarter_right": ((0, Y(633), Z(330)), (-0.55, -0.48, 0.30), 50),
}


def make():
    flat = frame.FRAME.__class__(flat_reference(), frame.REF_W, frame.REF_H, frame.MUZZLE_COL,
                                 frame.BUTT_COL, frame.OVERALL, frame.GRIP_COL, frame.GRIP_ROW)
    return Review(flat, ("Base", "Mag_50"), joins=JOINS,
                  beside=Beside("fn_right", frame.RIGHT_REFERENCE, 0.873, 0.019),
                  threeq=JOINS["three_quarter"], reference_mask=mask)


def run(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    r = make()
    left = os.path.join(out, "left.png")
    r.side(sc, left)
    score = r.compare(left, os.path.join(out, "left_vs_reference.png"))
    r.beside(sc, out)
    r.views(sc, out)
    r.joins(sc, out)
    return score


cleanup = kr.cleanup
