import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(930), Z(170)), (0.72, -0.74, 0.34), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(930), Z(170)), (-0.72, -0.74, 0.34), 50),
    "threeq_rear": ((0, Y(1100), Z(170)), (0.62, 0.82, 0.36), 50),
    "join_stock": ((0, Y(1545), Z(130)), (0.20, 0.10, 0.10), 45),
    "join_stock_right": ((0, Y(1500), Z(130)), (-0.20, 0.10, 0.12), 45),
    "join_handguard": ((0, Y(980), Z(110)), (0.18, -0.10, 0.10), 45),
    "join_front": ((0, Y(310), Z(95)), (0.13, -0.11, 0.05), 45),
    "join_front_right": ((0, Y(310), Z(95)), (-0.13, -0.11, 0.05), 45),
    "join_well": ((0, Y(1070), Z(215)), (0.20, -0.08, -0.06), 45),
    "join_well_right": ((0, Y(1090), Z(190)), (-0.21, -0.07, 0.03), 45),
    "detail_hider": ((0, Y(50), Z(127)), (0.07, -0.12, 0.03), 60),
    "detail_drum": ((0, Y(1402), Z(45)), (0.08, 0.10, 0.05), 55),
    "detail_drum_left": ((0, Y(1402), Z(45)), (0.13, -0.03, 0.03), 55),
    "detail_handle": ((0, Y(570), Z(75)), (0.15, -0.06, 0.06), 45),
    "detail_port": ((0, Y(1080), Z(95)), (-0.15, -0.04, 0.08), 45),
    "detail_selector": ((0, Y(1300), Z(200)), (0.13, -0.05, 0.04), 50),
    "detail_grip": ((0, Y(1350), Z(290)), (0.20, -0.08, 0.02), 45),
    "detail_grip_rear": ((0, Y(1400), Z(270)), (0.10, 0.20, 0.03), 45),
    "detail_butt": ((0, Y(1960), Z(225)), (0.12, 0.20, 0.06), 45),
    "detail_sling": ((0, Y(1840), Z(200)), (0.24, 0.02, 0.04), 50),
    "detail_forend_under": ((0, Y(640), Z(150)), (0.20, -0.20, -0.18), 40),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ,
                beside=Beside("ak4", os.path.join(frame.REFERENCES,
                                                  "imfdb-07-Swedishak4hkg3a3.jpg"), 0.9, 0.0))
