import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import Y, mm

LENGTHS = {"carbine": (2082, 2868, mm(36.0), mm(33.5))}
DROP = mm(3.5)
GROOVES = 11
WALL = mm(3.0)


def _half(rear, front, r0, r1, top):
    def build(bm):
        y0, y1 = Y(rear), Y(front)
        length = y0 - y1
        prof = []
        pitch = length / (GROOVES + 1)
        for i in range(GROOVES + 1):
            t = i * pitch
            if i == 0:
                prof += [(t, 1.0)]
            else:
                prof += [(t - mm(2.0), 1.0), (t - mm(1.2), 0.955), (t + mm(1.2), 0.955),
                         (t + mm(2.0), 1.0)]
        prof += [(length, 1.0)]
        outer = [(t, (r0 + (r1 - r0) * t / length) * k) for t, k in prof]
        inner = [(length, r1 - WALL), (0, r0 - WALL)]
        sec = outer + inner
        axis = (0, -1, 0)
        up = mesh.axis_angle(axis, (0, 0, 1))
        a0, a1 = (up - math.pi / 2 + 0.04, up + math.pi / 2 - 0.04) if top else \
            (up + math.pi / 2 + 0.04, up + 3 * math.pi / 2 - 0.04)
        mesh.lathe_arc(bm, sec, (0, y0, frame.BORE_Z - DROP), axis, a0, a1, 10)
    return build


def build(length="carbine"):
    rear, front, r0, r1 = LENGTHS[length]
    out = []
    for name, top in (("M4_HandguardTop", True), ("M4_HandguardBottom", False)):
        h = part(name, "Base", _half(rear, front, r0, r1, top), "M4_Polymer")
        finish(h, mm(0.5), segments=1, angle=40)
        out.append(h)
    return out
