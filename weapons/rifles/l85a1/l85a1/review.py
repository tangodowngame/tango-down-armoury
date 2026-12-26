import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def on_white(rgb):
    return rgb.mean(axis=2) < 0.86


THREEQ = ((0, Y(1000), Z(300)), (0.64, -0.62, 0.30), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(1000), Z(300)), (-0.64, -0.62, 0.30), 50),
    "detail_port": ((0, Y(460), Z(250)), (-0.30, -0.08, 0.08), 45),
    "detail_well": ((0, Y(550), Z(400)), (-0.22, -0.08, -0.12), 45),
    "detail_left": ((0, Y(480), Z(300)), (0.34, -0.08, 0.06), 45),
    "detail_cover": ((0, Y(1290), Z(210)), (-0.24, -0.10, 0.12), 45),
    "detail_cover_left": ((0, Y(1290), Z(210)), (0.24, -0.10, 0.12), 45),
    "detail_handle": ((0, Y(730), Z(90)), (-0.26, 0.16, 0.10), 45),
    "detail_front_sight": ((0, Y(1450), Z(110)), (-0.12, 0.17, 0.07), 45),
    "detail_muzzle": ((0, Y(1900), Z(250)), (-0.13, -0.17, 0.06), 45),
    "detail_butt": ((0, Y(80), Z(310)), (-0.24, 0.20, 0.06), 45),
    "detail_grip": ((0, Y(940), Z(450)), (-0.27, -0.12, 0.02), 45),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("left", os.path.join(frame.REFERENCES, "images", "imfdb-03-L85A1-left-side.jpg"), 0.98, 0.0),
                reference_mask=on_white)
