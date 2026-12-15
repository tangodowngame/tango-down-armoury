from weapon_kit.review import Review

from . import frame
from .frame import P

J = lambda c, r, x=0.0: (x, *P(c, r))

JOINS = {
    "join_housing_right": (J(300, 110), (-0.22, -0.02, -0.04), 45),
    "join_housing_left": (J(300, 110), (0.22, -0.02, -0.04), 45),
    "join_forend_sight": (J(590, 70), (-0.16, -0.10, 0.05), 45),
    "join_forend_under": (J(500, 130), (-0.10, -0.06, -0.18), 45),
    "join_hinge_stock": (J(60, 110), (-0.14, 0.12, -0.05), 45),
    "join_grip_mag": (J(280, 285), (-0.12, 0.10, -0.12), 45),
    "join_grip_back": (J(236, 175), (0.10, 0.18, 0.02), 45),
    "join_cover_knob": (J(390, 38), (-0.10, 0.08, 0.10), 45),
    "three_quarter": (J(380, 150), (-0.45, -0.40, 0.25), 50),
    "three_quarter_left": (J(380, 150), (0.45, 0.40, 0.25), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS,
                threeq=JOINS["three_quarter"])
