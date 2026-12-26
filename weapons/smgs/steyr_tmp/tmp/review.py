from weapon_kit import review

from . import frame

Y, Z = frame.Y, frame.Z
MIDDLE = (0, Y(620), Z(440))
THREEQ = (MIDDLE, (0.40, -0.34, 0.14), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": (MIDDLE, (-0.40, -0.34, 0.14), 50),
    "threeq_rear": (MIDDLE, (0.30, 0.42, 0.16), 50),
    "detail_front": ((0, Y(280), Z(200)), (0.18, -0.22, 0.08), 50),
    "detail_port": ((0, Y(800), Z(170)), (-0.20, -0.04, 0.10), 50),
    "detail_controls": ((0, Y(700), Z(290)), (0.26, -0.04, 0.02), 50),
    "detail_rear": ((0, Y(1020), Z(150)), (0.14, 0.20, 0.10), 50),
    "detail_under": ((0, Y(500), Z(400)), (-0.18, -0.16, -0.26), 50),
}


class Side(review.Review):
    def beside(self, scene, out):
        pass


REVIEW = Side(frame.FRAME, [c for c in frame.COLLECTIONS if c != "Cutters"], joins=JOINS, threeq=THREEQ, scale=1.0)
