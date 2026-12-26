from weapon_kit import review

from . import frame

Y, P = frame.Y, frame.P


class Alone(review.Review):
    """No picture shows a cut-down gun from the left, so there is nothing to stand beside that view."""

    def beside(self, scene, out):
        pass


MID = (0.0, Y(400), P(400, 60)[1])
THREEQ = (MID, (-0.62, -0.60, 0.34), 45)
JOINS = {
    "threeq_right": THREEQ,
    "threeq_left": (MID, (0.62, -0.60, 0.34), 45),
    "threeq_rear": (MID, (-0.55, 0.66, 0.36), 45),
    "threeq_under": (MID, (0.50, -0.45, -0.60), 45),
    "detail_action": ((0.0, *P(340, 45)), (-0.24, -0.06, 0.10), 45),
    "detail_lever": ((0.0, *P(310, 32)), (-0.08, 0.13, 0.17), 45),
    "detail_guard": ((0.0, *P(305, 85)), (-0.22, -0.06, -0.03), 45),
    "detail_under": ((0.0, *P(390, 60)), (-0.10, -0.08, -0.26), 45),
    "detail_muzzle": ((0.0, *P(610, 28)), (-0.10, -0.20, 0.08), 45),
    "detail_handle": ((0.0, *P(205, 100)), (-0.20, 0.20, 0.06), 45),
}
REVIEW = Alone(frame.FRAME, ("Base",), joins=JOINS, threeq=THREEQ, scale=1.0, reference_mask=lambda rgb: rgb.mean(axis=2) < 0.8)
