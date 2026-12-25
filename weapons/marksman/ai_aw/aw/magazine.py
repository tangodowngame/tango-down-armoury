"""The ten-round box magazine. It stands just proud of the stock, whose sides are cut away so that a
thumb and finger can reach the pads on its sides."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, side_slab

from magazines import round762

from . import frame, shading
from .frame import MAG, MAG_AT, P, Y, Z, made, mm, pts

HALF, WALL = mm(12.5), mm(0.9)
BODY = [(527.7, 172, 1), (621.4, 172, 1), (621.4, 254.2, 1.2), (528.4, 268.0, 1.6)]
LIPS = [(532.2, 175, 0), (532.2, 164.4, 1.5), (596, 164.4, 4), (606, 175, 0)]
PAD = [(546, 246, 5), (553, 233.5, 7), (560, 229.4, 7), (574, 229.4, 5), (583.6, 236, 3), (583.6, 256.8, 1.5),
       (546, 262.3, 3)]
RIB = [(535, 178, 2), (539, 178, 2), (539, 240, 2), (535, 240, 2)]
_R = round762.DIAMETER / 2
TOP = (mm(2.6), Z(163.4) - _R)
_NEXT = -(HALF - WALL - _R)
NEXT = (_NEXT, TOP[1] - math.sqrt(round762.DIAMETER ** 2 - (TOP[0] - _NEXT) ** 2))


def _body(bm):
    mesh.slab(bm, pts(BODY), -HALF, HALF, mm(1.6), steps=2)
    for side in (1, -1):
        side_slab(bm, side, pts(LIPS), mm(6.6), HALF - mm(0.6), mm(1.0))
        side_slab(bm, side, pts(PAD), HALF - mm(1), HALF + mm(3.2), mm(1.0), steps=2)


def _hollow(bm):
    mesh.box(bm, (-HALF + WALL, Y(619.8), Z(205)), (HALF - WALL, Y(529.4), Z(170)))


def _rounds(bm):
    y = Y(530.6)
    for x, z in (TOP, NEXT):
        round762.build(bm, (x, y, z), (0, -1, 0), (0, 0, 1), 0, 1, sides=14)
    with mesh.material(2):
        mesh.box(bm, (-HALF + WALL + mm(0.4), Y(618), Z(203)), (HALF - WALL - mm(0.4), Y(533.4), Z(190)))


def _capped(bm):
    import bmesh
    _rounds(bm)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=20)


def build():
    make = made.into(MAG)
    body = make("Magazine", _body, shading.MAGAZINE, 0.25, MAG_AT, 86, segments=1, cut=_hollow)
    crease(make("Rounds", _capped, [shading.BRASS, shading.COPPER, shading.MAGAZINE], 0.1, MAG_AT, 179, segments=1,
                parent=body), 50)
