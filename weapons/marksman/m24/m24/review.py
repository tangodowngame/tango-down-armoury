from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(760), Z(160)), (-0.90, -0.85, 0.40), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(760), Z(160)), (0.90, -0.85, 0.40), 50),
    "join_receiver": ((0, Y(590), Z(140)), (-0.34, -0.12, 0.16), 45),
    "join_receiver_left": ((0, Y(590), Z(140)), (0.36, -0.14, 0.14), 45),
    "join_bolt": ((0, Y(490), Z(150)), (-0.26, 0.14, 0.14), 45),
    "join_grip": ((0, Y(380), Z(210)), (-0.40, 0.10, 0.06), 45),
    "join_butt": ((0, Y(110), Z(230)), (-0.32, 0.20, 0.10), 45),
    "join_front": ((0, Y(1100), Z(160)), (-0.24, -0.20, 0.08), 45),
    "detail_muzzle": ((0, Y(1530), Z(130)), (-0.12, -0.20, 0.06), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.SCOPE), joins=JOINS, threeq=THREEQ, scale=1.0, beside=Beside("wp01", frame.OTHER_SIDE, 0.92, 0.0))
