import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import magazine
from .frame import P, Y, Z, mm

DRUM_R = mm(42)
DRUM_DEPTH = mm(56)
AXIS_X = DRUM_R + mm(1.5)
AXIS_Z = Z(140) - mm(4) - DRUM_R
DRUM_FRONT = (Y(229.5) + Y(274)) / 2 - DRUM_DEPTH / 2
SEGS = 22
FRONT_EDGE, REAR_EDGE = mm(6), mm(3)
PARTING = 0.45
ROUNDS = ((mm(20), 12), (mm(29.5), 18))
ROUND_R = mm(3.4)

TOWER = [(238.5, 95, 2.5), (235.5, 118, 0), (231.5, 140, 0), (229.5, 170, 0), (231, 220, 10),
         (269, 220, 10), (271.5, 170, 0), (268.5, 142, 0), (270, 136, 0), (274, 95, 2.5)]


def _tower(bm):
    pts = [(*P(c, r), mm(rad)) for c, r, rad in TOWER]
    mesh.slab(bm, pts, -magazine.HALF, magazine.HALF, mm(2), steps=1, segs=3)
    magazine.lips(bm)


def _arc(ct, cr, r, a0, a1, n):
    return [(ct + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cr + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def _drum(bm, side):
    r, d = DRUM_R, DRUM_DEPTH
    centre, axis = (side * AXIS_X, DRUM_FRONT, AXIS_Z), (0, 1, 0)
    body = [(mm(-0.8), 0.0)] + _arc(FRONT_EDGE, r - FRONT_EDGE, FRONT_EDGE, 180, 90, 2)
    t = d * PARTING
    body += [(t - mm(0.5), r), (t, r - mm(0.8)), (t + mm(0.5), r)]
    body += _arc(d - REAR_EDGE, r - REAR_EDGE, REAR_EDGE, 90, 0, 1)
    body += [(d - mm(0.6), r - mm(7.6)), (d - mm(2), r - mm(8)), (d - mm(2), 0.0)]
    mesh.lathe(bm, body, centre, axis, SEGS)
    with mesh.material(3):
        mesh.lathe(bm, [(d - mm(2.6), 0), (d - mm(2.6), r - mm(8.6)), (d - mm(0.8), r - mm(8.6)),
                        (d + mm(1.2), mm(18)), (d + mm(1.4), mm(8)), (d + mm(3.2), mm(7.4)),
                        (d + mm(3.4), 0)], centre, axis, SEGS)
    x, y, z = centre
    mesh.slab(bm, [(y + d + mm(3.0), z - mm(2.2), mm(0.5)), (y + d + mm(5.2), z - mm(2.2), mm(0.5)),
                   (y + d + mm(5.2), z + mm(2.2), mm(0.5)), (y + d + mm(3.0), z + mm(2.2), mm(0.5))],
              x - mm(9), x + mm(9), mm(0.5), steps=1, segs=1)


def _all(bm):
    _tower(bm)
    for side in (1, -1):
        _drum(bm, side)
    magazine.top_round(bm, segs=12)


def build():
    mag = part("MP5_MagCMag", "Mag_CMag", _all,
               ["MP5_Polymer", "MP5_Brass", "MP5_Gilding", "MP5_Smoke"], origin=magazine.ORIGIN)
    finish(mag, mm(0.5), segments=1, angle=60)
