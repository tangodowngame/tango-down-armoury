"""Five coloured wires, each whole and cut. They run from the box to a patch of tape and mean nothing."""
from mathutils import Vector

from . import sizes as z
from .shapes import Shape, curve

STEP, SIDES = 5.6, 8
SPRING = {"Red": ((-10, 4, 7), (-6, -4, 9)), "Blue": ((9, 3, 6), (-8, 0, 9)), "Yellow": ((-9, 2, 8), (10, -2, 6)),
          "Green": ((-8, 3, 8), (9, 2, 7)), "Black": ((7, 6, 13), (8, -4, 12))}


def path(name):
    return curve(z.WIRES[name], STEP)


def whole(name):
    s = Shape("wire_" + name)
    s.tube(path(name), z.WIRE_R, SIDES, "wire_" + name.lower())
    return s


def cut(name):
    """The same run with a gap near its middle and both ends sprung apart."""
    s = Shape("wire_%s_cut" % name)
    pts = path(name)
    middle = len(pts) // 2
    for piece, spring in ((pts[:middle], SPRING[name][0]), (pts[:middle:-1], SPRING[name][1])):
        n = len(piece) - 1
        bent = [p + Vector(spring) * (k / n) ** 2.5 for k, p in enumerate(piece)]
        s.tube(bent, z.WIRE_R, SIDES, "wire_" + name.lower(), ends=(False, True))
        way = (bent[-1] - bent[-2]).normalized()
        s.tube([bent[-1] - way, bent[-1] + way * 5], 1.5, 6, "copper", ends=(False, True))
    return s
