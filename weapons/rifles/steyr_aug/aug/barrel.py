import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import RY, RZ
from .shading import material

mm = mesh.mm_

SIDES = 24
BORE = RZ(186.0)
BARREL = (-330.0, -110.0, 8.3)
HIDER = ((0.0, 9.4), (3.0, 9.4), (3.6, 9.0), (36.0, 9.0), (36.0, 10.3), (44.0, 10.3),
         (45.0, 10.0), (61.0, 10.0), (62.0, 10.2), (67.0, 10.2), (68.0, 8.6), (75.0, 8.6))
MOUTH_R, PRONG_END = 6.2, 36.0
BORE_R, BORE_END = 2.85, 64.0
SLOT_W, SLOT_LEN, SLOTS = 3.2, 30.0, 4
FLATS = (46.5, 59.5, 8.2)
GAS_BLOCK = (-188.0, -126.0, 11.0)
GAS_CYLINDER = (-15.0, 175.0, 6.5)
HINGE_Y, HINGE_HALF_X, HINGE_Z = (-148.0, -126.0), 9.0, (152.0, 176.0)
HINGE_CORNER, HINGE_FOOT = 7.0, 1.0


def build_barrel(bm):
    y0, y1, r = BARREL
    mesh.cylinder(bm, (0.0, RY(y0), BORE), (0.0, RY(y1), BORE), mm(r), SIDES)
    profile = [(BORE_END, 0.0), (BORE_END, BORE_R), (PRONG_END, BORE_R),
               (PRONG_END, MOUTH_R), (0.0, MOUTH_R)] + list(HIDER) + [(HIDER[-1][0], 0.0)]
    before = set(bm.faces)
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in profile], (0.0, frame.MUZZLE_Y, BORE),
               (0, 1, 0), SIDES, phase=math.pi / SIDES)
    for f in set(bm.faces) - before:
        c = f.calc_center_median()
        if math.hypot(c.x, c.z - BORE) < mm(MOUTH_R + 0.1) and c.y > frame.MUZZLE_Y + mm(0.1):
            f.material_index = 1


def hider_cut(bm):
    y0 = frame.MUZZLE_Y
    for k in range(SLOTS):
        turn = mesh.about((0.0, y0, BORE), (0, 1, 0), 360.0 * k / SLOTS)
        with mesh.transformed(bm, turn):
            mesh.box(bm, (mm(MOUTH_R - 1.5), y0 - mm(2.0), BORE - mm(SLOT_W / 2)),
                     (mm(12.0), y0 + mm(SLOT_LEN), BORE + mm(SLOT_W / 2)))
    t0, t1, half = FLATS
    for side in (-1.0, 1.0):
        x0, x1 = sorted((side * mm(half), side * mm(13.0)))
        mesh.box(bm, (x0, y0 + mm(t0), BORE - mm(12.0)), (x1, y0 + mm(t1), BORE + mm(12.0)))


def build_gas(bm):
    y0, y1, r = GAS_BLOCK
    mesh.cylinder(bm, (0.0, RY(y0), BORE), (0.0, RY(y1), BORE), mm(r), SIDES)
    x, z, rc = GAS_CYLINDER
    mesh.cylinder(bm, (mm(x), RY(y0), RZ(z)), (mm(x), RY(y1), RZ(z)), mm(rc), 16)
    (y0, y1), hx, (z0, z1) = HINGE_Y, HINGE_HALF_X, HINGE_Z

    def plan(inset):
        corner = [(-hx + inset, y0 + inset), (hx - inset, y0 + inset), (hx - inset, y1 - inset),
                  (-hx + inset, y1 - inset)]
        return mesh.fillet(corner, HINGE_CORNER - inset, 4)
    rings = [(plan(HINGE_FOOT), z0), (plan(0.0), z0 + HINGE_FOOT), (plan(0.0), z1)]
    mesh.loft(bm, [[(mm(x), RY(y), RZ(z)) for x, y in ring] for ring, z in rings])


def build():
    finish(part("AUG_Barrel", "Base", build_barrel,
                [material("Parkerised"), material("Bore")]), mm(0.4), segments=1,
           cut=hider_cut)
    finish(part("AUG_GasBlock", "Base", build_gas, material("Parkerised")), mm(0.6),
           segments=1)
