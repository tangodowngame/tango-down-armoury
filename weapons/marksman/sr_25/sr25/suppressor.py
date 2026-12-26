"""The long suppressor of the Mk 11. It slides over the front of the barrel and locks to the collar on the
gas block, so most of it lies behind the muzzle. The shared rifle suppressor is 190 mm long and made for a
flash hider; this one is 328 mm, so it is made with the gun."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import BORE_Z, P, Y, made, mm

REAR, FRONT = 3453.5, 4766.0
R, COLLAR_R = 17.2, 18.4
SEGS = 40
# column, and the angles round the tube, where it is dimpled
DIMPLES = ((4172, 0), (4310, 0), (4394, 0), (4500, 0), (4552, 1), (4594, 0), (4650, 1), (4682, 0))


def _can(bm):
    y0 = Y(REAR)

    def at(c, r):
        return (y0 - Y(c), mm(r))
    end = y0 - Y(FRONT)
    line = [at(4070, 0.0), at(4070, 12.3), at(REAR + 4, 12.3), (0, mm(12.9)), (0, mm(16.4)), (mm(1.0), mm(17.8)), (mm(3.0), mm(COLLAR_R)), at(3552, COLLAR_R),
            at(3562, 17.7), at(3566, R), at(4094, R), at(4097, R + 0.5), at(4106, R + 0.7), at(4116, R + 0.5), at(4119, R), at(4444, R), at(4446, R - 0.5), at(4453, R - 0.5),
            at(4455, R)]
    for k in range(6):  # the domed front
        a = math.radians(15 * k + 5)
        line.append((end - mm(10) * (1 - math.sin(a)), mm(R - 9.4 * (1 - math.cos(a)))))
    line += [(end, mm(6.6)), (end - mm(1.4), mm(5.6)), (end - mm(1.6), mm(4.3)), (end - mm(60), mm(4.3)), (end - mm(60), 0.0)]
    mesh.lathe(bm, line, (0, y0, BORE_Z), (0, -1, 0), SEGS)
    _latch(bm)


def _latch(bm):
    """The spring lever on top that locks it, and the ends of the lugs inside."""
    body = [(3448, 384, 0.6), (3448, 372, 0.6), (3476, 363, 1), (3521, 362, 0.6), (3521, 386, 0.6)]
    mesh.slab(bm, [(*P(c, r), mm(k)) for c, r, k in body], -mm(6.0), mm(6.0), mm(0.6), steps=1)
    for a in (38, 142, 218, 322):
        d = (math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
        mesh.lathe(bm, [(mm(15), mm(3.1)), (mm(19.2), mm(3.1)), (mm(19.6), mm(2.6)), (mm(19.6), 0.0)], (0, Y(3491), BORE_Z), d, 12)


def dimples():
    """(y, angle in degrees) of each dimple."""
    return [(Y(c), a + 30 * turned) for c, turned in DIMPLES for a in range(0, 360, 60)]


def build():
    ob = made.into(frame.SUPPRESSOR)("Suppressor", _can, shading.CAN, 0.2, (0.0, Y(REAR), BORE_Z), 179, segments=1)
    crease(ob, 34)
