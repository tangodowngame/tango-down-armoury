import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path[:0] = [os.path.dirname(HERE), os.path.join(REPO, "lib")]

from aug import frame

OUT = os.path.join(HERE, "fitted_parts.py")
BODY = "Black Metal"
GLASS = "Lens"
FURNITURE = "Army Metal"
RATIO = 0.21
PLANAR = 0.5
SMALL_RATIO = 0.07
PIN_RATIO = 0.02
HANDLE_RATIO = 0.2
FURNITURE_RATIOS = {"housing": 0.10, "butt": 0.07, "strip": 0.08, "foregrip": 0.08}
FOOT_Z, FOOT_FLAT = -90.3, -91.0
RING_FRONT, EYEPIECE, WIDTH = -129.0, 131.0, 58.0


def _import(source):
    bpy.ops.import_scene.fbx(filepath=source)
    bpy.context.view_layer.update()
    out, ends = {}, []
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        ends.append((min(c.y for c in corners), max(c.y for c in corners),
                     min(c.z for c in corners)))
        if ob.name in (BODY, GLASS, FURNITURE):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.transform(ob.matrix_world)
            out[ob.name] = bm
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    lo = min(e[0] for e in ends)
    hi = max(e[1] for e in ends)
    floor = min(e[2] for e in ends)
    return out, (lo, hi, floor)


def fit_matrix(lo, hi, floor):
    s = frame.OVERALL / (hi - lo)
    mid = (lo + hi) / 2
    to_readings = Matrix.Translation((0.0, s * mid, -s * floor))
    to_master = Matrix.Translation((0.0, -frame.GRIP_Y / 1000.0, -frame.GRIP_Z / 1000.0))
    return to_master @ to_readings @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(s, 4), s


def _islands(bm):
    bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for f in bm.faces:
        if f.index in seen:
            continue
        st, grp = [f], []
        seen.add(f.index)
        while st:
            a = st.pop()
            grp.append(a)
            for e in a.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        st.append(g)
        out.append(grp)
    return out


def _bounds(faces):
    vs = {v for f in faces for v in f.verts}
    lo = Vector([min(v.co[i] for v in vs) * 1000 for i in range(3)])
    hi = Vector([max(v.co[i] for v in vs) * 1000 for i in range(3)])
    return lo, hi


def _is_receiver(lo, hi):
    return lo.y < -150.0 and hi.y > 60.0 and hi.z > 110.0 and lo.z < 20.0


def _is_cap(lo, hi, tris):
    return -60.0 < lo.y and hi.y < -44.0 and lo.z > 80.0 and tris > 1000


def _is_pin(lo, hi, tris):
    return lo.y > 170.0 and hi.y - lo.y < 10.0 and hi.z - lo.z < 10.0 and tris > 1000


def _is_handle(lo, hi):
    return lo.x > 15.0 and lo.y > -180.0 and hi.y < -130.0 and hi.z < 70.0


def _furniture_piece(lo, hi):
    if lo.y < -100.0 and hi.y > 300.0:
        return "housing"
    if lo.y > 300.0 and lo.z < -80.0:
        return "butt"
    if lo.x > 10.0 and lo.y > 90.0 and hi.y < 190.0 and lo.z > 30.0:
        return "strip"
    if hi.y < -160.0 and lo.z < -80.0:
        return "foregrip"
    return None


def _is_seen_lens(lo, hi):
    return hi.y < -90.0 or lo.y > 60.0


def _copy(faces, slot=0):
    index, verts, polys = {}, [], []
    for f in faces:
        ids = []
        for v in f.verts:
            if v.index not in index:
                index[v.index] = len(verts)
                verts.append(tuple(v.co))
            ids.append(index[v.index])
        polys.append(ids)
    me = bpy.data.meshes.new("cc0")
    me.from_pydata(verts, [], polys)
    me.polygons.foreach_set("material_index", [slot] * len(polys))
    return me


def _flat_foot(me):
    co = [0.0] * (len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    for i in range(2, len(co), 3):
        if co[i] * 1000.0 < FOOT_Z:
            co[i] = FOOT_FLAT / 1000.0
    me.vertices.foreach_set("co", co)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-5)
    bm.to_mesh(me)
    bm.free()
    return me


def _reduce(me, ratio, planar=None, mirror=False):
    ob = bpy.data.objects.new("cc0_reduce", me)
    bpy.context.scene.collection.objects.link(ob)
    if planar:
        d = ob.modifiers.new("Planar", "DECIMATE")
        d.decimate_type = "DISSOLVE"
        d.angle_limit = math.radians(planar)
        ob.modifiers.new("Triangulate", "TRIANGULATE")
    d = ob.modifiers.new("Collapse", "DECIMATE")
    d.ratio = ratio
    d.use_collapse_triangulate = True
    d.use_symmetry = mirror
    d.symmetry_axis = "X"
    deps = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    return out


