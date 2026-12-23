import bmesh
import bpy

from weapon_kit import mesh

from . import frame, reuse
from .frame import mm

COLLECTION = "Base_M16A4"
RING_R = mm(16.4)
RING = (mm(36.0), mm(43.5))


def _tower_ring(bm):
    new = bmesh.new()
    mesh.lathe(new, [(0, RING_R), (RING[1] - RING[0], RING_R)],
               (0, RING[0], frame.BORE_Z), (0, 1, 0), 32)
    bmesh.ops.recalc_face_normals(new, faces=new.faces)
    me = bpy.data.meshes.new("_ring")
    new.to_mesh(me)
    new.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def build():
    return reuse.smooth(reuse.copy("M4_Lower", "M16_Lower", COLLECTION, edit=_tower_ring))
