import math

import bmesh
import bpy
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import part

from . import frame, reuse, variants
from .frame import mm

COLLECTION = "Base_M16A4"
SHIFT = variants.VARIANTS["M16A4"]["muzzle_shift"]
SEGS = 24
REAR_Y = mm(-161.0)
END_Y = mm(-498.5) + SHIFT
JOURNAL_R = mm(9.3)
SLIM_R = mm(8.1)
CHAMBER_R = mm(12.4)
BORE_R = mm(2.8)
BORE_DEPTH = mm(45.0)
JOURNAL_Y = mm(-466.0)
TUBE_Z = frame.BORE_Z + mm(18.8)
NUT_CUT_Y = mm(-174.4)
HIDER_COLLAR = (mm(-499.0), mm(7.6), mm(8.8))
CAP_R = mm(21.9)
FITTED_CAP_R = mm(24.6)


def _barrel(bm):
    y = REAR_Y

    def at(v):
        return y - v
    prof = [(0, CHAMBER_R), (at(mm(-205)), CHAMBER_R), (at(mm(-226)), SLIM_R),
            (at(JOURNAL_Y + mm(2)), SLIM_R), (at(JOURNAL_Y), JOURNAL_R),
            (at(END_Y + mm(0.3)), JOURNAL_R), (at(END_Y), JOURNAL_R - mm(0.3)),
            (at(END_Y), BORE_R), (at(END_Y + BORE_DEPTH), BORE_R)]
    mesh.lathe(bm, prof, (0, y, frame.BORE_Z), (0, -1, 0), SEGS)
    for f in bm.faces:
        if all(math.hypot(v.co.x, v.co.z - frame.BORE_Z) < BORE_R + mm(0.05) for v in f.verts):
            f.material_index = 1
    mesh.cylinder(bm, (0, REAR_Y, TUBE_Z), (0, JOURNAL_Y - mm(4), TUBE_Z), mm(2.3), 10)
    _extension(bm)


def _extension(bm):
    before = set(bm.verts)
    bm.from_mesh(bpy.data.objects["M4_Barrel"].data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in before and v.co.y < mm(-160)],
                     context="VERTS")


def _hider(bm):
    """Its collar tucked under the barrel, its blind bore opened onto the barrel's own."""
    front, r_in, r_out = HIDER_COLLAR
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y < -0.9 and all(
        v.co.y > front and math.hypot(v.co.x, v.co.z - frame.BORE_Z) < mm(3.4)
        for v in f.verts)], context="FACES")
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.z - frame.BORE_Z)
        if v.co.y > front and r_in < r < r_out:
            v.co.x *= r_in / r
            v.co.z = frame.BORE_Z + (v.co.z - frame.BORE_Z) * r_in / r


def _nut(bm):
    cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                                 dist=1e-6, plane_co=(0, NUT_CUT_Y, 0), plane_no=(0, -1, 0),
                                 clear_outer=True)["geom_cut"]
    bmesh.ops.holes_fill(bm, edges=[e for e in cut if isinstance(e, bmesh.types.BMEdge)],
                         sides=0)


def _cap(bm):
    disc = [isl for isl in reuse.islands(bm) if max(v.co.y for v in isl) > mm(-326.5)]
    assert len(disc) == 1, "the fitted handguard cap's disc was not found"
    k = CAP_R / FITTED_CAP_R
    for v in disc[0]:
        v.co.x *= k
        v.co.z = frame.BORE_Z + (v.co.z - frame.BORE_Z) * k


def build():
    b = reuse.smooth(part("M16_Barrel", COLLECTION, _barrel, ["M4_Parkerised", "M4_Bore"]))
    move = Vector((0.0, SHIFT, 0.0))
    reuse.copy("M4_FlashHider", "M16_FlashHider", COLLECTION, move, b, _hider)
    reuse.copy("M4_FrontSightBase", "M16_FrontSightBase", COLLECTION, move, b)
    reuse.copy("M4_HandguardCap", "M16_HandguardCap", COLLECTION, move, b, _cap)
    reuse.copy("M4_BarrelNut", "M16_BarrelNut", COLLECTION, parent=b, edit=_nut)
    return b
