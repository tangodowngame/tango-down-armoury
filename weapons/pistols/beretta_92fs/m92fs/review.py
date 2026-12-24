from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    return rgb.mean(axis=2) < 0.75


THREEQ = ((0, Y(1000), Z(480)), (0.32, -0.28, 0.16), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(1000), Z(480)), (-0.32, -0.28, 0.16), 50),
    "threeq_rear": ((0, Y(800), Z(480)), (0.28, 0.32, 0.18), 50),
    "detail_muzzle": ((0, Y(1850), Z(200)), (0.07, -0.13, 0.04), 50),
    "detail_top": ((0, Y(1000), Z(100)), (0.05, 0.03, 0.20), 50),
    "detail_rear": ((0, Y(280), Z(200)), (0.09, 0.13, 0.06), 50),
    "detail_controls": ((0, Y(760), Z(320)), (0.17, -0.03, 0.03), 50),
    "detail_controls_right": ((0, Y(760), Z(320)), (-0.17, -0.03, 0.03), 50),
    "detail_grip": ((0, Y(350), Z(760)), (0.19, 0.07, 0.0), 50),
    "detail_heel": ((0, Y(280), Z(1200)), (0.09, 0.05, -0.12), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=0.5,
                reference_mask=gun_on_white,
                beside=Beside("m9", frame.LEFT_REFERENCE, 0.981, 0.0))
