import os

from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
THREEQ = ((0, Y(690), Z(130)), (-0.62, -0.62, 0.28), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, Y(690), Z(130)), (0.62, -0.62, 0.28), 50),
    "join_receiver_right": ((0, Y(640), Z(120)), (-0.33, -0.10, 0.11), 45),
    "join_receiver_left": ((0, Y(640), Z(120)), (0.33, -0.10, 0.11), 45),
    "join_hinge": ((0, Y(440), Z(120)), (-0.17, 0.10, 0.07), 45),
    "join_hinge_left": ((0, Y(440), Z(120)), (0.17, 0.10, 0.07), 45),
    "join_front": ((0, Y(1070), Z(110)), (-0.22, -0.20, 0.08), 45),
    "detail_sight": ((0, Y(515), Z(45)), (-0.10, 0.09, 0.07), 45),
    "detail_port": ((0, Y(700), Z(95)), (-0.17, -0.02, 0.06), 45),
    "detail_grip": ((0, Y(530), Z(220)), (-0.24, -0.08, 0.03), 45),
    "detail_well": ((0, Y(690), Z(190)), (0.13, -0.10, -0.16), 45),
    "detail_butt": ((0, Y(60), Z(220)), (-0.20, 0.20, 0.06), 45),
}
REVIEW = Review(frame.S, ("Base", frame.FRONT_552, frame.MAG), joins=JOINS, threeq=THREEQ, scale=1.0,
                beside=Beside("wp05", os.path.join(frame.REFERENCES, "wp-05-Caroline-pontet-p1000527.jpg"), 0.975, 0.0))
