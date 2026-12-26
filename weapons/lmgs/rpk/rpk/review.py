import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z

THREEQ = ((0, Y(900), Z(150)), (-0.95, -0.95, 0.42), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(900), Z(150)), (0.95, -0.95, 0.42), 50),
    "join_receiver": ((0, Y(1110), Z(100)), (-0.36, -0.10, 0.14), 45),
    "join_receiver_left": ((0, Y(1110), Z(100)), (0.36, -0.10, 0.14), 45),
    "join_stock": ((0, Y(1470), Z(170)), (0.42, 0.24, 0.20), 45),
    "join_front": ((0, Y(620), Z(80)), (-0.26, -0.20, 0.10), 45),
    "detail_sight": ((0, Y(890), Z(30)), (-0.14, 0.14, 0.12), 45),
    "detail_muzzle": ((0, Y(60), Z(60)), (-0.16, -0.22, 0.08), 45),
}
REVIEW = Review(frame.FRAME, ("Base", frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("rpk74", os.path.join(frame.REFERENCES, "imfdb-07-Soviet-RPK-74.jpg"), 0.998, 0.0))
