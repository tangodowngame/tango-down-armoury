"""The two things that screw on to the tube's thread: the long plain sleeve many guns wore, and the big suppressor.
The shared pistol suppressor does not fit: its collar is 22 mm across and its thread 13.5 mm, and this tube is 21.6 mm."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import BORE_Z, JACKET, MOUTH, Y, made, mm

SLEEVE_BACK, SLEEVE_FRONT, SLEEVE_R = Y(151.6), MOUTH - mm(40.0), mm(12.7)  # published for the pistol with its sleeve on: 322 mm

CAN_BACK = Y(152.0)
CAN_LENGTH, CAN_R, CAN_NECK = mm(205.0), mm(21.0), mm(14.2)
SOCKET_R = JACKET + mm(0.12)
BORE_R, BORE = mm(6.0), mm(45.0)


def _sleeve(bm):
    n = SLEEVE_BACK - SLEEVE_FRONT
    mouth = SLEEVE_BACK - MOUTH + mm(0.4)
    r, e = SLEEVE_R, mm(0.9)
    line = [(0, SOCKET_R + mm(0.5)), (0, r - mm(0.5)), (mm(0.5), r), (n - e, r), (n - e * 0.3, r - e * 0.3), (n, r - e), (n, mm(9.6)), (n - mm(0.7), mm(9.0)), (mouth, mm(9.0)), (mouth, SOCKET_R), (mm(0.5), SOCKET_R)]
    mesh.lathe(bm, line, (0, SLEEVE_BACK, BORE_Z), (0, -1, 0), 40, closed=True)


def _round(at, r, corner, steps, way):
    """An outside corner rounded over, going forward (way 1) or starting from the rear (way -1)."""
    turns = [math.pi / 2 * k / steps for k in range(steps + 1)]
    if way < 0:
        return [(at + corner - corner * math.cos(a), r - corner + corner * math.sin(a)) for a in turns]
    return [(at - corner + corner * math.sin(a), r - corner + corner * math.cos(a)) for a in turns]


def _can(bm):
    n, socket = CAN_LENGTH, CAN_BACK - MOUTH + mm(1.0)
    neck = mm(7.0)
    line = [(socket, SOCKET_R), (mm(0.8), SOCKET_R), (0, SOCKET_R + mm(0.8)), (0, CAN_NECK - mm(0.6)), (mm(0.6), CAN_NECK), (neck, CAN_NECK), *_round(neck, CAN_R, mm(4.0), 4, -1),
            (mm(24.0), CAN_R), (mm(24.3), CAN_R - mm(0.6)), (mm(25.7), CAN_R - mm(0.6)), (mm(26.0), CAN_R),
            (n - mm(17.0), CAN_R), (n - mm(16.7), CAN_R - mm(0.6)), (n - mm(15.3), CAN_R - mm(0.6)), (n - mm(15.0), CAN_R), *_round(n, CAN_R, mm(3.0), 3, 1),
            (n, mm(9.0)), (n - mm(1.6), mm(7.6)), (n - mm(1.6), BORE_R), (n - BORE, BORE_R)]
    mesh.lathe(bm, line, (0, CAN_BACK, BORE_Z), (0, -1, 0), 40)
    for f in bm.faces:
        if max(math.hypot(v.co.x, v.co.z - BORE_Z) for v in f.verts) < SOCKET_R + mm(0.05):
            f.material_index = 1


def build():
    crease(made.into(frame.SLEEVE)("Sleeve", _sleeve, shading.SLEEVE, 0.2, (0.0, SLEEVE_BACK, BORE_Z), 179, segments=1), 30)
    crease(made.into(frame.SUPPRESSOR)("Suppressor", _can, [shading.CAN, shading.CAN_BORE], 0.2, (0.0, CAN_BACK, BORE_Z), 179, segments=1), 32)
