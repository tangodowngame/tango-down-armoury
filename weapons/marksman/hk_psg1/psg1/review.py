from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

JOINS = {
    "join_stock_receiver": ((0, Y(268), Z(100)), (-0.20, 0.05, 0.06), 45),
    "join_stock_receiver_left": ((0, Y(268), Z(100)), (0.20, 0.05, 0.06), 45),
    "join_handguard_receiver": ((0, Y(550), Z(95)), (-0.18, -0.10, 0.08), 45),
    "join_handguard_front": ((0, Y(888), Z(100)), (-0.16, -0.14, 0.05), 50),
    "join_mag_well": ((0, Y(505), Z(160)), (-0.18, -0.12, -0.14), 45),
    "join_grip_shelf": ((0, Y(320), Z(200)), (-0.20, 0.08, -0.10), 45),
    "join_grip_left": ((0, Y(340), Z(180)), (0.22, 0.04, -0.02), 45),
    "join_scope_mount": ((0, Y(400), Z(50)), (-0.16, -0.10, 0.10), 45),
    "join_butt": ((0, Y(30), Z(165)), (-0.12, 0.18, 0.05), 45),
    "detail_cheek_slot": ((0, Y(144), Z(135)), (-0.22, -0.06, 0.04), 50),
    "detail_handguard_screws": ((0, Y(720), Z(125)), (-0.30, -0.10, -0.12), 45),
    "detail_butt_hollow": ((0, Y(10), Z(165)), (0.05, 0.30, 0.10), 45),
    "three_quarter": ((0, Y(600), Z(120)), (-0.75, -0.65, 0.40), 50),
    "three_quarter_left": ((0, Y(600), Z(120)), (0.75, 0.65, 0.35), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS,
                beside=Beside("commons", frame.LEFT_REFERENCE, 0.895, -0.011),
                threeq=JOINS["three_quarter"])

LONG_MAG = Review(frame.LONG_MAG_FRAME, frame.COLLECTIONS[:-1])
