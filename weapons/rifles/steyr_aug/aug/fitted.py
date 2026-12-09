import math

import bmesh
import bpy

from . import fitted_parts, frame

SHARP = 35.0


def _mesh(data):
    verts, faces, slot = data
    me = bpy.data.meshes.new("cc0")
    me.from_pydata(verts, [], [list(f) for f in faces])
    me.polygons.foreach_set("material_index", [slot] * len(faces))
    return me


def _pieces(key):
    return [_mesh(data) for data in fitted_parts.PIECES[key]]


def _shade(me):
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(SHARP))


def _object(name, meshes, materials, origin):
    bm = bmesh.new()
    for me in meshes:
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    bmesh.ops.translate(bm, verts=bm.verts, vec=tuple(-c for c in origin))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    _shade(me)
    for m in materials:
        me.materials.append(bpy.data.materials[m])
    ob = bpy.data.objects.new(name, me)
    bpy.data.collections["Base"].objects.link(ob)
    ob.parent = bpy.data.objects[frame.ROOT]
    ob.matrix_parent_inverse.identity()
    ob.location = origin
    w = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    w.keep_sharp = True
    w.mode = "FACE_AREA"
    return ob


def build(anodised, lens):
    _object("AUG_Receiver", _pieces("receiver"), [anodised], (0.0, 0.0, 0.0))
    _object("AUG_Scope", _pieces("caps") + _pieces("lenses"), [anodised, lens], (0.0, 0.0, 0.0))


def furniture(material):
    housing = _object("AUG_Housing", _pieces("housing") + _pieces("butt") + _pieces("strip"),
                      [material], (0.0, 0.0, 0.0))
    foregrip = _object("AUG_Foregrip", _pieces("foregrip"), [material], (0.0, 0.0, 0.0))
    return housing, foregrip


def pins(material):
    return _object("AUG_Pins", _pieces("pins"), [material], (0.0, 0.0, 0.0))


def handle(name, material, origin):
    return _object(name, _pieces("handle"), [material], origin)


def eyepiece_y():
    return fitted_parts.EYEPIECE_Y


def report():
    return dict(fitted_parts.FIT_REPORT)
