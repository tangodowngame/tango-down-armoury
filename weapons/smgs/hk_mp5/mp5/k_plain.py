import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import barrel, frame
from .frame import Z, mm
from .k_foregrip import BLOCK_FRONT_Y
from .k_receiver import HOUSING_BOTTOM_ROW
from .pdw_stock import CAP_FRONT_Y, CAP_HALF

COLLECTION = "Plain_K"
BARREL = mm(115)
OVERALL = mm(325)
MUZZLE_Y = frame.CHAMBER_Y - BARREL
CAP_REAR_Y = MUZZLE_Y + OVERALL
STUB_INTO = mm(4)
BORE_DEPTH = mm(8)

STEM_R, STEM = mm(2.4), mm(4.5)
WIRE_R = mm(1.3)
LOOP_HALF_H = mm(11) - WIRE_R
LOOP_FRONT = CAP_REAR_Y + STEM - mm(1.0)
LOOP_REAR = CAP_REAR_Y + mm(12) - WIRE_R
LOOP_Z = frame.BORE_Z
LOOP_CORNERS = (mm(1.5), mm(3.5))
WIRE_SEGS = 10
SLING = (0.0, LOOP_REAR, LOOP_Z)


def _barrel(bm):
    length = BLOCK_FRONT_Y + STUB_INTO - MUZZLE_Y
    r = barrel.MUZZLE_R
    mesh.lathe(bm, [(BORE_DEPTH, 0), (BORE_DEPTH, barrel.BORE_R), (0, barrel.BORE_R),
                    (0, r - mm(1.2)), (mm(1.0), r), (length, r), (length, 0)],
               (0, MUZZLE_Y, frame.BORE_Z), (0, 1, 0), 32)


def _cap(bm):
    y0, y1 = CAP_FRONT_Y, CAP_REAR_Y
    zb = Z(HOUSING_BOTTOM_ROW)
    cap = [(y0, Z(39), mm(3)), (y1 - mm(5), Z(39), mm(5)), (y1, Z(46), mm(3)),
           (y1, zb, mm(3)), (y0, zb, 0.0)]
    mesh.slab(bm, cap, -CAP_HALF, CAP_HALF, mm(2), steps=2)
    mesh.lathe(bm, [(-mm(1.0), 0), (-mm(1.0), STEM_R), (STEM - mm(1.4), STEM_R),
                    (STEM - mm(0.5), STEM_R - mm(0.7)), (STEM, STEM_R - mm(1.5)),
                    (STEM + mm(0.3), 0)], (0, y1, LOOP_Z), (0, 1, 0), 12)
    _loop(bm)


def _loop(bm):
    y0, y1 = LOOP_FRONT, LOOP_REAR
    z0, z1 = LOOP_Z - LOOP_HALF_H, LOOP_Z + LOOP_HALF_H
    front, rear = LOOP_CORNERS
    path = mesh.fillet([(y0, z0, front), (y1, z0, rear), (y1, z1, rear), (y0, z1, front)], 0.0,
                       segs=3)
    _closed_wire(bm, path, WIRE_R, WIRE_SEGS)


def _closed_wire(bm, path, r, segs):
    side = Vector((1.0, 0.0, 0.0))
    n = len(path)
    rings = []
    for i, (y, z) in enumerate(path):
        (ya, za), (yb, zb) = path[i - 1], path[(i + 1) % n]
        t = Vector((0.0, yb - ya, zb - za)).normalized()
        out = side.cross(t)
        p = Vector((0.0, y, z))
        rings.append([bm.verts.new(p + (side * math.cos(a) + out * math.sin(a)) * r)
                      for a in (2 * math.pi * k / segs for k in range(segs))])
    for i in range(n):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((r0[k], r1[k], r1[j], r0[j]))


def build():
    cap = part("MP5K_EndCap", COLLECTION, _cap, "MP5_Steel")
    cap["rub"] = 0.5
    finish(cap, mm(0.6), segments=1, angle=40)
    b = part("MP5K_BarrelPlain", COLLECTION, _barrel, "MP5_Blued")
    b["rub"] = 1.0
    finish(b, mm(0.35), segments=1, angle=50)
