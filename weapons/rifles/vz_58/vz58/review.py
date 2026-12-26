import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(1000), Z(200)), (-0.74, -0.74, 0.34), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(1000), Z(200)), (0.74, -0.74, 0.34), 50),
    "join_receiver_right": ((0, Y(900), Z(100)), (-0.40, -0.10, 0.14), 45),
    "join_receiver_left": ((0, Y(900), Z(100)), (0.40, -0.10, 0.14), 45),
    "join_stock": ((0, Y(560), Z(120)), (-0.22, 0.16, 0.12), 45),
    "join_front": ((0, Y(1560), Z(90)), (-0.24, -0.18, 0.09), 45),
    "detail_sight": ((0, Y(1170), Z(40)), (-0.13, 0.13, 0.10), 45),
    "detail_muzzle": ((0, Y(1930), Z(70)), (-0.15, -0.18, 0.06), 45),
}
REVIEW = Review(frame.K, ("Base", frame.FIXED, frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("wp01", os.path.join(frame.REFERENCES, "wp-01-Sa-58-JH01.jpg"), 0.94, 0.20))
