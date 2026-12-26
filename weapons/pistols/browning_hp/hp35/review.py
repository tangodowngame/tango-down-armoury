from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    return rgb.mean(axis=2) < 0.9


THREEQ = ((0, Y(640), Z(400)), (0.32, -0.28, 0.16), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(640), Z(400)), (-0.32, -0.28, 0.16), 50),
    "threeq_rear": ((0, Y(450), Z(350)), (0.28, 0.32, 0.18), 50),
    "detail_nose": ((0, Y(1060), Z(190)), (-0.13, -0.13, 0.03), 50),
    "detail_under": ((0, Y(850), Z(280)), (-0.13, -0.10, -0.10), 50),
    "detail_controls": ((0, Y(400), Z(260)), (0.19, -0.03, 0.03), 50),
    "detail_controls_right": ((0, Y(400), Z(260)), (-0.19, -0.03, 0.03), 50),
    "detail_rear": ((0, Y(190), Z(200)), (0.09, 0.13, 0.06), 50),
    "detail_top": ((0, Y(600), Z(100)), (-0.08, 0.03, 0.20), 50),
    "detail_grip": ((0, Y(260), Z(560)), (-0.24, 0.05, 0.02), 50),
    "detail_heel": ((0, Y(200), Z(780)), (0.11, 0.05, -0.12), 50),
    "detail_strap": ((0, Y(420), Z(450)), (-0.12, -0.20, 0.0), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0,
                reference_mask=gun_on_white,
                beside=Beside("nickel_left", frame.LEFT_REFERENCE, 0.977, 0.0))
