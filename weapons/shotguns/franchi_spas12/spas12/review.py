from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def mask(rgb):
    return rgb.mean(axis=2) < 0.8


MID = (0, Y(600), Z(90))
JOINS = {
    "threeq_right": (MID, (-0.95, -1.0, 0.48), 45),
    "threeq_left": (MID, (0.95, -1.0, 0.48), 45),
    "threeq_rear": (MID, (-0.95, 1.0, 0.55), 45),
    "threeq_under": (MID, (0.85, -0.85, -0.8), 45),
    "detail_port": ((0, Y(520), Z(62)), (-0.20, -0.03, 0.10), 45),
    "detail_trigger": ((0, Y(440), Z(112)), (-0.20, -0.05, -0.02), 45),
    "detail_loading": ((0, Y(520), Z(104)), (-0.07, -0.05, -0.20), 45),
    "detail_shield": ((0, Y(660), Z(70)), (-0.21, 0.07, 0.10), 45),
    "detail_sight": ((0, Y(645), Z(30)), (-0.09, 0.14, 0.07), 50),
    "detail_forend": ((0, Y(850), Z(85)), (-0.30, -0.12, 0.06), 45),
    "detail_nose": ((0, Y(985), Z(75)), (-0.16, -0.16, 0.07), 45),
    "detail_under": ((0, Y(760), Z(110)), (-0.13, 0.10, -0.27), 45),
    "detail_muzzle": ((0, Y(1140), Z(66)), (-0.14, -0.17, 0.07), 45),
    "detail_grip": ((0, Y(345), Z(130)), (-0.28, 0.10, 0.03), 45),
    "detail_grip_front": ((0, Y(365), Z(150)), (-0.16, -0.22, 0.02), 45),
    "detail_hinge": ((0, Y(345), Z(62)), (-0.12, 0.14, 0.11), 45),
    "detail_butt": ((0, Y(80), Z(160)), (-0.26, -0.20, 0.10), 40),
    "detail_butt_rear": ((0, Y(60), Z(140)), (-0.20, 0.28, 0.14), 40),
}

REVIEW = Review(frame.FRAME, ("Base", frame.FOLDING), joins=JOINS, threeq=JOINS["threeq_right"],
                scale=1.0, reference_mask=mask,
                beside=Beside("photo", frame.REFERENCE, 0.97, 0.0))
