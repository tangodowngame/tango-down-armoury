import os

import bpy
import numpy as np
from weapon_kit import review as kr
from weapon_kit.review import Beside, Review

from . import frame
from .frame import Y, Z


def mask(rgb):
    return np.abs(rgb - 1.0).max(axis=2) > 0.08


JOINS = {
    "join_slide_frame": ((0, Y(600), Z(184)), (0.16, -0.05, 0.05), 50),
    "join_muzzle": ((0, Y(44), Z(150)), (0.07, -0.14, 0.04), 50),
    "join_rear": ((0, Y(1160), Z(200)), (0.10, 0.14, 0.06), 50),
    "join_port": ((0, Y(620), Z(60)), (-0.12, -0.04, 0.12), 50),
    "join_guard": ((0, Y(600), Z(400)), (0.12, -0.10, -0.10), 50),
    "join_grip_left": ((0, Y(1000), Z(600)), (0.18, -0.02, 0.02), 45),
    "join_mag": ((0, Y(1080), Z(860)), (0.10, 0.08, -0.16), 50),
    "three_quarter": ((0, Y(650), Z(450)), (0.30, -0.26, 0.16), 50),
    "three_quarter_right": ((0, Y(650), Z(450)), (-0.30, -0.26, 0.16), 50),
}


def make():
    return Review(frame.FRAME, ("Base", "Mag_17"), joins=JOINS,
                  beside=Beside("g17c", frame.RIGHT_REFERENCE, 0.99, 0.0),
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
