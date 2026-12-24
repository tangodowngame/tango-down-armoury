import os

from weapon_kit import build as kit
from weapon_kit.review import Beside, Review

from . import frame

Y, Z = frame.Y, frame.Z
MID = (0, Y(760), Z(200))

JOINS = {
    "threeq_left": (MID, (0.52, -0.58, 0.24), 50),
    "threeq_right": (MID, (-0.52, -0.58, 0.24), 50),
    "threeq_rear": (MID, (0.50, 0.60, 0.30), 50),
    "threeq_rear_right": (MID, (-0.50, 0.60, 0.30), 50),
    "join_port": ((0, Y(940), Z(170)), (-0.17, -0.05, 0.04), 45),
    "join_left": ((0, Y(900), Z(200)), (0.22, -0.03, 0.04), 45),
    "join_front": ((0, Y(1340), Z(130)), (0.15, -0.16, 0.07), 45),
    "join_front_right": ((0, Y(1330), Z(130)), (-0.16, -0.15, 0.06), 45),
    "join_rear_sight": ((0, Y(630), Z(90)), (0.13, 0.13, 0.09), 45),
    "join_hinge": ((0, Y(560), Z(140)), (-0.15, 0.08, 0.05), 45),
    "join_release": ((0, Y(530), Z(150)), (0.17, 0.05, 0.03), 45),
    "join_well": ((0, Y(1000), Z(270)), (0.15, -0.12, -0.10), 45),
    "detail_grip": ((0, Y(700), Z(330)), (-0.22, 0.03, 0.02), 45),
    "detail_grip_rear": ((0, Y(640), Z(350)), (0.12, 0.19, 0.04), 45),
    "detail_butt": ((0, Y(70), Z(235)), (0.16, 0.22, 0.09), 45),
    "detail_under": ((0, Y(1000), Z(260)), (0.12, -0.20, -0.20), 40),
}


class RailedReview(Review):
    """The side picture's gun wears its rails, so its silhouette is compared with them on."""

    def side(self, scene, path, whole=False):
        kit.show([frame.RAILS], True)
        try:
            return super().side(scene, path, whole)
        finally:
            kit.show([frame.RAILS], False)


REVIEW = RailedReview(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS, threeq=JOINS["threeq_left"],
                      scale=1.0, beside=Beside("wp01", os.path.join(frame.REFERENCES,
                                                                    "wp-01-HKUMP45.jpg"), 0.972, 0.0))
