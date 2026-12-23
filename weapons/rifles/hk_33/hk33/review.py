import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(400), Z(78)), (0.66, -0.68, 0.31), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(400), Z(78)), (-0.66, -0.68, 0.31), 50),
    "threeq_rear": ((0, Y(480), Z(78)), (0.57, 0.75, 0.33), 50),
    "join_stock": ((0, Y(632), Z(62)), (0.20, 0.10, 0.10), 45),
    "join_stock_right": ((0, Y(610), Z(62)), (-0.20, 0.10, 0.12), 45),
    "join_handguard": ((0, Y(402), Z(55)), (0.18, -0.10, 0.10), 45),
    "join_front": ((0, Y(145), Z(46)), (0.13, -0.11, 0.05), 45),
    "join_front_right": ((0, Y(145), Z(46)), (-0.13, -0.11, 0.05), 45),
    "join_well": ((0, Y(434), Z(106)), (0.20, -0.08, -0.06), 45),
    "join_well_right": ((0, Y(440), Z(92)), (-0.21, -0.07, 0.03), 45),
    "detail_hider": ((0, Y(27), Z(62)), (0.07, -0.12, 0.03), 60),
    "detail_drum": ((0, Y(574), Z(23)), (0.08, 0.10, 0.05), 55),
    "detail_drum_left": ((0, Y(574), Z(23)), (0.13, -0.03, 0.03), 55),
    "detail_handle": ((0, Y(228), Z(36)), (0.15, -0.06, 0.06), 45),
    "detail_port": ((0, Y(441), Z(45)), (-0.15, -0.04, 0.08), 45),
    "detail_selector": ((0, Y(540), Z(92)), (0.13, -0.05, 0.04), 50),
    "detail_grip": ((0, Y(560), Z(134)), (0.20, -0.08, 0.02), 45),
    "detail_grip_rear": ((0, Y(585), Z(125)), (0.10, 0.20, 0.03), 45),
    "detail_butt": ((0, Y(827), Z(102)), (0.12, 0.20, 0.06), 45),
    "detail_sling": ((0, Y(770), Z(90)), (0.24, 0.02, 0.04), 50),
    "detail_forend_under": ((0, Y(280), Z(72)), (0.18, -0.18, -0.16), 40),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("a2", os.path.join(frame.REFERENCES, "imfdb-01-HK33-A2.jpg"),
                              0.975, 0.0))
