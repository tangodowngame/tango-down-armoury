from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(350), Z(210)), (0.36, -0.32, 0.18), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(350), Z(210)), (-0.36, -0.32, 0.18), 50),
    "threeq_rear": ((0, Y(450), Z(200)), (0.32, 0.36, 0.20), 50),
    "detail_nose": ((0, Y(110), Z(90)), (0.14, -0.13, 0.03), 50),
    "detail_guard": ((0, Y(350), Z(190)), (0.17, -0.12, -0.05), 50),
    "detail_controls": ((0, Y(520), Z(130)), (0.19, -0.03, 0.05), 50),
    "detail_rear": ((0, Y(650), Z(90)), (0.10, 0.14, 0.07), 50),
    "detail_top": ((0, Y(450), Z(60)), (-0.10, 0.03, 0.20), 50),
    "detail_grip": ((0, Y(590), Z(290)), (0.24, 0.05, 0.02), 50),
    "detail_under": ((0, Y(300), Z(200)), (0.10, -0.16, -0.20), 50),
    "detail_strap": ((0, Y(500), Z(300)), (0.12, -0.22, 0.0), 50),
}

REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                # no picture of the right side was found: the suppressed left side stands in
                beside=Beside("suppressed", frame.SUPPRESSED, 0.52, 0.0))
