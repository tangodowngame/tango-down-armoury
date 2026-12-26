import math

import bmesh
import bpy

from weapon_kit import mesh
from weapon_kit.scene import _parent, world

from . import reuse
from .frame import mm

COLLECTION = "Base_M16A2"
CUT_Z = mm(85.5)
FRONT_Y = mm(-153.0)
SEAT_Y, SEAT_Z = mm(-22.4), mm(114.2)
BELOW = mm(78.0)
EDGE = mm(0.7)

# side outline in mm (y, z, corner radius), traced from the side photographs
OUTLINE = [(-153.0, 78.0, 0), (-153.0, 121.3, 12.0), (-34.4, 131.7, 0), (-22.4, 132.5, 0),
           (-22.4, 114.2, 0), (30.0, 114.2, 0), (30.0, 88.4, 0), (12.0, 88.4, 0),
           (9.4, 85.8, 0), (9.4, 78.0, 0)]
WINDOW = [(-149.3, 90.6, 10.0), (-21.9, 90.6, 5.0), (-39.5, 119.4, 4.5), (-149.3, 119.4, 10.0)]
WINDOW_ROUND = mm(1.5)
# the raised ears ahead of the sight
EARS = [(-20.0, 114.2), (-20.0, 132.5), (-22.4, 132.5), (-34.4, 131.7), (-34.8, 124.1),
        (-30.3, 115.1), (-27.0, 114.2)]
EAR_HALF = mm(11.6)
# height, how far back the web's rounded rear reaches there, how deep the rounding is
REAR = [(140.0, 9.2, 9.0), (114.2, 9.2, 9.0), (96.0, 15.9, 10.5), (93.0, 17.4, 11.0),
        (91.4, 20.0, 11.5), (90.6, 23.9, 12.0), (78.0, 23.9, 12.0)]
CHANNEL = [(-4.6, 122.3), (4.6, 122.3), (7.9, 125.4), (7.9, 145.0), (-7.9, 145.0),
           (-7.9, 125.4)]
SCOPE_HOLE = (mm(-91.0), mm(4.0))
WHEEL_SLOT = ((mm(-20.5), mm(98.8)), (mm(5.2), mm(109.2)))
WHEEL_Y = mm(-7.8)
WHEEL_R, WHEEL_TEETH, WHEEL_CUT = mm(13.6), 38, mm(1.2)
LATCH_NOTCH = (mm(-0.1), mm(4.6), mm(9.1), mm(88.6))
DETENT = (mm(-7.8), mm(97.0), mm(0.9))
SIGHT_DROP = mm(-2.0)
# the aperture's upright leaf, which stands proud of its ears on the detachable handle
LEAF_FROM, LEAF_DROP = mm(126.2), mm(-3.2)
APERTURE = (mm(-6.85), mm(127.2))
# how far the block under the leaf reaches past it, so that their ends do not lie together
BLOCK_WIDER = 1.18
PORT_LINER = (mm(-139.9), mm(-1.4))


def _pts(points):
    return [tuple(mm(v) for v in p) for p in points]


