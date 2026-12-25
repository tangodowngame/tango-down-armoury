import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(500), Z(110)), (-0.72, -0.72, 0.32), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(500), Z(110)), (0.72, -0.72, 0.32), 50),
    "join_receiver_right": ((0, Y(460), Z(85)), (-0.36, -0.10, 0.12), 45),
    "join_receiver_left": ((0, Y(460), Z(85)), (0.36, -0.10, 0.12), 45),
    "join_hinge": ((0, Y(290), Z(90)), (-0.17, 0.12, 0.08), 45),
    "join_hinge_left": ((0, Y(290), Z(90)), (0.17, 0.10, 0.07), 45),
    "join_front": ((0, Y(860), Z(70)), (-0.22, -0.18, 0.08), 45),
    "detail_sight": ((0, Y(365), Z(30)), (-0.11, 0.12, 0.08), 45),
    "detail_port": ((0, Y(545), Z(60)), (-0.17, -0.04, 0.07), 45),
    "detail_catch": ((0, Y(455), Z(135)), (-0.16, -0.08, -0.02), 45),
    "detail_well": ((0, Y(520), Z(115)), (0.10, -0.10, -0.16), 45),
    "detail_butt": ((0, Y(30), Z(140)), (-0.18, 0.16, 0.05), 45),
}
REVIEW = Review(frame.K, ("Base", frame.FRONT_SAR, frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("arm", os.path.join(frame.REFERENCES, "imfdb-05-Galil-arm-bayonet.jpg"), 1.25, 0.0))
