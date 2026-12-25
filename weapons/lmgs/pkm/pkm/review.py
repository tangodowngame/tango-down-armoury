from weapon_kit import review as kit

from . import frame
from .frame import B, K


class Review(kit.Review):

    def beside(self, scene, out):
        """Nothing to lay beside: the left side is only shown on a gun with other furniture."""


THREEQ = ((0, K.Y(900), K.Z(150)), (-0.90, -0.95, 0.40), 50)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": ((0, K.Y(900), K.Z(150)), (0.90, -0.95, 0.40), 50),
    "threeq_rear": ((0, K.Y(500), K.Z(150)), (-0.62, 0.80, 0.36), 50),
    "join_receiver": ((0, K.Y(700), K.Z(120)), (-0.42, -0.10, 0.14), 45),
    "join_feed": ((0, K.Y(830), K.Z(90)), (-0.30, -0.20, 0.16), 45),
    "join_port": ((0, K.Y(740), K.Z(120)), (0.42, -0.12, 0.12), 45),
    "join_front": ((0, B.Y(715), K.Z(80)), (-0.26, -0.22, 0.10), 45),
    "join_handle": ((0, B.Y(470), K.Z(60)), (-0.30, -0.16, 0.16), 45),
    "join_grip": ((0, B.Y(270), B.Z(140)), (0.30, -0.12, 0.02), 45),
    "join_stock": ((0, B.Y(110), B.Z(110)), (-0.40, 0.30, 0.12), 45),
}
REVIEW = Review(frame.C, ("Base", frame.BOX, frame.BELT), joins=JOINS, threeq=THREEQ, scale=1.0)
