from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def gun_on_white(rgb):
    return rgb.mean(axis=2) < 0.78


THREEQ = ((0, Y(370), Z(190)), (0.42, -0.42, 0.22), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(370), Z(190)), (-0.42, -0.42, 0.22), 50),
    "threeq_rear": ((0, Y(500), Z(170)), (0.36, 0.42, 0.22), 50),
    "detail_muzzle": ((0, Y(60), Z(80)), (0.12, -0.17, 0.05), 50),
    "detail_scoop": ((0, Y(320), Z(60)), (0.13, 0.05, 0.12), 50),
    "detail_top": ((0, Y(450), Z(60)), (-0.10, 0.05, 0.24), 50),
    "detail_rear": ((0, Y(650), Z(90)), (0.13, 0.19, 0.08), 50),
    "detail_controls": ((0, Y(500), Z(150)), (0.23, -0.04, 0.05), 50),
    "detail_controls_right": ((0, Y(430), Z(170)), (-0.23, -0.04, 0.03), 50),
    "detail_guard": ((0, Y(420), Z(200)), (0.14, -0.15, -0.12), 50),
    "detail_grip": ((0, Y(590), Z(290)), (0.26, 0.12, 0.0), 50),
    "detail_foot": ((0, Y(590), Z(410)), (0.13, -0.09, -0.14), 50),
}

REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0, reference_mask=gun_on_white,
                beside=Beside("chromed_right", frame.RIGHT_REFERENCE, 0.912, 0.0))
