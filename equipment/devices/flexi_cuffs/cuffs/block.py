"""The double locking block: a waisted body, a slot right through it for each strap, and a pawl window over each slot."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from . import sizes as z
from .sheet import GAP, SIZE, pack

X, V, W = z.BLOCK_X / 2, z.BLOCK_V / 2, z.BLOCK_W / 2
OUTLINE = [(X - 2.4, -V), (X, -V + 2.4), (X - 0.9, -3.5), (X - 0.9, 3.5), (X, V - 2.4), (X - 2.4, V)]
CHAMFER = 0.9
WINDOW = (1.5, 5.3, -4.0, 7.0)      # x and v of the right-hand pawl window
WINDOW_DEEP = 1.6


def _prism(bm, outline, rings):
    """rings are (w, how far the outline is drawn in)."""
    made = []
    for w, by in rings:
        made.append([bm.verts.new((x - math.copysign(by, x), v - math.copysign(by, v) * (abs(v) > V - 3), w)) for x, v in outline])
    n = len(outline)
    for a, b in zip(made, made[1:]):
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(made[0][::-1])
    bm.faces.new(made[-1])


def _box(bm, lo, hi, tip=None):
    """A box; tip draws in the -v end, by so much in x and in w."""
    lo, hi = Vector(lo), Vector(hi)
    place = Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*(hi - lo), 1.0))
    verts = bmesh.ops.create_cube(bm, size=1.0, matrix=place)["verts"]
    if tip:
        for v in verts:
            if v.co.y < (lo.y + hi.y) / 2:
                v.co.x += math.copysign(tip[0], (lo.x + hi.x) / 2 - v.co.x)
                v.co.z -= math.copysign(tip[1], v.co.z)
    return verts


def _both(fn):
    for side in (1, -1):
        fn(side)


def _span(side, a, b):
    return (min(side * a, side * b), max(side * a, side * b))


def _object(name, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _carved():
    body, cut = bmesh.new(), bmesh.new()
    _prism(body, OUTLINE + [(-x, -v) for x, v in OUTLINE], ((-W, CHAMFER), (-W + CHAMFER, 0), (W - CHAMFER, 0), (W, CHAMFER)))

    def slot(side):
        x0, x1 = _span(side, z.SLOT_X - z.SLOT[0] / 2, z.SLOT_X + z.SLOT[0] / 2)
        _box(cut, (x0, -V - 1, -z.SLOT[1] / 2), (x1, V + 1, z.SLOT[1] / 2))
        x0, x1 = _span(side, WINDOW[0], WINDOW[1])
        for face in (1, -1):
            w0, w1 = _span(face, W - WINDOW_DEEP, W + 1)
            _box(cut, (x0, WINDOW[2], w0), (x1, WINDOW[3], w1))

    _both(slot)
    obj, tool = _object("block", body), _object("block_cut", cut)
    mod = obj.modifiers.new("Cut", "BOOLEAN")
    mod.object, mod.operation, mod.solver, mod.use_self = tool, "DIFFERENCE", "EXACT", False
    done = bpy.data.meshes.new_from_object(obj.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bm = bmesh.new()
    bm.from_mesh(done)
    for o in (obj, tool):
        mesh = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(mesh)
    bpy.data.meshes.remove(done)
    return bm


def _bosses(bm):
    def boss(side):
        x0, x1 = _span(side, z.ROOT_X - 2.05, z.ROOT_X + 2.05)
        _box(bm, (x0, -V - z.BOSS, -5.1), (x1, -V + 3.2, 5.1), tip=(0.15, 0.35))
    _both(boss)


def low(sheet):
    bm = _carved()
    _bosses(bm)
    bmesh.ops.dissolve_limit(bm, angle_limit=0.001, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < math.radians(30)
    _lay_out(bm, sheet)
    return bm


def _groups(bm):
    """Faces that share a plane, or nearly do across a smooth edge."""
    seen, out = set(), []
    for start in bm.faces:
        if start in seen:
            continue
        seen.add(start)
        group, todo = [], [start]
        while todo:
            f = todo.pop()
            group.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g not in seen and g.normal.angle(start.normal) < math.radians(30) and e.calc_face_angle(0) < math.radians(30):
                        seen.add(g)
                        todo.append(g)
        out.append(group)
    return out


def _hidden(f):
    c = f.calc_center_median()
    return abs(abs(c.x) - z.SLOT_X) <= z.SLOT[0] / 2 + 0.05 and abs(c.z) <= z.SLOT[1] / 2 + 0.05 and abs(f.normal.y) < 0.5


def _lay_out(bm, sheet):
    uv = bm.loops.layers.uv.new("UVMap")
    flat, boxes = [], []
    for group in _groups(bm):
        n = sum((f.normal * f.calc_area() for f in group), Vector()).normalized()
        across = Vector((0, 1, 0)) if abs(n.y) < 0.7 else Vector((1, 0, 0))
        a = (across - n * across.dot(n)).normalized()
        b = n.cross(a)
        share = 0.3 if _hidden(group[0]) else 1.0 if abs(n.z) > 0.9 else 0.75
        at = {loop: (loop.vert.co.dot(a) * share, loop.vert.co.dot(b) * share) for f in group for loop in f.loops}
        if max(q[1] for q in at.values()) - min(q[1] for q in at.values()) > max(q[0] for q in at.values()) - min(q[0] for q in at.values()):
            at = {k: (q[1], -q[0]) for k, q in at.items()}
        x0, y0 = (min(q[k] for q in at.values()) for k in (0, 1))
        flat.append({k: (q[0] - x0, q[1] - y0) for k, q in at.items()})
        boxes.append(tuple(max(q[k] for q in flat[-1].values()) for k in (0, 1)))
    scale, spots = pack(boxes, sheet.block_box, sheet.band_box(), GAP)
    print("flexi_cuffs: strap at %.1f px/mm, block at %.1f" % (sheet.scale, scale))
    for i, at in enumerate(flat):
        for loop, (x, y) in at.items():
            loop[uv].uv = ((spots[i][0] + x * scale) / SIZE, (spots[i][1] + y * scale) / SIZE)


def high():
    """The carved body again, with the pawls, grip ribs, pull arrows and mould marks that only the bake sees."""
    bm = _carved()
    _bosses(bm)

    def dress(side):
        for face in (1, -1):
            floor, top = W - WINDOW_DEEP, W
            # the pawl: a tongue with a gap round three sides and three teeth towards the slot
            x0, x1 = _span(side, WINDOW[0] + 0.8, WINDOW[1] - 0.8)     # clear of the walls by more than the bake reaches
            w0, w1 = _span(face, floor - 0.2, floor + 0.55)
            _box(bm, (x0, WINDOW[2] - 0.1, w0), (x1, WINDOW[3] - 1.3, w1))
            for k in range(3):
                v = WINDOW[2] + 5.2 + k * 1.5
                w0, w1 = _span(face, floor, floor + 0.95)
                _box(bm, (x0, v, w0), (x1, v + 0.75, w1))
            # grip ribs over the outer wall
            for k in range(5):
                x0r, x1r = _span(side, 9.6, 13.0)
                w0, w1 = _span(face, top - 0.3, top + 0.35)
                _box(bm, (x0r, -5.4 + k * 2.4, w0), (x1r, -4.4 + k * 2.4, w1))
            # arrows that point the way the tail is pulled
            for k in range(2):
                v = -6.4 - k * 2.4
                _slab(bm, [(side * 0.0, v - 1.7), (side * 3.4, v), (side * 3.4, v + 1.0), (side * 0.0, v - 0.7)], face, top - 0.2, top + 0.35)

    _both(dress)
    return bm


def _slab(bm, outline, face, w0, w1):
    low_ring = [bm.verts.new((x, v, face * w0)) for x, v in outline]
    top_ring = [bm.verts.new((x, v, face * w1)) for x, v in outline]
    faces = [bm.faces.new(low_ring), bm.faces.new(top_ring)]
    faces += [bm.faces.new((low_ring[i], low_ring[(i + 1) % 4], top_ring[(i + 1) % 4], top_ring[i])) for i in range(4)]
    bmesh.ops.recalc_face_normals(bm, faces=faces)
