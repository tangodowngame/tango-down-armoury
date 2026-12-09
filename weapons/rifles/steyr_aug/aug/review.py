from weapon_kit.review import Review

from . import frame
from .frame import R

X = 0.0


def at(y, z):
    return (X, *R(y, z))


JOINS = {
    "join_receiver_housing": (at(10.0, 190.0), (0.16, -0.10, 0.06), 45),
    "join_receiver_housing_right": (at(10.0, 190.0), (-0.16, -0.10, 0.06), 45),
    "join_scope_arms": (at(-30.0, 235.0), (0.22, -0.06, 0.10), 40),
    "join_mag_well": (at(180.0, 120.0), (-0.16, -0.10, -0.16), 45),
    "join_mag_well_front": (at(150.0, 115.0), (0.0, -0.25, -0.05), 50),
    "join_guard_grip": (at(20.0, 90.0), (0.20, -0.06, -0.08), 45),
    "join_foregrip": (at(-138.0, 150.0), (-0.18, -0.10, -0.06), 45),
    "join_handle": (at(-110.0, 195.0), (0.18, -0.04, 0.10), 45),
    "join_butt": (at(380.0, 130.0), (0.18, 0.16, 0.0), 45),
    "three_quarter": (at(0.0, 150.0), (-0.70, -0.55, 0.40), 50),
    "three_quarter_left": (at(0.0, 150.0), (0.70, 0.55, 0.35), 50),
}

REVIEW = Review(frame.FRAME, frame.COLLECTIONS[:-1], joins=JOINS,
                threeq=JOINS["three_quarter_left"])
