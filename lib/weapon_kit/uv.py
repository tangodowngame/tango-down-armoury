import math

import bmesh
import bpy
from mathutils.geometry import intersect_tri_tri_2d

RES = 2048
PAD_PX = 12
ANGLE = 60.0


def shown_all():
    state = {c.name: (c.hide_viewport, c.hide_render) for c in bpy.data.collections
             if c.name != "Cutters"}
    for name in state:
        c = bpy.data.collections[name]
        c.hide_viewport = c.hide_render = False
    bpy.context.view_layer.update()
    return state


def put_back(state):
    for name, (hv, hr) in state.items():
        c = bpy.data.collections[name]
        c.hide_viewport, c.hide_render = hv, hr
    bpy.context.view_layer.update()


def apply_stacks(objects):
    deps = bpy.context.evaluated_depsgraph_get()
    for ob in objects:
        if not ob.modifiers:
            continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(deps),
                                             preserve_all_data_layers=True, depsgraph=deps)
        old = ob.data
        name = old.name
        ob.modifiers.clear()
        ob.data = me
        bpy.data.meshes.remove(old)
        me.name = name
        _dissolve_degenerate(me)
        used = {p.material_index for p in me.polygons}
        for i in reversed(range(len(me.materials))):
            if me.materials[i] is None and i not in used:
                me.materials.pop(index=i)


def _dissolve_degenerate(me):
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-7, edges=bm.edges)
    bm.to_mesh(me)
    bm.free()


def _edit(objects):
    bpy.ops.object.mode_set(mode="OBJECT") if bpy.context.object else None
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.reveal()
    bpy.ops.mesh.select_all(action="SELECT")


def _islands(bm, uv):
    seen, out = set(), []
    for f in bm.faces:
        if f in seen:
            continue
        stack, isl = [f], []
        seen.add(f)
        while stack:
            cur = stack.pop()
            isl.append(cur)
            for loop in cur.loops:
                other = loop.link_loop_radial_next
                if other is loop or other.face in seen:
                    continue
                if (loop[uv].uv - other.link_loop_next[uv].uv).length < 1e-6 and \
                        (loop.link_loop_next[uv].uv - other[uv].uv).length < 1e-6:
                    seen.add(other.face)
                    stack.append(other.face)
        out.append(isl)
    return out


def _shrunk(tri, share=0.003):
    c = (tri[0] + tri[1] + tri[2]) / 3
    return [p.lerp(c, share) for p in tri]


