import math

from mathutils import Vector

from . import fitted_parts


def trigger():
    verts, faces, pivot = fitted_parts.TRIGGER
    return verts, faces, pivot


def selector():
    verts, faces, pivot = fitted_parts.SELECTOR
    return verts, faces, pivot


def guard():
    return fitted_parts.GUARD


def grip():
    return fitted_parts.GRIP


def grip74():
    return fitted_parts.GRIP74


GRIP_SHARP = 45.0


def _put(bm, mesh, sharp=None):
    verts, faces = mesh
    vs = [bm.verts.new(Vector(p)) for p in verts]
    made = [bm.faces.new([vs[i] for i in f]) for f in faces]
    if sharp is not None:
        bm.normal_update()
        for f in made:
            f.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(sharp):
                e.smooth = False


def unbevel(ob):
    ob.modifiers.remove(ob.modifiers["Bevel"])


def build_grip(bm):
    _put(bm, grip(), GRIP_SHARP)


def build_grip74(bm):
    _put(bm, grip74(), GRIP_SHARP)


SELECTOR_SHARP = 30.0


def build_selector(bm):
    verts, faces, _ = selector()
    _put(bm, (verts, faces), SELECTOR_SHARP)


def build_guard(bm):
    verts, faces = guard()
    vs = [bm.verts.new(Vector(p)) for p in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])


def build(bm):
    verts, faces, _ = trigger()
    vs = [bm.verts.new(Vector(p)) for p in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
