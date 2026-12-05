import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, mm

BORE_Z = frame.BORE_Z

BARREL = [(1000, mm(9.0)), (1545, mm(8.0)), (1545, mm(9.0)), (1600, mm(9.0)),
          (1600, mm(7.0)), (1806, mm(7.0))]
HIDER = (1806, 1950, mm(10.2))
BORE_R = mm(3.81)
PORTS, PORT_FROM, PORT_TO, PORT_W = 6, 1880, 1938, mm(3.0)
BLOCK = [(1452, 92), (1545, 92), (1545, 124), (1530, 134), (1530, 176), (1452, 178)]
BLOCK_HALF = mm(12.0)
HOOD = [(1479, 92), (1483, 74), (1494, 63), (1512, 63), (1522, 74), (1524, 92)]
HOOD_HALF = mm(7.0)


def _barrel(bm):
    y0 = Y(BARREL[0][0])
    prof = [(abs(Y(c) - y0), r) for c, r in BARREL]
    end = prof[-1][0]
    prof = [(0.0, 0.0)] + prof + [(end, BORE_R), (end - mm(20.0), BORE_R),
                                  (end - mm(20.0), 0.0)]
    mesh.lathe(bm, prof, (0.0, y0, BORE_Z), (0, -1, 0), 16)


def _hider(bm):
    c0, c1, r = HIDER
    mesh.cylinder(bm, (0.0, Y(c0), BORE_Z), (0.0, Y(c1), BORE_Z), r, 16)


def _hider_cuts(bm):
    c0, c1, r = HIDER
    mesh.cylinder(bm, (0.0, Y(c1) - mm(2.0), BORE_Z), (0.0, Y(PORT_FROM) - mm(3.0), BORE_Z),
                  r - mm(2.0), 16)
    y0, y1 = Y(PORT_FROM), Y(PORT_TO)
    for k in range(PORTS):
        a = 2 * math.pi * (k + 0.5) / PORTS
        d = (math.cos(a), math.sin(a))
        prof = mesh.fillet([(y1, -PORT_W / 2, PORT_W / 2), (y0, -PORT_W / 2, PORT_W / 2),
                            (y0, PORT_W / 2, PORT_W / 2), (y1, PORT_W / 2, PORT_W / 2)], 0.0, 3)
        rings = []
        for t in (r - mm(4.0), r + mm(3.0)):
            rings.append([(d[0] * t - d[1] * s, y, BORE_Z + d[1] * t + d[0] * s)
                          for y, s in prof])
        mesh.loft(bm, rings)


def _block(bm):
    mesh.slab(bm, [P(c, r) + (mm(4.0),) for c, r in BLOCK], -BLOCK_HALF, BLOCK_HALF, mm(2.0))
    mesh.slab(bm, [P(c, r) + (mm(3.0),) for c, r in HOOD], -HOOD_HALF, HOOD_HALF, mm(1.5))


def build():
    b = finish(part("FAL_Barrel", "Base", _barrel, "FAL_Blued"), mm(0.3))
    finish(part("FAL_FlashHider", "Base", _hider, "FAL_Blued"), mm(0.5), cut=_hider_cuts)
    finish(part("FAL_FrontSight", "Base", _block, "FAL_Blued"), mm(0.6))
    return b