def _solid(build):
    bm = bmesh.new()
    build(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def _object(bm):
    me = bpy.data.meshes.new("_solid")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("_solid", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _combine(steps):
    """The first solid with each later one joined to it, cut from it or intersected with it."""
    obs = [_object(bm) for _, bm in steps]
    for (operation, _), ob in zip(steps[1:], obs[1:]):
        m = obs[0].modifiers.new(operation, "BOOLEAN")
        m.operation, m.solver, m.object = operation, "EXACT", ob
    bpy.context.view_layer.update()
    ev = obs[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = bmesh.new()
    out.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    for ob in obs:
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
    return out


def _rear(half):
    def build(bm):
        rings = []
        for z, y, deep in REAR:
            z, y, deep = mm(z), mm(y), mm(deep)
            arc = [(half * math.cos(math.pi * i / 16), y - deep + deep * math.sin(math.pi * i / 16))
                   for i in range(17)]
            rings.append([(x, v, z) for x, v in [(-half, mm(-170)), (half, mm(-170))] + arc])
        mesh.loft(bm, rings)
    return build


def _handle(half):
    def body(bm):
        mesh.slab(bm, _pts(OUTLINE), -half, half, EDGE, steps=1, segs=6)

    def ears(bm):
        mesh.slab(bm, _pts(EARS), -EAR_HALF, EAR_HALF, mm(0.6), steps=1)

    def window(side):
        return lambda bm: mesh.flared_cut(bm, _pts(WINDOW), -side * mm(0.5), side * half,
                                          WINDOW_ROUND, steps=2, segs=5)

    def seat(bm):
        mesh.box(bm, (-mm(20), SEAT_Y, SEAT_Z), (mm(20), mm(40), mm(150)))

    def cuts(bm):
        (y0, z0), (y1, z1) = WHEEL_SLOT
        mesh.box(bm, (-mm(20), y0, z0), (mm(20), y1, z1))

    def detent(bm):
        y, z, r = DETENT
        for x in (-half, half):
            mesh.cylinder(bm, (x - mm(1.5), y, z), (x + mm(1.5), y, z), r, 10)

    def notch(bm):
        y0, y1, x, z = LATCH_NOTCH
        mesh.box(bm, (x, y0, mm(70)), (mm(20), y1, z))

    def hole(bm):
        y, r = SCOPE_HOLE
        mesh.cylinder(bm, (0, y, mm(112)), (0, y, mm(130)), r, 16)
    return _combine([
        ("", _solid(body)), ("INTERSECT", _solid(_rear(half))), ("UNION", _solid(ears)),
        ("DIFFERENCE", _solid(seat)),
        ("DIFFERENCE", _solid(lambda bm: mesh.extrude_y(bm, _pts(CHANNEL), mm(-175), mm(-10)))),
        ("DIFFERENCE", _solid(window(1))), ("DIFFERENCE", _solid(window(-1))),
        ("DIFFERENCE", _solid(cuts)), ("DIFFERENCE", _solid(notch)),
        ("DIFFERENCE", _solid(hole)), ("DIFFERENCE", _solid(detent))])


def _above(bm, keep_above):
    """Cuts the mesh at CUT_Z and leaves one side of it, open along the cut."""
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7,
                           plane_co=(0, 0, CUT_Z), plane_no=(0, 0, 1),
                           clear_inner=keep_above, clear_outer=not keep_above)


def _rim(bm, verts=None):
    return [e for e in bm.edges if len(e.link_faces) == 1
            and all(abs(v.co.z - CUT_Z) < 1e-6 for v in e.verts)
            and (verts is None or e.verts[0] in verts)]


def _split_at(bm, edges, points):
    """Puts a vertex into the open edges wherever one of the points lies along them."""
    for p in points:
        for e in edges:
            a, b = e.verts
            d = b.co - a.co
            t = (p - a.co).dot(d) / d.length_squared
            if 1e-4 < t < 1 - 1e-4 and (a.co + d * t - p).length < mm(0.06):
                _, v = bmesh.utils.edge_split(e, a, t)
                v.co = p
                edges = [x for x in edges if x is not e] + [
                    x for x in v.link_edges if len(x.link_faces) == 1]
                edges = list(dict.fromkeys(edges))
                break


def _forging(bm, handle=_handle):
    """The shared receiver's body below, the handle above, welded where the neck is plain."""
    rail = bpy.data.objects["M4_Rail"]
    before = set(bm.verts)
    bm.from_mesh(rail.data)
    bmesh.ops.translate(bm, verts=[v for v in bm.verts if v not in before], vec=world(rail))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=mm(0.02))
    past, back = PORT_LINER
    for isl in list(reuse.islands(bm)):
        if len(isl) < 60 and max(v.co.z for v in isl) < CUT_Z:
            for v in isl:
                if v.co.y < past:
                    v.co.y += back
    _above(bm, False)
    rim = {v for e in _rim(bm) for v in e.verts}
    half = max(v.co.x for v in rim)
    top = handle(half)
    _above(top, True)
    me = bpy.data.meshes.new("_handle")
    top.to_mesh(me)
    top.free()
    below = set(bm.verts)
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    above = {v for v in bm.verts if v not in below}
    _split_at(bm, _rim(bm, above), [v.co.copy() for v in rim])
    _split_at(bm, _rim(bm, below), [v.co.copy() for e in _rim(bm) for v in e.verts
                                    if v not in below])
    bmesh.ops.remove_doubles(bm, verts=list({v for e in _rim(bm) for v in e.verts}),
                             dist=mm(0.06))
    left = _rim(bm)
    if left:
        bmesh.ops.holes_fill(bm, edges=left, sides=0)
    left = _rim(bm)
    assert not left, "the handle did not close on the receiver: %s" % [
        [tuple(round(c * 1000, 2) for c in v.co) for v in e.verts] for e in left[:8]]
    big = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=big, quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm, dist=mm(0.005), edges=bm.edges)


