from weapon_kit import build as kit
from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
MID = (0, Y(700), Z(300))
THREEQ = (MID, (0.40, -0.42, 0.16), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": (MID, (-0.40, -0.42, 0.16), 50),
    "threeq_rear": (MID, (0.40, 0.42, 0.20), 50),
    "join_front": ((0, Y(230), Z(210)), (0.13, -0.13, 0.05), 45),
    "join_front_right": ((0, Y(230), Z(210)), (-0.13, -0.13, 0.05), 45),
    "join_port": ((0, Y(900), Z(220)), (-0.18, -0.03, 0.05), 45),
    "join_left": ((0, Y(820), Z(250)), (0.20, -0.03, 0.04), 45),
    "join_trigger": ((0, Y(700), Z(330)), (0.15, -0.05, 0.01), 45),
    "join_rear": ((0, Y(1200), Z(170)), (0.13, 0.14, 0.08), 45),
    "join_rear_right": ((0, Y(1200), Z(170)), (-0.13, 0.14, 0.08), 45),
    "join_front_sight": ((0, Y(350), Z(70)), (0.09, 0.12, 0.09), 45),
    "join_rear_sight": ((0, Y(1120), Z(70)), (-0.10, 0.11, 0.09), 45),
    "join_under": ((0, Y(480), Z(290)), (0.10, -0.10, -0.20), 40),
    "join_grip_foot": ((0, Y(850), Z(600)), (0.14, 0.05, -0.08), 45),
}


class ShortReview(Review):
    """The side picture's gun holds the 20-round magazine, so its outline is compared with that one in."""

    def side(self, scene, path, whole=False):
        kit.show([frame.MAG_20], True)
        kit.show([frame.MAG], False)
        try:
            return super().side(scene, path, whole)
        finally:
            kit.show([frame.MAG_20], False)
            kit.show([frame.MAG], True)


REVIEW = ShortReview(frame.FRAME, ("Base", frame.MAG_20), joins=JOINS, threeq=THREEQ, scale=1.0, beside=Beside("a1", frame.A1, 0.415, 0.0))
