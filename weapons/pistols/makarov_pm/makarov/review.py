from weapon_kit.review import Beside, Review

from . import frame
from .frame import Y, Z

JOINS = {
    "join_slide_frame_right": ((0, Y(900), Z(420)), (-0.16, 0.0, 0.02), 50),
    "join_slide_rear_left": ((0, Y(150), Z(300)), (0.14, 0.06, 0.05), 50),
    "join_tang_hammer": ((0, Y(80), Z(350)), (-0.10, 0.12, 0.06), 50),
    "join_grip_frame_right": ((0, Y(500), Z(900)), (-0.20, -0.02, 0.0), 45),
    "join_grip_back": ((0, Y(100), Z(1000)), (-0.06, 0.20, 0.0), 45),
    "join_trigger_guard": ((0, Y(1150), Z(700)), (-0.12, -0.10, -0.08), 50),
    "join_floor_plate": ((0, Y(420), Z(1550)), (-0.12, -0.08, -0.14), 45),
    "join_muzzle": ((0, Y(1978), frame.BORE_Z), (-0.06, -0.12, 0.04), 50),
    "three_quarter": ((0, Y(1000), Z(700)), (-0.30, -0.26, 0.20), 50),
    "three_quarter_left": ((0, Y(1000), Z(700)), (0.30, 0.24, 0.18), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS,
                beside=Beside("commons", frame.LEFT_REFERENCE_WHITE, 0.86, 0.008),
                threeq=JOINS["three_quarter"])
