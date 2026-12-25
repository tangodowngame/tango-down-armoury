from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    """The black gun, not the shadow under it on the paper."""
    return rgb.mean(axis=2) < 0.55


THREEQ = ((0, Y(600), Z(400)), (0.32, -0.26, 0.14), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(600), Z(400)), (-0.32, -0.26, 0.14), 50),
    "threeq_rear": ((0, Y(800), Z(400)), (0.26, 0.32, 0.16), 50),
    "detail_muzzle": ((0, Y(140), Z(170)), (0.08, -0.13, 0.03), 50),
    "detail_top": ((0, Y(640), Z(60)), (-0.07, 0.02, 0.18), 50),
    "detail_rear": ((0, Y(1120), Z(200)), (0.08, 0.12, 0.05), 50),
    "detail_controls": ((0, Y(820), Z(260)), (0.18, -0.02, 0.02), 50),
    "detail_right": ((0, Y(820), Z(260)), (-0.18, -0.02, 0.02), 50),
    "detail_grip": ((0, Y(1080), Z(560)), (0.2, 0.09, 0.0), 50),
    "detail_heel": ((0, Y(1050), Z(840)), (0.07, -0.06, -0.12), 50),
}

REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=0.5,
                reference_mask=gun_on_white, beside=Beside("right", frame.RIGHT_REFERENCE, 0.996, 0.0))
