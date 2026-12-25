import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    return rgb.mean(axis=2) < 0.8


THREEQ = ((0, Y(1000), Z(620)), (0.32, -0.28, 0.16), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(1000), Z(620)), (-0.32, -0.28, 0.16), 50),
    "threeq_rear": ((0, Y(1300), Z(560)), (0.28, 0.32, 0.18), 50),
    "detail_nose": ((0, Y(300), Z(230)), (0.13, -0.12, 0.03), 50),
    "detail_dust_cover": ((0, Y(620), Z(360)), (0.17, -0.05, -0.05), 50),
    "detail_controls": ((0, Y(1330), Z(300)), (0.19, -0.03, 0.03), 50),
    "detail_rear": ((0, Y(1730), Z(240)), (0.09, 0.13, 0.06), 50),
    "detail_top": ((0, Y(1100), Z(100)), (-0.08, 0.03, 0.20), 50),
    "detail_grip": ((0, Y(1650), Z(850)), (0.24, 0.05, 0.02), 50),
    "detail_heel": ((0, Y(1700), Z(1300)), (0.11, 0.05, -0.12), 50),
    "detail_strap": ((0, Y(1400), Z(850)), (0.12, -0.22, 0.0), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=0.5,
                reference_mask=gun_on_white,
                # no picture of the right side was found: the earlier pattern's left stands in
                beside=Beside("earlier", os.path.join(frame.REFERENCES, "imfdb-03-Cz75.jpg"), 0.997, 0.0))
