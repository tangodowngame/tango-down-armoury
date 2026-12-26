import os

from weapon_kit.review import Beside, Review
from weapon_kit.val import sizes

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(430), Z(80)), (-0.80, -0.80, 0.36), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(430), Z(80)), (0.80, -0.80, 0.36), 50),
    "join_receiver": ((0, Y(330), Z(60)), (-0.36, -0.14, 0.14), 45),
    "join_receiver_left": ((0, Y(330), Z(60)), (0.36, -0.14, 0.14), 45),
    "join_hinge": ((0, Y(225), Z(65)), (-0.22, 0.12, 0.10), 45),
    "join_hinge_left": ((0, Y(225), Z(65)), (0.22, 0.12, 0.10), 45),
    "join_front": ((0, Y(520), Z(45)), (-0.26, 0.12, 0.14), 45),
    "detail_muzzle": ((0, Y(760), Z(42)), (-0.13, -0.20, 0.07), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("vss", os.path.join(sizes.REFERENCES, "wp-01-AS-Val-VSS-Vintorez-noBG.png"), 0.93, 0.0))
