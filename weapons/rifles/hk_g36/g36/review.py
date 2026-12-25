import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.K.Y, frame.K.Z

THREEQ = ((0, Y(1500), Z(480)), (0.66, -0.68, 0.31), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, Y(1500), Z(480)), (-0.66, -0.68, 0.31), 50),
    "threeq_rear": ((0, Y(1900), Z(480)), (0.57, 0.75, 0.33), 50),
    "join_hinge": ((0, Y(2314), Z(420)), (-0.20, 0.12, 0.08), 45),
    "join_well": ((0, Y(1650), Z(600)), (0.20, -0.10, -0.08), 45),
    "join_front": ((0, Y(600), Z(400)), (0.22, -0.20, 0.08), 45),
}
REVIEW = Review(frame.K, ("Base", frame.FRONT_K, frame.HANDLE_K, frame.STOCK_K, "Mag_G36"),
                joins=JOINS, threeq=THREEQ, scale=0.5,
                beside=Beside("kv", os.path.join(frame.REFERENCES, "imfdb-10-HKG36KR.jpg"),
                              0.976, 0.0))
