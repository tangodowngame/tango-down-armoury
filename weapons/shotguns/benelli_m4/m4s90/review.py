from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z


def mask(rgb):
    return rgb.mean(axis=2) < 0.75


MID = (0, Y(1350), Z(200))
JOINS = {
    "threeq_right": (MID, (-0.95, -1.0, 0.48), 45),
    "threeq_left": (MID, (0.95, -1.0, 0.48), 45),
    "threeq_rear": (MID, (-0.95, 1.0, 0.55), 45),
    "threeq_under": (MID, (0.85, -0.85, -0.8), 45),
    "detail_port": ((0, Y(1290), Z(110)), (-0.20, -0.03, 0.10), 45),
    "detail_trigger": ((0, Y(1010), Z(230)), (-0.20, -0.07, -0.02), 45),
    "detail_loading": ((0, Y(1290), Z(215)), (-0.07, -0.05, -0.20), 45),
    "detail_rear_sight": ((0, Y(1030), Z(40)), (-0.13, 0.16, 0.10), 50),
    "detail_joint": ((0, Y(870), Z(140)), (-0.16, 0.14, 0.10), 45),
    "detail_forend": ((0, Y(1730), Z(170)), (-0.30, -0.12, 0.06), 45),
    "detail_gas": ((0, Y(2040), Z(170)), (-0.15, -0.13, 0.07), 45),
    "detail_under": ((0, Y(1600), Z(230)), (-0.13, 0.10, -0.27), 45),
    "detail_front": ((0, Y(2610), Z(120)), (-0.13, -0.15, 0.06), 45),
    "detail_grip": ((0, Y(850), Z(340)), (-0.28, 0.10, 0.03), 45),
    "detail_grip_front": ((0, Y(880), Z(360)), (-0.16, -0.22, 0.02), 45),
    "detail_stock": ((0, Y(330), Z(270)), (-0.30, -0.10, 0.12), 40),
    "detail_butt": ((0, Y(200), Z(300)), (-0.20, 0.30, 0.10), 40),
    "detail_cheek": ((0, Y(500), Z(220)), (-0.14, -0.22, -0.05), 40),
}

REVIEW = Review(frame.FRAME, ("Base", frame.COLLAPSIBLE), joins=JOINS,
                threeq=JOINS["threeq_right"], scale=1.0, reference_mask=mask,
                beside=Beside("photo", frame.REFERENCE, 0.97, 0.0))
