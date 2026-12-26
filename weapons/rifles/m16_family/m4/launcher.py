"""The M203 under the barrel, and what each rifle wears with it.

The launcher takes the lower handguard's place. The carbine keeps its top handguard, closed from below
by a heat shield; the rifles take a tall cover with two rows of holes in place of both halves. The
launcher clamps to the groove ahead of the carbine's front sight, and to the rifles' barrel behind it.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from attachments import m203, round40x46
from weapon_kit import mesh
from weapon_kit.scene import CUT_PREFIX, _mesh, part

from . import frame, m16a2_copies, reuse
from .frame import mm

COLLECTION, ON_M4, ON_M16 = frame.LAUNCHER
AT = (0.0, mm(-222.8), frame.BORE_Z - mm(m203.BORE_UP))
SADDLE_TOP = mm(96.9)
COVER_TOP = mm(89.5)
# where the leaf sight's hinge stands on each rifle
SIGHTS = {"M4A1": (0.0, mm(-239.0), SADDLE_TOP), "M16A4": (0.0, mm(-380.0), COVER_TOP), "M16A2": (0.0, mm(-380.0), COVER_TOP)}
SIGHT_ROOT = "M4_M203Sight"

COVER = (mm(-464.6), mm(-175.8))
COVER_HALF, COVER_WALL, COVER_FOOT, SHOULDER = 27.2, 2.4, 33.6, 64.0
PAD = 11.0
SHIELD_R, SHELF = 18.3, (58.9, 60.0)
HOLE_R, HOLE_PITCH, HOLES = 6.6, 42.4, 6
UPPER_ROW, LOWER_ROW = (-238.8, 76.0), (-218.0, 60.7)   # the rearmost hole of each: y, z
STEP = (-454.0, 50.0)                                   # the front end is cut back below here
NOTCH = (-355.0, -320.0, 46.0)                          # room for a thumb on the barrel catch


def _trough(bm, front):
    """A half round heat shield under the barrel."""
    r, t = SHIELD_R, 1.2
    y0, y1 = mm(front), mm(-201.0)
    low, high = SHELF[0] - 0.1 - frame.BORE_Z * 1000, SHELF[1] - frame.BORE_Z * 1000
    a = math.asin(low / r)
    arc = [(-math.pi - a) + (math.pi + 2 * a) * k / 14 for k in range(15)]
    outer = [(r * math.cos(k), r * math.sin(k)) for k in arc]
    inner = [((r - t) * math.cos(k), (r - t) * math.sin(k)) for k in arc]
    inner[0], inner[-1] = (-(r - t), high), (r - t, high)
    n = len(outer)
    rows = [[bm.verts.new((mm(x), y, frame.BORE_Z + mm(z))) for x, z in outer + inner[::-1]] for y in (y0, y1)]
    m = 2 * n
    for i in range(m):
        j = (i + 1) % m
        mesh._face(bm, (rows[0][i], rows[0][j], rows[1][j], rows[1][i]))
    for row, flip in ((rows[0], True), (rows[1], False)):
        for i in range(n - 1):
            q = (row[i], row[i + 1], row[m - 2 - i], row[m - 1 - i])
            mesh._face(bm, q[::-1] if flip else q)


def _shield(bm):
    """The carbine's, with a shelf along each side that closes its top handguard from below."""
    _trough(bm, -324.6)
    for side in (1, -1):
        for x0, x1, a0, a1 in ((SHIELD_R - 0.9, 30.4, -324.6, -240.0), (22.7, 30.2, -240.1, -190.0)):
            lo, hi = sorted((side * mm(x0), side * mm(x1)))
            mesh.box(bm, (lo, mm(a0), mm(SHELF[0])), (hi, mm(a1), mm(SHELF[1])))


def _saddle(bm):
    """The plate the sight is bolted to, let into the top handguard."""
    mesh.box(bm, (mm(-9.6), mm(-322.0), mm(92.4)), (mm(9.6), mm(-233.0), SADDLE_TOP))


