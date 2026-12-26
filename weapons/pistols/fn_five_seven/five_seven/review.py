from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(260), Z(170)), (0.36, -0.32, 0.18), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(260), Z(170)), (-0.36, -0.32, 0.18), 50),
    "threeq_rear": ((0, Y(180), Z(150)), (0.32, 0.36, 0.20), 50),
    "detail_nose": ((0, Y(440), Z(60)), (-0.14, -0.13, 0.03), 50),
    "detail_guard": ((0, Y(250), Z(150)), (-0.17, -0.12, -0.05), 50),
    "detail_controls": ((0, Y(230), Z(110)), (0.19, -0.03, 0.05), 50),
    "detail_rear": ((0, Y(70), Z(60)), (-0.10, 0.14, 0.07), 50),
    "detail_top": ((0, Y(230), Z(40)), (-0.10, 0.03, 0.20), 50),
    "detail_grip": ((0, Y(90), Z(230)), (-0.24, 0.05, 0.02), 50),
    "detail_under": ((0, Y(250), Z(200)), (0.10, -0.16, -0.20), 50),
}

REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("later_left", frame.LATER_LEFT, 0.9, 0.0))