def load(source):
    raw, ends = _import(source)
    m, s = fit_matrix(*ends)
    for bm in raw.values():
        bm.transform(m)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    receiver, caps, lenses, handles, measured = None, [], [], [], {}
    furniture, pins = {}, []
    for grp in _islands(raw[BODY]):
        lo, hi = _bounds(grp)
        tris = sum(len(f.verts) - 2 for f in grp)
        if _is_receiver(lo, hi):
            assert receiver is None, "two receivers in the CC0 model"
            receiver = _reduce(_copy(grp), RATIO, PLANAR, mirror=True)
            measured["receiver"] = (tris, lo, hi)
        elif _is_cap(lo, hi, tris):
            caps.append(_reduce(_copy(grp), SMALL_RATIO))
        elif _is_pin(lo, hi, tris):
            pins.append(_reduce(_copy(grp), PIN_RATIO))
    for grp in _islands(raw[GLASS]):
        lo, hi = _bounds(grp)
        if _is_seen_lens(lo, hi):
            lenses.append(_reduce(_copy(grp, 1), SMALL_RATIO))
    for grp in _islands(raw[FURNITURE]):
        lo, hi = _bounds(grp)
        piece = _furniture_piece(lo, hi)
        if _is_handle(lo, hi):
            handles.append(_reduce(_copy(grp), HANDLE_RATIO))
        elif piece is not None:
            assert piece not in furniture, "two %s pieces in the CC0 model" % piece
            me = _copy(grp)
            if piece == "foregrip":
                _flat_foot(me)
            furniture[piece] = _reduce(me, FURNITURE_RATIOS[piece])
    for bm in raw.values():
        bm.free()
    assert len(handles) == 1, "expected one cocking handle, found %d" % len(handles)
    assert receiver is not None, "no receiver found in the CC0 model"
    assert len(caps) == 3, "expected the scope's three turret caps, found %d" % len(caps)
    assert len(lenses) == 2, "expected the objective and the eyepiece, found %d" % len(lenses)
    assert len(pins) == 3, "expected the housing's three pins, found %d" % len(pins)
    missing = set(FURNITURE_RATIOS) - set(furniture)
    assert not missing, "furniture pieces not found in the CC0 model: %s" % sorted(missing)
    pieces = {"receiver": [receiver], "caps": caps, "lenses": lenses, "handle": handles,
              "pins": pins, **{k: [v] for k, v in furniture.items()}}
    return pieces, s, measured


def report(receiver, scale, measured):
    tris, lo, hi = measured["receiver"]
    tube = [v.co * 1000 for v in receiver.vertices
            if v.co.y * 1000 > 30.0 and v.co.z * 1000 > 80.0]
    scope_axis = (min(p.z for p in tube) + max(p.z for p in tube)) / 2
    return {
        "scale": round(scale, 4),
        "source_tris": tris,
        "reduced_tris": len(receiver.polygons),
        "scope_axis_z_vs_reading": round(scope_axis - frame.RZ(frame.SCOPE_Z) * 1000, 1),
        "front_y_vs_ring_reading": round(lo.y - frame.RY(RING_FRONT) * 1000, 1),
        "eyepiece_y_vs_reading": round(hi.y - frame.RY(EYEPIECE) * 1000, 1),
        "width_vs_reading": round(hi.x - lo.x - WIDTH, 1),
    }


def _mesh_data(me):
    slots = {p.material_index for p in me.polygons}
    assert len(slots) == 1, "a piece on %d material slots" % len(slots)
    verts = [tuple(v.co) for v in me.vertices]
    faces = [tuple(p.vertices) for p in me.polygons]
    return verts, faces, slots.pop()


def write(pieces, scale, measured, source):
    lines = ["FIT_REPORT = %r" % report(pieces["receiver"][0], scale, measured),
             "EYEPIECE_Y = %r" % (measured["receiver"][2].y / 1000.0), ""]
    names = {}
    for key, meshes in pieces.items():
        names[key] = []
        for me in meshes:
            name = "_P%02d" % sum(len(v) for v in names.values())
            names[key].append(name)
            verts, faces, slot = _mesh_data(me)
            lines.append("%s = (" % name)
            lines.append("    [")
            lines.extend("        %r," % (v,) for v in verts)
            lines.append("    ],")
            lines.append("    [")
            lines.extend("        %r," % (f,) for f in faces)
            lines.append("    ],")
            lines.append("    %d," % slot)
            lines.append(")")
            lines.append("")
    lines.append("PIECES = {")
    lines.extend("    %r: [%s]," % (k, ", ".join(v)) for k, v in names.items())
    lines.append("}")
    with open(OUT, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("fit_cc0: wrote %s from %s" % (OUT, source))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if len(argv) != 1 or not os.path.isfile(argv[0]):
        raise SystemExit("fit_cc0.py: give the path of Steyr Aug_A1.fbx after --")
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob)
    pieces, scale, measured = load(argv[0])
    write(pieces, scale, measured, argv[0])


if __name__ == "__main__":
    main()
