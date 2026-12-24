import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def on_white(rgb):
    return rgb.mean(axis=2) < 0.86


THREEQ = ((0, Y(960), Z(300)), (0.62, -0.62, 0.30), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(960), Z(300)), (-0.62, -0.62, 0.30), 50),
    "threeq_rear": ((0, Y(900), Z(300)), (0.55, 0.66, 0.32), 50),
    "threeq_rear_right": ((0, Y(900), Z(300)), (-0.55, 0.66, 0.32), 50),
    "detail_handle": ((0, Y(1150), Z(140)), (-0.32, -0.16, 0.16), 45),
    "detail_front_sight": ((0, Y(1540), Z(100)), (0.10, -0.17, 0.12), 45),
    "detail_rear_sight": ((0, Y(760), Z(100)), (0.10, 0.18, 0.12), 45),
    "detail_muzzle": ((0, Y(1790), Z(275)), (-0.14, -0.20, 0.08), 45),
    "detail_grip": ((0, Y(950), Z(450)), (-0.27, -0.12, 0.02), 45),
    "detail_well": ((0, Y(540), Z(380)), (-0.24, -0.08, -0.08), 45),
    "detail_well_left": ((0, Y(540), Z(330)), (0.26, -0.08, 0.02), 45),
    "detail_stock": ((0, Y(200), Z(310)), (-0.26, 0.20, 0.08), 45),
    "detail_forend": ((0, Y(1330), Z(290)), (-0.26, -0.14, -0.08), 45),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("g1", os.path.join(frame.REFERENCES, "images", "imfdb-03-FAMAS-G1.jpg"),
                              0.976, 0.0), reference_mask=on_white)
