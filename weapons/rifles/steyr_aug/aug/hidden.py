import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

EPS = 0.001
ANTI = -0.995
LEVEL = 0.00005
CUT = ("AUG_Housing", "AUG_Receiver", "AUG_Scope", "AUG_Pins")
COVERS = CUT + ("AUG_Button", "AUG_GasBlock", "AUG_Barrel", "AUG_SlingLoop")


def _tris(obs):
    deps = bpy.context.evaluated_depsgraph_get()
    verts, tris, owner, normals = [], [], [], []
    for ob in obs:
        ev = ob.evaluated_get(deps)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        m = ob.matrix_world
        base = len(verts)
        verts.extend(m @ v.co for v in me.vertices)
        for t in me.loop_triangles:
            a, b, c = (verts[base + i] for i in t.vertices)
            n = (b - a).cross(c - a)
            if n.length < 1e-12:
                continue
            tris.append(tuple(base + i for i in t.vertices))
            owner.append(ob.name)
            normals.append(n.normalized())
        ev.to_mesh_clear()
    return verts, tris, owner, normals


def _inside(p, a, b, c, n):
    return all((v - u).cross(p - u).dot(n) >= -1e-9 for u, v in ((a, b), (b, c), (c, a)))


def _covered(p, n, name, bvh, verts, tris, owner, normals):
    for _, _, j, _ in bvh.find_nearest_range(p, EPS):
        if j is None or owner[j] == name:
            continue
        if n.dot(normals[j]) > ANTI:
            continue
        a, b, c = (verts[i] for i in tris[j])
        n2 = normals[j]
        if (a - p).dot(n) < -LEVEL:
            continue
        q = p - n2 * n2.dot(p - a)
        if _inside(q, a, b, c, n2):
            return True
    return False


def remove():
    bpy.context.view_layer.update()
    obs = [bpy.data.objects[n] for n in COVERS if n in bpy.data.objects]
    verts, tris, owner, normals = _tris(obs)
    bvh = BVHTree.FromPolygons(verts, tris, epsilon=0.0)
    removed = {}
    for ob in obs:
        if ob.name not in CUT:
            continue
        m = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        gone = []
        for f in bm.faces:
            pts = [m @ v.co for v in f.verts]
            n = (m.to_3x3() @ f.normal).normalized()
            if n.length < 0.5:
                continue
            cen = sum(pts, Vector()) / len(pts)
            edges = [(p + q) / 2 for p, q in zip(pts, pts[1:] + pts[:1])]
            probe = [cen] + [cen.lerp(p, 0.97) for p in pts + edges]
            if all(_covered(p, n, ob.name, bvh, verts, tris, owner, normals) for p in probe):
                gone.append(f)
        removed[ob.name] = sum(len(f.verts) - 2 for f in gone)
        bmesh.ops.delete(bm, geom=gone, context="FACES_ONLY")
        bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
        bm.to_mesh(ob.data)
        bm.free()
    return removed

