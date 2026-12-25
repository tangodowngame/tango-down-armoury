import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(1000), Z(200)), (-0.80, -0.80, 0.36), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(1000), Z(200)), (0.80, -0.80, 0.36), 50),
    "join_receiver": ((0, Y(840), Z(120)), (-0.36, -0.10, 0.14), 45),
    "join_receiver_left": ((0, Y(840), Z(120)), (0.36, -0.10, 0.14), 45),
    "join_stock": ((0, Y(450), Z(180)), (-0.36, 0.20, 0.18), 45),
    "join_front": ((0, Y(1650), Z(100)), (-0.26, -0.20, 0.10), 45),
    "detail_sight": ((0, Y(1160), Z(50)), (-0.14, 0.14, 0.12), 45),
    "detail_muzzle": ((0, Y(1930), Z(90)), (-0.14, -0.20, 0.08), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("wp", os.path.join(frame.REFERENCES, "wp-01-AK-47-type-II-noBG.png"), 0.916, 0.0))