def _swivel_aside(bm):
    """Moves the sling swivel from under the front sight, where the launcher goes, to its left side."""
    loose = [isl for isl in reuse.islands(bm) if max(abs(v.co.x) for v in isl) < mm(21.0)]
    assert len(loose) == 2, "the sling swivel's loop and pin were not found"
    verts = [v for isl in loose for v in isl]
    pin = min(loose, key=len)
    y0 = sum(v.co.y for v in pin) / len(pin)
    z0 = sum(v.co.z for v in pin) / len(pin)
    y1, z1 = y0 - mm(35.4), frame.BORE_Z - mm(0.4)
    move = Matrix.Translation((mm(28.0), y1, z1)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((0.0, -y0, -z0))
    for v in verts:
        v.co = move @ v.co
    mesh.cylinder(bm, (mm(9.4), y1, z1), (mm(28.0), y1, z1), mm(1.9), 12)


def _cover_line(inset):
    """Half the cover's section, from its foot up to the middle of the top."""
    w, up = COVER_HALF - inset, 26.4 - inset
    line = [(w, COVER_FOOT), (w, SHOULDER)]
    for k in range(1, 9):
        a = math.radians(66.0) * k / 8
        line.append((w * math.cos(a), SHOULDER + up * math.sin(a)))
    top = COVER_TOP * 1000 - inset
    return line[:-1] + [(PAD - inset * 0.3, top), (0.0, top)]


def _cover(bm):
    def full(inset):
        half = _cover_line(inset)
        return half + [(-x, z) for x, z in reversed(half[:-1])]
    outer, inner = full(0.0), full(COVER_WALL)
    n = len(outer)
    ends = [[[bm.verts.new((mm(x), y, mm(z))) for x, z in line] for line in (outer, inner)] for y in COVER]
    (fo, fi), (ro, ri) = ends
    for i in range(n - 1):
        mesh._face(bm, (fo[i], fo[i + 1], ro[i + 1], ro[i]))
        mesh._face(bm, (fi[i + 1], fi[i], ri[i], ri[i + 1]))
        mesh._face(bm, (fo[i + 1], fo[i], fi[i], fi[i + 1]))
        mesh._face(bm, (ro[i], ro[i + 1], ri[i + 1], ri[i]))
    for i in (0, n - 1):
        mesh._face(bm, (fo[i], ro[i], ri[i], fi[i]))


def _cover_cut(bm):
    for y0, z in (UPPER_ROW, LOWER_ROW):
        for k in range(HOLES):
            y = mm(y0 - k * HOLE_PITCH)
            mesh.cylinder(bm, (mm(-40), y, mm(z)), (mm(40), y, mm(z)), mm(HOLE_R), 16)
    mesh.box(bm, (mm(-40), mm(-480), mm(20)), (mm(40), mm(STEP[0]), mm(STEP[1])))
    a, b, top = NOTCH
    mesh.slab(bm, [(mm(a), mm(20.0), 0.0), (mm(b), mm(20.0), 0.0), (mm(b), mm(top), mm(4.0)), (mm(a), mm(top), mm(4.0))], mm(15), mm(40), 0.0, segs=3)


def _cut(ob, cutter):
    """Takes the cutter out of the object now, so that its edges can be creased like any other part's."""
    c = bpy.data.objects.new(CUT_PREFIX + ob.name, _mesh(CUT_PREFIX + ob.name, cutter, (0.0, 0.0, 0.0)))
    bpy.context.scene.collection.objects.link(c)
    b = ob.modifiers.new("Cut", "BOOLEAN")
    b.operation, b.solver, b.object = "DIFFERENCE", "EXACT", c
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    for i in reversed(range(len(me.materials))):
        if me.materials[i] is None:
            me.materials.pop(index=i)
    old, name = ob.data, ob.data.name
    ob.modifiers.clear()
    ob.data = me
    for gone in (old, c.data):
        if gone is c.data:
            bpy.data.objects.remove(c)
        bpy.data.meshes.remove(gone)
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(me)
    bm.free()


def set_rifle(variant):
    """Stands the sight on the rifle's own handguard or cover."""
    if variant in SIGHTS:
        bpy.data.objects[SIGHT_ROOT].location = SIGHTS[variant]


def build():
    receiver = m203.place(COLLECTION, "M4", AT, barrels={"Barrel9": ON_M4, "Barrel12": ON_M16})
    grip = bpy.data.objects["M4_M203Grip"]
    round40x46.place(COLLECTION, "M4", (AT[0], AT[1] - mm(round40x46.SEAT), AT[2]), grip)
    m203.place_sight(COLLECTION, "M4", SIGHTS["M4A1"])
    reuse.smooth(part("M4_M203Shield", ON_M4, _shield, "M4_Anodised"), 30.0)
    reuse.smooth(part("M4_M203Saddle", ON_M4, _saddle, "M4_Anodised"), 30.0)
    # it stops short of the launcher's clamp, which closes on the barrel behind the sight
    reuse.smooth(part("M16_M203Shield", ON_M16, lambda bm: _trough(bm, -416.0), "M4_Anodised"), 30.0)
    cover = part("M16_M203Cover", ON_M16, _cover, "M4_Polymer")
    _cut(cover, _cover_cut)
    reuse.smooth(cover, 30.0)
    def carbine(bm):
        m16a2_copies._cap(bm)
        _swivel_aside(bm)
    for source, name, collection, parent, edit in (("M4_HandguardCap", "M4_M203Cap", ON_M4, "M4_Barrel", carbine),
                                             ("M16A2_HandguardCap", "M16_M203Cap", ON_M16, "M16_Barrel", _swivel_aside)):
        reuse.smooth(reuse.copy(source, name, collection, parent=bpy.data.objects[parent], edit=edit))
    return receiver
