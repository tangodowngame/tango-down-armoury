"""The two-stage suppressor: a wide first stage and a long, thinner second one. It screws on to the
barrel's thread, up to the nut. Origin: the middle of its rear face, on the bore."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import BORE_Z, MUZZLE, SUPPRESSED, Y, made, mm

BACK = Y(703.2)
LENGTH = BACK - (MUZZLE - SUPPRESSED)
WIDE, THIN, NECK = mm(27.0), mm(21.9), mm(17.4)  # published: 54 mm across. The rest is in proportion to the picture
STEP = LENGTH * 0.358  # where the first stage ends
SOCKET, SOCKET_R = mm(62.0), mm(10.75)
BORE_R, BORE = mm(6.3), mm(45.0)
SEGS = 32


def _round(at, r, corner, steps, over):
    """An outside corner rounded over, going forward."""
    return [(at - corner + corner * math.sin(a), r - over + over * math.cos(a)) for a in (math.pi / 2 * k / steps for k in range(steps + 1))]


def _body(bm):
    line = [(SOCKET, SOCKET_R), (mm(0.8), SOCKET_R), (0, SOCKET_R + mm(0.8)), (0, NECK - mm(0.6)), (mm(0.6), NECK), (mm(3.4), NECK),
            (mm(3.6), WIDE - mm(1.8)), (mm(5.2), WIDE), *_round(STEP, WIDE, mm(6.5), 4, WIDE - THIN - mm(0.5)),
            (STEP + mm(0.2), THIN), *_round(LENGTH, THIN, mm(6.5), 4, mm(6.5)), (LENGTH, mm(9.4)), (LENGTH - mm(1.4), mm(8.2)),
            (LENGTH - mm(1.4), BORE_R), (LENGTH - BORE, BORE_R)]
    mesh.lathe(bm, line, (0, BACK, BORE_Z), (0, -1, 0), SEGS)
    for f in bm.faces:
        if max(math.hypot(v.co.x, v.co.z - BORE_Z) for v in f.verts) < SOCKET_R + mm(0.05):
            f.material_index = 1


def build():
    crease(made.into(frame.SUPPRESSOR)("Suppressor", _body, [shading.CAN, shading.CAN_BORE], 0.2, (0.0, BACK, BORE_Z), 179, segments=1), 30)
