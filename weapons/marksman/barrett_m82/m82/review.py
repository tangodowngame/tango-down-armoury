from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(1000), Z(170)), (-1.2, -1.15, 0.5), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(1000), Z(170)), (1.2, -1.15, 0.5), 50),
    "join_receiver": ((0, Y(640), Z(170)), (-0.42, -0.16, 0.18), 45),
    "join_receiver_left": ((0, Y(700), Z(170)), (0.46, -0.2, 0.18), 45),
    "join_guard": ((0, Y(1150), Z(150)), (-0.34, -0.26, 0.16), 45),
    "join_guard_left": ((0, Y(1000), Z(170)), (0.40, -0.22, 0.12), 45),
    "join_grip": ((0, Y(480), Z(270)), (-0.36, 0.08, 0.05), 45),
    "join_butt": ((0, Y(120), Z(200)), (-0.34, 0.22, 0.10), 45),
    "detail_muzzle": ((0, Y(1930), Z(153)), (-0.17, -0.24, 0.10), 45),
    "detail_muzzle_top": ((0, Y(1930), Z(153)), (-0.02, -0.02, 0.34), 45),
    "join_under": ((0, Y(650), Z(200)), (-0.22, -0.14, -0.42), 45),
}
REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0, beside=Beside("wp01", frame.OTHER_SIDE, 0.92, 0.0),
                reference_mask=lambda rgb: rgb.mean(axis=2) < 0.75)
