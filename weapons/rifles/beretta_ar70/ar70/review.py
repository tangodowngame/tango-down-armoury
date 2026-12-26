import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(520), Z(110)), (0.86, -0.76, 0.40), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(520), Z(110)), (-0.86, -0.76, 0.40), 50),
    "detail_left": ((0, Y(620), Z(95)), (0.36, -0.08, 0.10), 45),
    "detail_right": ((0, Y(620), Z(95)), (-0.36, -0.08, 0.12), 45),
    "detail_front": ((0, Y(165), Z(75)), (0.18, -0.20, 0.10), 45),
    "detail_grip": ((0, Y(700), Z(180)), (0.27, -0.06, 0.04), 45),
    "detail_well": ((0, Y(570), Z(130)), (0.12, -0.12, -0.24), 45),
    "detail_sight": ((0, Y(710), Z(40)), (0.12, 0.18, 0.10), 45),
}
REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("right", os.path.join(frame.REFERENCES, "imfdb-05-SC7090.jpg"), 0.96, 0.0))
