from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(720), Z(210)), (-0.80, -0.72, 0.34), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(720), Z(210)), (0.80, -0.72, 0.34), 50),
    "join_receiver": ((0, Y(520), Z(190)), (-0.32, -0.12, 0.12), 45),
    "join_receiver_left": ((0, Y(520), Z(190)), (0.32, -0.12, 0.12), 45),
    "join_grip": ((0, Y(400), Z(320)), (-0.28, -0.10, -0.02), 45),
    "join_grip_left": ((0, Y(400), Z(320)), (0.26, 0.12, 0.05), 45),
    "join_butt": ((0, Y(130), Z(230)), (-0.22, 0.20, 0.10), 45),
    "join_butt_left": ((0, Y(130), Z(230)), (0.24, 0.18, 0.12), 45),
    "detail_muzzle": ((0, Y(1360), Z(190)), (-0.18, -0.24, 0.08), 45),
    "join_under": ((0, Y(400), Z(280)), (-0.14, -0.08, -0.30), 45),
    "join_front_under": ((0, Y(900), Z(240)), (-0.24, -0.20, -0.30), 45),
    "join_scope": ((0, Y(630), Z(100)), (0.20, -0.16, 0.10), 45),
}
REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0, beside=Beside("wp01", frame.OTHER_SIDE, 0.91, 0.0),
                reference_mask=lambda rgb: rgb.mean(axis=2) < 0.75)
