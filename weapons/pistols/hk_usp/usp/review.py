import os

import bpy
import numpy as np
from weapon_kit import review as kr
from weapon_kit.review import Beside, Review

from . import frame
from .frame import Y, Z

FLAT = os.path.join(frame.OUT, "refs", "left-cc0-flat.png")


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
    "join_slide_frame": ((0, Y(600), Z(234)), (0.16, -0.05, 0.05), 50),
    "join_muzzle": ((0, Y(131), Z(170)), (0.07, -0.14, 0.04), 50),
    "join_rear": ((0, Y(1070), Z(220)), (0.10, 0.14, 0.06), 50),
    "join_port": ((0, Y(580), Z(98)), (-0.12, -0.04, 0.12), 50),
    "join_guard": ((0, Y(600), Z(400)), (0.12, -0.10, -0.10), 50),
    "join_mag": ((0, Y(930), Z(750)), (0.10, 0.08, -0.16), 50),
    "three_quarter": ((0, Y(620), Z(400)), (0.30, -0.26, 0.16), 50),
    "three_quarter_right": ((0, Y(620), Z(400)), (-0.30, -0.26, 0.16), 50),
}


def make():
    flat = frame.FRAME.__class__(flat_reference(), frame.REF_W, frame.REF_H, frame.MUZZLE_COL,
                                 frame.BUTT_COL, frame.OVERALL, frame.GRIP_COL, frame.GRIP_ROW)
    return Review(flat, ("Base", "Mag_13"), joins=JOINS,
                  beside=Beside("p8", frame.RIGHT_REFERENCE, 0.87, 0.0),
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
