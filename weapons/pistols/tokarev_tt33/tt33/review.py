from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    return rgb.mean(axis=2) < 0.8


THREEQ = ((0, Y(1000), Z(560)), (0.32, -0.28, 0.16), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(1000), Z(560)), (-0.32, -0.28, 0.16), 50),
    "threeq_rear": ((0, Y(1300), Z(560)), (0.28, 0.32, 0.18), 50),
    "detail_nose": ((0, Y(250), Z(240)), (0.13, -0.13, 0.03), 50),
    "detail_under": ((0, Y(700), Z(400)), (0.13, -0.10, -0.10), 50),
    "detail_controls": ((0, Y(1250), Z(400)), (0.19, -0.03, 0.03), 50),
    "detail_clip": ((0, Y(1180), Z(300)), (-0.13, -0.03, 0.03), 50),
    "detail_rear": ((0, Y(1850), Z(200)), (0.09, 0.13, 0.06), 50),
    "detail_top": ((0, Y(1000), Z(100)), (-0.08, 0.03, 0.20), 50),
    "detail_grip": ((0, Y(1650), Z(860)), (0.24, 0.05, 0.02), 50),
    "detail_grip_right": ((0, Y(1650), Z(860)), (-0.24, 0.05, 0.02), 50),
    "detail_heel": ((0, Y(1750), Z(1200)), (0.11, 0.05, -0.08), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=0.5, reference_mask=gun_on_white,
                beside=Beside("soviet_right", frame.RIGHT_REFERENCE, 0.979, 0.0))
