import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import Y, Z, mm
from .k_receiver import BLOCK_REAR_Y, SHIFT

COLLECTION = "Foregrip_K"
BLOCK_FRONT_Y = Y(39) + SHIFT
SLEEVE = (BLOCK_REAR_Y - mm(1.5), Y(232) - mm(32))
SLEEVE_TOP, SLEEVE_BOTTOM = Z(68), Z(100) - mm(2.5)
SLEEVE_HALF = mm(19.5)
GRIP_Y = mm(-211.5)
GRIP_DEPTH, GRIP_HALF = mm(14), mm(13.5)
GRIP_LENGTH = mm(70)
GRIP_BOTTOM = SLEEVE_BOTTOM - GRIP_LENGTH
TAPER = 0.9
GROOVES, GROOVE_DEPTH = 5, mm(1.0)
BASE_R = mm(6)
N = 2.15
RING = 14


def _sleeve(bm):
    y0, y1 = SLEEVE
    outline = [(y0, SLEEVE_TOP, mm(1)), (y1, SLEEVE_TOP, mm(4)), (y1, SLEEVE_BOTTOM, mm(6)),
               (y0, SLEEVE_BOTTOM, mm(1))]
    mesh.slab(bm, outline, -SLEEVE_HALF, SLEEVE_HALF, mm(4), steps=2)


def _hand_stop(bm):
    yf = BLOCK_FRONT_Y
    top = frame.BORE_Z - mm(10)
    outline = [(yf + mm(0.5), top, mm(0.5)), (SLEEVE[0] + mm(4), top, 0.0),
               (SLEEVE[0] + mm(4), SLEEVE_BOTTOM + mm(1), 0.0),
               (yf + mm(15), SLEEVE_BOTTOM - mm(7), mm(10)),
               (yf + mm(8), SLEEVE_BOTTOM - mm(23), mm(6)),
               (yf + mm(1.5), SLEEVE_BOTTOM - mm(27), mm(4)),
               (yf - mm(3), SLEEVE_BOTTOM - mm(23), mm(4)),
               (yf - mm(0.5), SLEEVE_BOTTOM - mm(4), mm(12))]
    mesh.slab(bm, outline, -mm(10), mm(10), mm(4.5), steps=2)


def _grip_ring(z, inset=0.0):
    s = min(1.0, max(0.0, (SLEEVE_BOTTOM - z) / GRIP_LENGTH))
    w = 1 - (1 - TAPER) * s
    pts = []
    for k in range(RING):
        a = 2 * math.pi * k / RING
        c, sn = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / N), c) * (GRIP_HALF * w - inset)
        y = math.copysign(abs(sn) ** (2 / N), sn) * (GRIP_DEPTH * w - inset)
        pts.append((x, GRIP_Y + y, z))
    return pts


def _grip(bm):
    top = SLEEVE_BOTTOM
    rings = [_grip_ring(top + mm(3), mm(1)), _grip_ring(top), _grip_ring(top - mm(30))]
    z0, z1 = top - mm(34), GRIP_BOTTOM + BASE_R + mm(2)
    for k in range(GROOVES * 2 + 1):
        z = z0 + (z1 - z0) * k / (GROOVES * 2)
        rings.append(_grip_ring(z, GROOVE_DEPTH if k % 2 else 0.0))
    for deg in (30, 60, 80):
        a = math.radians(deg)
        rings.append(_grip_ring(GRIP_BOTTOM + BASE_R * (1 - math.sin(a)),
                                BASE_R * (1 - math.cos(a))))
    mesh.loft(bm, rings)


def _all(bm):
    _sleeve(bm)
    _hand_stop(bm)
    _grip(bm)


def build():
    ob = part("MP5K_Foregrip", COLLECTION, _all, "MP5_Furniture")
    ob["stipple"] = 1.0
    ob["od"] = 1.0
    finish(ob, mm(0.6), segments=2, angle=50)
