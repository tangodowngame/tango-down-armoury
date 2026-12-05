import math

import bmesh
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import stanag

mm = mesh.mm_

COLLECTION = "Mag_CMag"
CUT_Z = mm(-36.9)
TOP_Z = mm(32.3)
BOTTOM_Z = TOP_Z - mm(117.0)
DRUM_R = mm(51.5)
DRUM_X = mm(73.5)
DRUM_Z = BOTTOM_Z + DRUM_R
DRUM_FRONT, DRUM_BACK = mm(-53.5), mm(26.0)
DISC_R = mm(33.5)
NOTCHES = 16
NOTCH = mm(1.8)
N = 48
BRIDGE_HALF = mm(44.0)
BRIDGE_TOP = BOTTOM_Z + mm(38.0)
BRIDGE_STEP = BOTTOM_Z + mm(29.0)
TOWER_HALF = mm(16.0)
TOWER_POINTS = 32


def _top(bm):
    groups = stanag.load()
    loops = []
    for name in ("Body",):
        verts, polys = groups[name]
        tmp = bmesh.new()
        vs = [tmp.verts.new(v) for v in verts]
        for p in polys:
            try:
                tmp.faces.new([vs[i] for i in p])
            except ValueError:
                pass
        bmesh.ops.remove_doubles(tmp, verts=tmp.verts, dist=1e-6)
        bmesh.ops.dissolve_degenerate(tmp, dist=1e-7, edges=tmp.edges)
        if name == "Body":
            geom = list(tmp.verts) + list(tmp.edges) + list(tmp.faces)
            bmesh.ops.bisect_plane(tmp, geom=geom, plane_co=(0, 0, CUT_Z), plane_no=(0, 0, 1),
                                   clear_inner=True)
            loops = _boundary_loops(tmp)
            bmesh.ops.dissolve_limit(tmp, angle_limit=0.017, verts=list(tmp.verts),
                                     edges=list(tmp.edges), delimit={"NORMAL"})
        with mesh.material(0):
            _copy(tmp, bm)
        tmp.free()
    return max(loops, key=lambda lp: _extent(lp))


def _copy(src, bm):
    index = {v: bm.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try:
            mesh._face(bm, [index[v] for v in f.verts])
        except ValueError:
            pass


def _boundary_loops(bm):
    edges = [e for e in bm.edges if len(e.link_faces) == 1 and all(
        abs(v.co.z - CUT_Z) < 1e-5 for v in e.verts)]
    left = set(edges)
    loops = []
    while left:
        e = left.pop()
        loop = [e.verts[0], e.verts[1]]
        while True:
            nxt = None
            for e2 in loop[-1].link_edges:
                if e2 in left:
                    nxt = e2
                    break
            if nxt is None:
                break
            left.discard(nxt)
            v = nxt.other_vert(loop[-1])
            if v is loop[0]:
                break
            loop.append(v)
        loops.append([Vector(v.co) for v in loop])
    return loops


def _extent(loop):
    xs = [p.x for p in loop]
    ys = [p.y for p in loop]
    return (max(xs) - min(xs)) * (max(ys) - min(ys))


def _tower(bm, loop):
    loop = [Vector(p) for p in mesh.resample(loop + loop[:1], TOWER_POINTS + 1)[:-1]]
    cy = sum(p.y for p in loop) / len(loop)
    rings = []
    for z in (CUT_Z + mm(1.0), BRIDGE_TOP - mm(4.0)):
        rings.append([(p.x * 0.985, cy + (p.y - cy) * 0.985, z) for p in loop])
    mesh.loft(bm, rings)


def _scallop(a):
    g = (0.5 + 0.5 * math.cos(NOTCHES * a)) ** 4
    return NOTCH * g


def _drum(bm, side):
    cx, cz = side * DRUM_X, DRUM_Z
    d = DRUM_BACK - DRUM_FRONT

    def ring(t, r, scallop=False):
        pts = []
        for i in range(N):
            a = 2 * math.pi * i / N
            rr = r - (_scallop(a) if scallop else 0.0)
            pts.append((cx + rr * math.cos(a), DRUM_FRONT + t, cz + rr * math.sin(a)))
        return pts
    rings = [ring(mm(3.0), DISC_R), ring(0, DISC_R + mm(2.0)),
             ring(0, DRUM_R - mm(5.0), True), ring(mm(3.5), DRUM_R, True),
             ring(d - mm(3.5), DRUM_R, True), ring(d, DRUM_R - mm(5.0), True),
             ring(d, DISC_R + mm(2.0)), ring(d - mm(3.0), DISC_R)]
    mesh.loft(bm, rings)
    for y, ax in ((DRUM_FRONT + mm(3.0), (0, -1, 0)), (DRUM_BACK - mm(3.0), (0, 1, 0))):
        mesh.lathe(bm, [(0, mm(4.5)), (mm(1.2), mm(4.0)), (mm(1.6), 0)], (cx, y, cz), ax, 10)


def _bridge(bm):
    y0, y1 = DRUM_FRONT + mm(4.0), DRUM_BACK - mm(4.0)
    sec = mesh.fillet([(-BRIDGE_HALF, BOTTOM_Z), (BRIDGE_HALF, BOTTOM_Z),
                       (BRIDGE_HALF, BRIDGE_STEP), (TOWER_HALF, BRIDGE_STEP),
                       (TOWER_HALF, BRIDGE_TOP), (-TOWER_HALF, BRIDGE_TOP),
                       (-TOWER_HALF, BRIDGE_STEP), (-BRIDGE_HALF, BRIDGE_STEP)], mm(2.0), 1)
    mesh.extrude_y(bm, sec, y0, y1)
    mesh.box(bm, (-mm(12.5), y0 - mm(3.0), BOTTOM_Z - mm(4.0)),
             (mm(12.5), y0 + mm(1.0), BOTTOM_Z + mm(26.0)))
    mesh.lathe(bm, [(0, mm(4.0)), (mm(1.0), mm(3.6)), (mm(1.4), 0)],
               (0, y0 - mm(3.0), BOTTOM_Z + mm(11.0)), (0, -1, 0), 10)
    for side in (1, -1):
        x0, x1 = side * mm(15.0), side * mm(40.0)
        mesh.box(bm, (min(x0, x1), y0 - mm(0.6), BOTTOM_Z + mm(8.0)),
                 (max(x0, x1), y0 + mm(1.0), BOTTOM_Z + mm(24.0)))


def place(matrix, body_mat, brass_mat, copper_mat, collection=COLLECTION, prefix="CMAG"):
    def build(bm):
        loop = _top(bm)
        _tower(bm, loop)
        for side in (1, -1):
            _drum(bm, side)
        _bridge(bm)

    ob = part(prefix + "_Mag100", collection, stanag.built(build, matrix), body_mat)
    finish(ob, mm(0.4), segments=1, angle=50)
    ob.modifiers.remove(ob.modifiers["Bevel"])
    part(prefix + "_Rounds", collection, stanag.built(stanag.top_rounds(0, 1), matrix),
         [brass_mat, copper_mat], parent=ob)
    stanag.move(ob, matrix)
    return ob


def faces_by_axis(ob):
    me = ob.data
    rot = ob.matrix_world.to_3x3()
    area = {"X": 0.0, "Y": 0.0, "Z": 0.0}
    for p in me.polygons:
        n = rot @ p.normal
        k = "XYZ"[max(range(3), key=lambda i: abs(n[i]))]
        area[k] += p.area * 1e6
    return {k: round(v) for k, v in area.items()}
