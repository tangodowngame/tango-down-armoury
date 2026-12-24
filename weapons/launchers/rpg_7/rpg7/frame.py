import os

import numpy as np

from weapon_kit import live
from weapon_kit.frame import Frame
from weapon_kit.maker import Maker

WEAPON = "rpg7"
REFERENCES = os.path.join(live.main_tree(), "refs", "rpg-7", "images")
REFERENCE = os.path.join(REFERENCES, "imfdb-01-Rpg-7-1.jpg")
REF_W, REF_H = 1644, 372
MUZZLE_COL, REAR_COL = 467.5, 1639.0
OVERALL = 0.950

GRIP_COL, GRIP_ROW = 697.0, 283.0

# the tube's axis read off the picture, which was taken with the launcher drooping to the rear
# and the rocket drooping to the front
AXIS = ((8, 134.0), (100, 136.4), (240, 141.0), (400, 145.0), (470, 146.0), (600, 146.2),
        (760, 147.0), (1000, 148.0), (1300, 149.5), (1500, 151.0), (1638, 150.8))
AXIS_ROW = 146.2


def axis_row(col):
    return float(np.interp(col, *zip(*AXIS)))


class LevelFrame(Frame):
    """Points are read off the picture as it was taken; a lone row given to Z is level."""

    def P(self, col, row):
        return self.Y(col), self.Z(row - axis_row(col) + AXIS_ROW)


FRAME = LevelFrame(REFERENCE, REF_W, REF_H, MUZZLE_COL, REAR_COL, OVERALL, GRIP_COL, GRIP_ROW)
px, mm, Y, Z, P = FRAME.px, FRAME.mm, FRAME.Y, FRAME.Z, FRAME.P

MUZZLE_Y = Y(MUZZLE_COL)
BORE_Z = Z(AXIS_ROW)
BORE_R = mm(20.5)
TUBE_R = mm(22.2)
CHAMBER_R = mm(30.8)

ROCKET, PGO7 = "Rocket_PG7V", "Sight_PGO7"
COLLECTIONS = ("Base", ROCKET, PGO7, "Cutters")
ROOT = "rpg7v_master"
PREFIX = "RPG7V"
made = Maker(PREFIX)
rocket = Maker(PREFIX, ROCKET)
optic = Maker(PREFIX, PGO7)
