import bpy
from mathutils.bvhtree import BVHTree


def _tree(ob, dg):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    vs = [ob.matrix_world @ v.co for v in me.vertices]
    ps = [list(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps), vs


def _nearest(a, b):
    ta, va = a
    tb, vb = b
    best = 1e9
    for t, vs in ((tb, va), (ta, vb)):
        for v in vs:
            hit = t.find_nearest(v, best)
            if hit[0] is not None and hit[3] < best:
                best = hit[3]
    return best


def measure(groups, pairs):
    shown = {c.name: c.hide_viewport for c in bpy.data.collections}
    obs = {n: bpy.data.objects[n] for names in groups.values() for n in names}
    hidden = {n: ob.hide_viewport for n, ob in obs.items()}
    for c in bpy.data.collections:
        c.hide_viewport = False
    for ob in obs.values():
        ob.hide_viewport = False
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    trees = {n: _tree(ob, dg) for n, ob in obs.items()}
    out = []
    for a, b in pairs:
        overlap, near, where = False, 1e9, None
        for na in groups[a]:
            for nb in groups[b]:
                if trees[na][0].overlap(trees[nb][0]):
                    overlap = True
                d = _nearest(trees[na], trees[nb])
                if d < near:
                    near, where = d, (na, nb)
        out.append({"a": a, "b": b, "overlap": overlap, "nearest_mm": round(near * 1000, 2),
                    "between": where})
    for name, h in shown.items():
        bpy.data.collections[name].hide_viewport = h
    for n, h in hidden.items():
        obs[n].hide_viewport = h
    bpy.context.view_layer.update()
    return out
