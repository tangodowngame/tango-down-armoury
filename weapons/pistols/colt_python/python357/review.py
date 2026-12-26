from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    return rgb.mean(axis=2) < 0.86


THREEQ = ((0, Y(350), Z(180)), (0.42, -0.42, 0.22), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(350), Z(180)), (-0.42, -0.42, 0.22), 50),
    "threeq_rear": ((0, Y(430), Z(180)), (0.36, 0.42, 0.22), 50),
    "detail_muzzle": ((0, Y(60), Z(70)), (0.10, -0.15, 0.04), 50),
    "detail_front": ((0, Y(270), Z(110)), (0.16, -0.12, 0.02), 50),
    "detail_top": ((0, Y(400), Z(40)), (0.10, 0.08, 0.20), 50),
    "detail_rear": ((0, Y(470), Z(80)), (0.13, 0.19, 0.08), 50),
    "detail_right": ((0, Y(380), Z(110)), (-0.22, -0.04, 0.03), 50),
    "detail_guard": ((0, Y(390), Z(200)), (0.14, -0.15, -0.12), 50),
    "detail_grip": ((0, Y(590), Z(270)), (0.26, 0.12, 0.0), 50),
}

REVIEW = Review(frame.FRAME, ("Base",), joins=JOINS, threeq=THREEQ, scale=1.0, reference_mask=gun_on_white,
                beside=Beside("nickel_left", frame.REFERENCE, 0.98, 0.0))
