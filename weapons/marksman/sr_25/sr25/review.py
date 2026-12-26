from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(2100), Z(520)), (-0.95, -0.85, 0.40), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(2100), Z(520)), (0.95, -0.85, 0.40), 50),
    "join_receiver": ((0, Y(1700), Z(520)), (-0.36, -0.12, 0.14), 45),
    "join_receiver_left": ((0, Y(1700), Z(520)), (0.36, -0.12, 0.14), 45),
    "join_fore": ((0, Y(2900), Z(450)), (-0.30, -0.16, 0.16), 45),
    "join_front": ((0, Y(3500), Z(450)), (-0.22, -0.22, 0.12), 45),
    "join_grip": ((0, Y(1400), Z(800)), (-0.34, 0.06, 0.04), 45),
    "join_butt": ((0, Y(260), Z(620)), (-0.30, 0.24, 0.10), 45),
    "join_under": ((0, Y(1850), Z(700)), (-0.16, -0.16, -0.36), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAGAZINE, frame.SCOPE, frame.SUPPRESSOR), joins=JOINS, threeq=THREEQ, scale=0.5,
                beside=Beside("wp01", frame.OTHER_SIDE, 0.92, 0.0), reference_mask=lambda rgb: rgb.mean(axis=2) < 0.75)
