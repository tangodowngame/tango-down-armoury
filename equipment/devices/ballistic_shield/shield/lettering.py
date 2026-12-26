"""Raised letters for the fine meshes, from Blender's own font."""
import bmesh
import bpy

from . import frame as F
from .shapes import Piece, merge


def text(body, u, v, height, d, side, align="LEFT", bold=0.0, wide=1.0, spacing=1.0):
    """Capitals `height` mm tall on the surface at d, read from the front (side 1) or the back (side -1)."""
    curve = bpy.data.curves.new("bs_text", "FONT")
    curve.body, curve.size = body, height / 0.69
    curve.align_x, curve.align_y = align, "CENTER"
    curve.offset, curve.extrude, curve.space_character = bold, 0.2, spacing
    curve.resolution_u = 6
    holder = bpy.data.objects.new("bs_text", curve)
    bpy.context.scene.collection.objects.link(holder)
    mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(holder)
    bpy.data.curves.remove(curve)
    p = Piece()
    p.bm.from_mesh(mesh)
    bpy.data.meshes.remove(mesh)
    p.loc = p.bm.verts.layers.float_vector["loc"]
    for vert in p.bm.verts:
        x, y, z = vert.co
        vert.co = (u - side * x * wide, d + side * z, v + y)
        vert[p.loc] = (u - side * x * wide, v + y, d)

    bmesh.ops.remove_doubles(p.bm, verts=p.bm.verts[:], dist=0.0001)
    bmesh.ops.recalc_face_normals(p.bm, faces=p.bm.faces[:])
    return p


def label():
    u, v, hw, hh = F.LABEL
    top, left = -(F.FACE + 1.5), u - hw + 6
    lines = (("BALLISTIC SHIELD", 5.6, 19.0, 0.10), ("SIZE  510 x 910 MM", 3.6, 9.5, 0.04), ("WEIGHT  9.5 KG", 3.6, 3.0, 0.04),
             ("SERIAL NO  00417", 3.6, -3.5, 0.04), ("INSPECT BEFORE USE", 3.6, -14.0, 0.04), ("DO NOT DRILL OR REPAINT", 3.6, -20.5, 0.04))
    return merge([text(t, left, v + y, h, top, -1, bold=b, spacing=1.08) for t, h, y, b in lines])


def police():
    u, v, _, _ = F.PANEL
    return text("POLICE", u, v, 66.0, F.PANEL_TOP, 1, "CENTER", bold=2.2, wide=1.0, spacing=1.06)
