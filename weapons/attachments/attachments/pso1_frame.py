"""The PSO-1's axis and the two pictures it is traced from; see pso1.py for the origin."""
from weapon_kit.mesh import mm_ as mm

AXIS_IN, AXIS_UP = mm(17.4), mm(88.0)
FRONT = -mm(135.7)  # the front rim
AXIS = (-AXIS_IN, AXIS_UP)

PX = 0.15355  # mm per pixel of the enlarged picture of the right side
AXIS_ROW = 237.0
PX_LEFT = 0.1800  # and of the left
LEFT_ZERO, LEFT_ROW = 121.0, 303.0


def right(x, y):
    """A point of the right side's enlargement, as (y, z) from the origin."""
    return FRONT + mm((1756.0 - x) * PX), AXIS_UP + mm((AXIS_ROW - y) * PX)


def left(x, y):
    """The same off the left side's enlargement."""
    return FRONT + mm((x - LEFT_ZERO) * PX_LEFT), AXIS_UP + mm((LEFT_ROW - y) * PX_LEFT)