def _pull_apart(ob):
    """Where an island folds over itself, moves the faces that lie on others to islands of their
    own, so that one part of the surface is not painted with another's marks."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.active
    tris = {}
    for loops in bm.calc_loop_triangles():
        tri = [loop[uv].uv.copy() for loop in loops]
        if abs((tri[1] - tri[0]).cross(tri[2] - tri[0])) > 1e-12:
            tris.setdefault(loops[0].face, []).append(_shrunk(tri))

    def box(tri):
        return min(p.x for p in tri), min(p.y for p in tri), max(p.x for p in tri), max(p.y for p in tri)

    def clear(face, placed):
        for tri in tris.get(face, ()):
            a = box(tri)
            for b, other in placed:
                if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3] and \
                        intersect_tri_tri_2d(*tri, *other):
                    return False
        return True
    moved = 0
    for isl in _islands(bm, uv):
        left = set(isl)
        while left:
            first = max(left, key=lambda f: (f.calc_area(), -f.index))
            placed, stack, own = [], [first], []
            left.discard(first)
            while stack:
                cur = stack.pop(0)
                if not clear(cur, placed):
                    left.add(cur)
                    continue
                own.append(cur)
                placed += [(box(tri), tri) for tri in tris.get(cur, ())]
                for loop in cur.loops:
                    other = loop.link_loop_radial_next.face
                    if other in left:
                        left.discard(other)
                        stack.append(other)
            if left or len(own) < len(isl):
                moved += 1
                for f in own:
                    for loop in f.loops:
                        loop[uv].uv.x += 10.0 * moved
    bm.to_mesh(ob.data)
    bm.free()


def _boost(ob, wants, factor):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.active
    for isl in _islands(bm, uv):
        if not any(wants(f) for f in isl):
            continue
        loops = [loop for f in isl for loop in f.loops]
        c = sum((loop[uv].uv for loop in loops), loops[0][uv].uv * 0) / len(loops)
        for loop in loops:
            loop[uv].uv = c + (loop[uv].uv - c) * factor
    bm.to_mesh(ob.data)
    bm.free()


def _extent(objects):
    lo, hi = [1e9, 1e9], [-1e9, -1e9]
    for ob in objects:
        for d in ob.data.uv_layers.active.data:
            for i in (0, 1):
                lo[i], hi[i] = min(lo[i], d.uv[i]), max(hi[i], d.uv[i])
    return max(hi[0] - lo[0], hi[1] - lo[1])


def _no_nan(objects):
    for ob in objects:
        me = ob.data
        uv = me.uv_layers.active.data
        bad = [p for p in me.polygons
               if any(math.isnan(uv[i].uv[0]) or math.isnan(uv[i].uv[1]) for i in p.loop_indices)]
        if bad:
            print("uv: %s has %d faces with undefined UVs (areas %s)"
                  % (ob.name, len(bad), [round(p.area * 1e6, 4) for p in bad[:6]]))
            for p in bad:
                for i in p.loop_indices:
                    uv[i].uv = (0.0, 0.0)


def _size(ob):
    us = [d.uv for d in ob.data.uv_layers.active.data]
    return min(max(u[i] for u in us) - min(u[i] for u in us) for i in (0, 1))


def _fit(objects):
    lo, hi = [1e9, 1e9], [-1e9, -1e9]
    for ob in objects:
        for d in ob.data.uv_layers.active.data:
            for i in (0, 1):
                lo[i], hi[i] = min(lo[i], d.uv[i]), max(hi[i], d.uv[i])
    size = max(hi[0] - lo[0], hi[1] - lo[1])
    for ob in objects:
        for d in ob.data.uv_layers.active.data:
            d.uv = ((d.uv[0] - lo[0]) / size, (d.uv[1] - lo[1]) / size)


def unwrap(objects, boosts=None, apart=False):
    """`apart` splits the islands that smart project leaves lying over themselves."""
    for ob in objects:
        if not ob.data.uv_layers:
            ob.data.uv_layers.new(name="UVMap")
    _edit(objects)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(ANGLE), island_margin=0.0,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    if apart:
        bpy.ops.object.mode_set(mode="OBJECT")
        for ob in objects:
            _pull_apart(ob)
        _edit(objects)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    _no_nan(objects)
    _edit(objects)
    bpy.ops.uv.select_all(action="SELECT")
    boosts = {n: b for n, b in (boosts or {}).items() if n in {o.name for o in objects}}
    if boosts:
        bpy.ops.object.mode_set(mode="OBJECT")
        for name, (wants, factor) in boosts.items():
            _boost(bpy.data.objects[name], wants, factor)
        _fit(objects)
        _edit(objects)
        bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.object.mode_set(mode="OBJECT")
    _edit(objects)
    bpy.ops.uv.select_all(action="SELECT")
    for shape in ("CONCAVE", "CONVEX", "AABB"):
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="CARDINAL", scale=True,
                                margin_method="FRACTION", margin=PAD_PX / RES,
                                shape_method=shape)
        bpy.ops.object.mode_set(mode="OBJECT")
        small = min(_size(ob) for ob in objects)
        if _extent(objects) > 0.9 and small > 0.01:
            break
        print("uv: %s pack of %s reached %.3f of the square, its smallest part %.4f; "
              "packing again" % (shape, objects[0].name, _extent(objects), small))
        _fit(objects)
        _edit(objects)
        bpy.ops.uv.select_all(action="SELECT")
    else:
        raise RuntimeError("uv: no pack filled the square for %s" % objects[0].name)


def density(objects):
    uv_area = world_area = 0.0
    for ob in objects:
        me = ob.data
        uv = me.uv_layers.active.data
        for p in me.polygons:
            pts = [uv[i].uv for i in p.loop_indices]
            uv_area += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y
                               for i in range(len(pts)))) / 2
            world_area += p.area
    return math.sqrt(uv_area / world_area) * RES if world_area else 0.0


def rescale(objects, factor):
    for ob in objects:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        uv = bm.loops.layers.uv.active
        for f in bm.faces:
            for loop in f.loops:
                loop[uv].uv *= factor
        bm.to_mesh(ob.data)
        bm.free()


def unwrap_sets(sets, boosts=None, ceiling=None, apart=False):
    for objects in sets.values():
        unwrap(objects, boosts, apart)
    dens = {name: density(objects) for name, objects in sets.items()}
    low = min(list(dens.values()) + ([ceiling] if ceiling else []))
    for name, objects in sets.items():
        if dens[name] > low * 1.001:
            rescale(objects, low / dens[name])
    return {name: {"packed_px_per_m": round(d), "px_per_m": round(density(objects))}
            for (name, d), objects in zip(dens.items(), sets.values())}
