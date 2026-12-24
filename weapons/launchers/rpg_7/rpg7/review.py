import os

import numpy as np

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def level(rgb):
    """The picture's gun against its white ground, with the tube's axis brought level."""
    mask = rgb.mean(axis=2) < 0.78
    out = np.zeros_like(mask)
    for col in range(mask.shape[1]):
        at = col * frame.REF_W / mask.shape[1]
        drop = (frame.AXIS_ROW - frame.axis_row(at)) * mask.shape[1] / frame.REF_W
        out[:, col] = np.roll(mask[:, col], round(drop))
    return out


THREEQ = ((0, Y(900), Z(150)), (0.86, -0.90, 0.42), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(900), Z(150)), (-0.86, -0.90, 0.42), 50),
    "threeq_rear": ((0, Y(1000), Z(150)), (0.80, 1.00, 0.45), 50),
    "detail_muzzle": ((0, Y(480), Z(130)), (0.16, -0.20, 0.10), 45),
    "detail_front_sight": ((0, Y(515), Z(85)), (0.14, 0.12, 0.08), 45),
    "detail_rear_sight": ((0, Y(835), Z(70)), (0.16, 0.14, 0.09), 45),
    "detail_trigger": ((0, Y(690), Z(210)), (0.24, -0.07, 0.03), 45),
    "detail_trigger_right": ((0, Y(690), Z(210)), (-0.24, -0.07, 0.03), 45),
    "detail_fore_grip": ((0, Y(870), Z(240)), (0.26, -0.08, -0.06), 45),
    "detail_venturi": ((0, Y(1560), Z(150)), (0.20, 0.26, 0.08), 45),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0,
                reference_mask=level,
                beside=Beside("rpg7v", os.path.join(
                    frame.REFERENCES, "wp-03-RPG-7V-Interpolitex-2009.jpg"), 0.975, 0.0))
