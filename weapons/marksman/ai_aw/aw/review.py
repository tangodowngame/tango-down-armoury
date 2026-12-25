import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(700), Z(170)), (-0.95, -0.95, 0.42), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(700), Z(170)), (0.95, -0.95, 0.42), 50),
    "join_receiver": ((0, Y(540), Z(170)), (-0.36, -0.14, 0.14), 45),
    "join_receiver_left": ((0, Y(540), Z(170)), (0.36, -0.14, 0.14), 45),
    "join_stock": ((0, Y(260), Z(230)), (-0.42, 0.16, 0.12), 45),
    "join_front": ((0, Y(940), Z(170)), (-0.24, -0.16, 0.08), 45),
    "detail_muzzle": ((0, Y(1450), Z(150)), (-0.16, -0.24, 0.08), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG, frame.SCOPE), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("imfdb02", os.path.join(frame.REFERENCES, "imfdb-02-Arctic-Warfare-Folding-Stock.jpg"),
                              0.975, 0.0))