def _spread(isl):
    """Sets the drum's screw thread and the left screw's slot off the faces beside them."""
    xs, ys, zs = zip(*(v.co for v in isl))
    if max(ys) - min(ys) < mm(6) and max(xs) > mm(10) > -min(xs) - mm(1):
        y, z = (max(ys) + min(ys)) / 2, (max(zs) + min(zs)) / 2
        for v in isl:
            v.co.y, v.co.z = y + (v.co.y - y) * 0.94, z + (v.co.z - z) * 0.94
    elif min(xs) > mm(11):
        for v in isl:
            if abs(v.co.x - mm(13.0)) < mm(0.1):
                v.co.x = mm(13.25)


def _sight_parts(bm):
    """The detachable handle's sight, less its clamp and its wheel, on this handle's seat."""
    for index, name in enumerate(("M4_CarryHandle", "M4_CarryHandleKnobs")):
        ob = bpy.data.objects[name]
        one = bmesh.new()
        one.from_mesh(ob.data)
        bmesh.ops.remove_doubles(one, verts=one.verts, dist=1e-6)
        bmesh.ops.translate(one, verts=one.verts, vec=world(ob))
        for isl in list(reuse.islands(one)):
            ys, zs = [v.co.y for v in isl], [v.co.z for v in isl]
            if min(zs) < mm(110) or max(ys) - min(ys) > mm(60):
                bmesh.ops.delete(one, geom=isl, context="VERTS")
                continue
            _spread(isl)
            if max(v.co.x for v in isl) < mm(8) and max(zs) > mm(136):
                for v in isl:
                    if v.co.z > LEAF_FROM:
                        v.co.z += LEAF_DROP
                    elif abs(v.co.x) > mm(6.5) and v.co.y > mm(-11):
                        v.co.x *= BLOCK_WIDER
        bmesh.ops.translate(one, verts=one.verts, vec=(0, 0, SIGHT_DROP))
        for f in one.faces:
            f.material_index = index
        me = bpy.data.meshes.new("_sight")
        one.to_mesh(me)
        one.free()
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)


def _wheel(bm):
    z0 = WHEEL_SLOT[0][1] + mm(0.4)
    high = WHEEL_SLOT[1][1] - WHEEL_SLOT[0][1] - mm(0.8)
    r = WHEEL_R
    with mesh.material(1):
        rings = mesh.lathe(bm, [(0, r - mm(1.4)), (mm(0.6), r - mm(0.8)), (mm(1.9), r - mm(0.8)),
                                (mm(2.3), r), (high - mm(0.6), r), (high, r - WHEEL_CUT)],
                           (0, WHEEL_Y, z0), (0, 0, 1), WHEEL_TEETH * 2)
    for ring in rings[3:5]:
        for v in ring[::2]:
            v.co.x *= 1 - WHEEL_CUT / r
            v.co.y = WHEEL_Y + (v.co.y - WHEEL_Y) * (1 - WHEEL_CUT / r)


def _aperture(bm):
    """The cupped eyepiece with its pinhole, filling the leaf's ring."""
    y, z = APERTURE
    with mesh.material(1):
        mesh.lathe(bm, [(mm(0.8), mm(3.5)), (mm(-0.2), mm(0.9)), (mm(-0.7), mm(0.9)),
                        (mm(-0.7), mm(3.5))], (0, y, z), (0, 1, 0), 20, closed=True)


def _sight(bm):
    _sight_parts(bm)
    _aperture(bm)
    _wheel(bm)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def _trigger(bm):
    """The shared trigger's mesh also holds three teeth of the flat-top rail."""
    for isl in list(reuse.islands(bm)):
        if min(v.co.z for v in isl) > mm(60):
            bmesh.ops.delete(bm, geom=isl, context="VERTS")


def build():
    lower = reuse.smooth(reuse.copy("M16_Lower", "M16A2_Lower", COLLECTION))
    reuse.smooth(reuse.copy("M4_Trigger", "M16A2_Trigger", COLLECTION, parent=lower,
                            edit=_trigger))
    up = reuse.smooth(reuse.copy("M4_Upper", "M16A2_Upper", COLLECTION, edit=_forging))
    s = bpy.data.objects.new("M16A2_RearSight", bpy.data.meshes.new("M16A2_RearSight"))
    bm = bmesh.new()
    _sight(bm)
    origin = (0.0, WHEEL_Y, SEAT_Z)
    bmesh.ops.translate(bm, verts=bm.verts, vec=tuple(-c for c in origin))
    bm.to_mesh(s.data)
    bm.free()
    for m in ("M4_Anodised", "M4_Steel"):
        s.data.materials.append(bpy.data.materials[m])
    bpy.data.collections[COLLECTION].objects.link(s)
    _parent(s, up, origin)
    reuse.smooth(s)
    return up
