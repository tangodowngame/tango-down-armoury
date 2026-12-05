import json
import math
import os
import struct
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))
import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))

NAME = "frag_warsaw"
LOW_TRIS = (1500, 3000)


R_MAX = 0.029
SEAM_Y = 0.03474
A_LOWER = 0.0385
A_UPPER = 0.0460
NECK_R = 0.0125
NECK_Y = 0.0762

PIN_Y = 0.0950
CAP_Y = 0.1108
LEVER_T = 0.0017
LEVER_W = 0.0170
HEAD_HW = 0.0136
GAP = 0.0014
EAR_X = 0.0116
EAR_T = 0.0016

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
BAKE = "--bake" in ARGS
TAG = ARGS[ARGS.index("--tag") + 1] if "--tag" in ARGS else "v1"
TURN = float(ARGS[ARGS.index("--turn") + 1]) if "--turn" in ARGS else 0.0


def egg(y):
    u = (y - SEAM_Y) / (A_LOWER if y < SEAM_Y else A_UPPER)
    return R_MAX * math.sqrt(max(0.0, 1.0 - u * u))


def hull(y):
    bead = 0.0013 * math.exp(-((y - SEAM_Y) / 0.0016) ** 2)
    groove = 0.00025 * (math.exp(-((y - SEAM_Y - 0.0031) / 0.0004) ** 2)
                        + math.exp(-((y - SEAM_Y + 0.0031) / 0.0004) ** 2))
    roll = 1.0 - 0.28 * (1.0 - y / 0.003) ** 2 if y < 0.003 else 1.0
    return egg(y) * roll + bead - groove


FUZE = [(0.0128, 0.0775), (0.0132, 0.0838), (0.0100, 0.0842),
        (0.0100, 0.1022), (0.0104, 0.1026), (0.0104, 0.1080), (0.0070, CAP_Y), (0.0, CAP_Y)]


def shell_profile(low):
    if low:
        ys = [0.0, 0.0010, 0.0028, 0.0090, 0.0150, 0.0215, 0.0275,
              SEAM_Y - 0.0034, SEAM_Y - 0.0016, SEAM_Y, SEAM_Y + 0.0016, SEAM_Y + 0.0034,
              0.0425, 0.0485, 0.0545, 0.0605, 0.0660, 0.0705, 0.0740, NECK_Y]
    else:
        ys = [NECK_Y * i / 90 for i in range(91)]
        ys += [0.0002 * k for k in range(0, 16)]
        ys += [SEAM_Y + 0.0001 * k for k in range(-45, 46) if abs(k) > 0]
        ys = sorted(set(round(y, 6) for y in ys if 0.0 <= y <= NECK_Y))
    return [(0.0, 0.0)] + [(hull(y), y) for y in ys]


def body_profile_high():
    return shell_profile(False) + [(0.0, NECK_Y)]


def wire(name, points, radius, segments, mat=None):
    pts = [Vector(kc.game(*p)) for p in points]
    bm = bmesh.new()
    rings = []
    for i, c in enumerate(pts):
        before, after = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        if 0 < i < len(pts) - 1:
            tangent = (c - before).normalized() + (after - c).normalized()
        else:
            tangent = after - before
        tangent.normalize()
        helper = Vector((0, 0, 1)) if abs(tangent.z) < 0.9 else Vector((1, 0, 0))
        u = tangent.cross(helper).normalized()
        v = tangent.cross(u).normalized()
        rings.append([bm.verts.new(c + radius * (math.cos(2 * math.pi * k / segments) * u +
                                                 math.sin(2 * math.pi * k / segments) * v))
                      for k in range(segments)])
    for a, b in zip(rings, rings[1:]):
        for k in range(segments):
            j = (k + 1) % segments
            bm.faces.new((a[k], a[j], b[j], b[k]))
    for ring, centre, flip in ((rings[0], pts[0], True), (rings[-1], pts[-1], False)):
        hub = bm.verts.new(centre)
        for k in range(segments):
            j = (k + 1) % segments
            bm.faces.new((hub, ring[j], ring[k]) if flip else (hub, ring[k], ring[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


SHANK = [(0.0142, PIN_Y, 0), (-0.0132, PIN_Y, 0)]
SHANK_R = 0.0009
LEG_R = 0.0009


def pin_halves():
    out = []
    for n, s in enumerate((1, -1)):
        y = PIN_Y + s * 0.0006
        out.append(("pin_leg_%d" % n, [(-0.0128, y, 0), (-0.0152, y, s * 0.0022),
                                       (-0.0180, y, s * 0.0058), (-0.0160, y, s * 0.0092),
                                       (-0.0136, y, s * 0.0100)]))
    return out


def smoothstep_max(a, b, softness=0.0008):
    return (a + b + math.sqrt((a - b) ** 2 + softness ** 2)) / 2


BOW = [(0.1075, 0.01200), (0.1020, 0.01205), (0.0990, 0.01215), (0.0920, 0.01335),
       (0.0850, 0.01455), (0.0780, 0.01550)]


def bow(y):
    pts = BOW
    n = len(pts)
    slope = []
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        slope.append((b[1] - a[1]) / (b[0] - a[0]))
    if y <= pts[-1][0]:
        return pts[-1][1] + slope[-1] * (y - pts[-1][0])
    for i in range(n - 1):
        (y0, z0), (y1, z1) = pts[i], pts[i + 1]
        if y1 <= y <= y0:
            h = y0 - y1
            t = (y0 - y) / h
            h00, h10, h01, h11 = 2*t**3 - 3*t**2 + 1, t**3 - 2*t**2 + t, -2*t**3 + 3*t**2, t**3 - t**2
            return h00 * z0 + h10 * (-slope[i] * h) + h01 * z1 + h11 * (-slope[i + 1] * h)
    return pts[0][1]


def support(y):
    if y >= NECK_Y:
        r = 0.0
        for k in range(-5, 6):
            yy = y + k * 0.0001
            for (r0, y0), (r1, y1) in zip([(0.0125, NECK_Y)] + FUZE, FUZE):
                if y0 <= yy <= y1 and y1 > y0:
                    r = max(r, r0 + (r1 - r0) * (yy - y0) / (y1 - y0))
        return r
    return hull(y)


def stand_off(y):
    slope = (hull(y + 0.0005) - hull(y - 0.0005)) / 0.001
    return (GAP + LEVER_T / 2) * math.hypot(1.0, slope)


def lever_path():
    top = CAP_Y + GAP + LEVER_T / 2
    h = LEVER_T / 2
    path = [(-0.0112, CAP_Y - 0.0017, HEAD_HW, 0.0), (-0.0100, CAP_Y + 0.0004, HEAD_HW, 0.0),
            (-0.0068, top, HEAD_HW, 0.0), (0.0068, top, HEAD_HW, 0.0),
            (0.0092, top - 0.0007, 0.0128, 0.2), (0.0106, top - 0.0020, 0.0110, 0.5),
            (0.0116, CAP_Y - 0.0030, 0.0093, 0.8), (0.0120, CAP_Y - 0.0050, LEVER_W / 2, 1.0)]
    for y in (0.0990, 0.0920, 0.0850, 0.0780):
        path.append((bow(y), y, LEVER_W / 2, 1.0))
    for y in (0.0740, 0.0722, 0.0705, 0.0660, 0.0605, 0.0545, 0.0485, 0.0425, SEAM_Y + 0.0034,
              SEAM_Y + 0.0016, SEAM_Y, SEAM_Y - 0.0016):
        path.append((smoothstep_max(bow(y), hull(y) + stand_off(y)), y, LEVER_W / 2, 1.0))
    path.append((hull(0.0300) + stand_off(0.0300) + 0.0018, 0.0296, LEVER_W / 2 * 0.85, 1.0))
    return path


SECTION = (-1.0, -1.0 / 3, 1.0 / 3, 1.0)


def strip(name, path, thickness, mat=None):
    bm = bmesh.new()
    rings = []
    h = thickness / 2
    for i, (z, y, hw, wrap) in enumerate(path):
        before = path[max(i - 1, 0)]
        after = path[min(i + 1, len(path) - 1)]
        tz, ty = after[0] - before[0], after[1] - before[1]
        length = math.hypot(tz, ty)
        tz, ty = tz / length, ty / length
        nz, ny = -ty, tz
        r_in = max(z - h, 1.25 * hw)
        ring = []
        for sx, side in [(c, 1) for c in SECTION] + [(c, -1) for c in reversed(SECTION)]:
            x = sx * hw
            sag = wrap * (r_in - math.sqrt(r_in * r_in - x * x))
            d = h * side - sag
            ring.append(bm.verts.new(kc.game(x, y + ny * d, z + nz * d)))
        rings.append(ring)
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for k in range(n):
            bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def chaikin(points):
    out = []
    for i, p in enumerate(points):
        q = points[(i + 1) % len(points)]
        out += [(0.75 * p[0] + 0.25 * q[0], 0.75 * p[1] + 0.25 * q[1]),
                (0.25 * p[0] + 0.75 * q[0], 0.25 * p[1] + 0.75 * q[1])]
    return out


def ear(name, side, rounded, mat=None):
    hole_r = 0.0012
    angles = [30, 80, 120, 170, 210, 260, 300, 350]
    hole = [(hole_r * math.cos(math.radians(a)), PIN_Y + hole_r * math.sin(math.radians(a)))
            for a in angles]
    outer = [(0.0050, 0.0985), (0.0063, 0.1124), (-0.0063, 0.1135), (-0.0050, 0.0985),
             (-0.0040, 0.0930), (-0.0018, 0.0912), (0.0018, 0.0912), (0.0040, 0.0930)]
    if rounded:
        outer, hole = chaikin(outer), chaikin(hole)
    bm = bmesh.new()
    x0, x1 = side * (EAR_X - EAR_T / 2), side * (EAR_X + EAR_T / 2)
    loops = {}
    for label, pts in (("outer", outer), ("hole", hole)):
        for x in (x0, x1):
            loops[(label, x)] = [bm.verts.new(kc.game(x, y, z)) for z, y in pts]
    n = len(outer)
    for x in (x0, x1):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((loops[("outer", x)][k], loops[("outer", x)][j],
                          loops[("hole", x)][j], loops[("hole", x)][k]))
    for label in ("outer", "hole"):
        for k in range(n):
            j = (k + 1) % n
            bm.faces.new((loops[(label, x0)][k], loops[(label, x0)][j],
                          loops[(label, x1)][j], loops[(label, x1)][k]))
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def check_clearance():
    worst = None
    for z, y, hw, wrap in lever_path():
        if y < CAP_Y - 0.0030:
            gap = z - LEVER_T / 2 - support(y)
            worst = gap if worst is None else min(worst, gap)
    print("kit: lever inner face clear of the surface by at least %.2f mm" % (worst * 1000))
    return worst


def stencil_patch(name, y0, y1, a0, a1, mat, columns=3, rows=2, lift=0.00025):
    bm = bmesh.new()
    grid = []
    for j in range(rows + 1):
        y = y0 + (y1 - y0) * j / rows
        line = []
        for i in range(columns + 1):
            a = math.radians(a0 + (a1 - a0) * i / columns)
            r = hull(y) + lift
            line.append(bm.verts.new(kc.game(r * math.sin(a), y, -r * math.cos(a))))
        grid.append(line)
    for j in range(rows):
        for i in range(columns):
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


GLYPHS = [
    [(0, .26, 0, 1), (0, 1, .76, 1)],
    [(0, .26, 0, 1), (.74, 1, 0, 1), (0, 1, .76, 1)],
    [(0, .26, 0, 1), (0, 1, .76, 1), (0, 1, .42, .62), (.74, 1, .42, 1)],
    [(0, .26, 0, 1), (.74, 1, 0, 1), (.37, .63, .3, .7)],
    [(.37, .63, 0, 1), (0, .24, .4, .6), (.76, 1, .4, .6), (0, 1, 0, .2)],
    [(0, 1, 0, .22), (.12, .34, .22, .8), (.66, .88, .22, .8), (0, 1, .78, 1)],
    [(0, .26, 0, 1), (.74, 1, 0, 1), (0, 1, .4, .62)],
]


def stencil_row(prefix, y0, y1, first_deg, glyph_deg, gap_deg, ids, mat):
    parts = []
    s = first_deg
    for n, g in enumerate(ids):
        for k, (u0, u1, v0, v1) in enumerate(GLYPHS[g]):
            parts.append(stencil_patch("%s_%d_%d" % (prefix, n, k), y0 + (y1 - y0) * v0,
                                       y0 + (y1 - y0) * v1, -(s + glyph_deg * u0),
                                       -(s + glyph_deg * u1), mat, columns=4, rows=2))
        s += glyph_deg + gap_deg
    return parts


def materials():
    paint = kc.pbr("frag_paint", kc.hex_colour("#566038"), 0.0, 0.58)
    kc.variation(paint, scale=0.03, colour=0.20, roughness=0.15, seed=1.0)
    kc.bump(paint, "noise", pitch=0.0007, depth=0.00007)
    kc.edge_wear(paint, colour=(0.38, 0.36, 0.32), width=0.0007, metallic=0.9, roughness=0.5)
    stencil = kc.pbr("frag_stencil", kc.hex_colour("#8c917a"), 0.0, 0.8)
    kc.variation(stencil, scale=0.008, colour=0.35, roughness=0.1, seed=3.0)
    fuze = kc.pbr("frag_fuze", kc.hex_colour("#4b4e46"), 0.75, 0.5)
    kc.variation(fuze, scale=0.006, colour=0.25, roughness=0.15, seed=5.0)
    kc.bump(fuze, "noise", pitch=0.0005, depth=0.00004)
    kc.edge_wear(fuze, colour=(0.62, 0.62, 0.60), width=0.0004, metallic=1.0, roughness=0.3)
    lever = kc.pbr("frag_lever", kc.hex_colour("#8d9088"), 0.85, 0.4)
    kc.variation(lever, scale=0.01, colour=0.25, roughness=0.15, seed=7.0)
    kc.bump(lever, "noise", pitch=0.0006, depth=0.00005)
    kc.edge_wear(lever, colour=(0.74, 0.74, 0.72), width=0.0005, metallic=1.0, roughness=0.28)
    wire = kc.pbr("frag_wire", kc.hex_colour("#a9abab"), 1.0, 0.3)
    kc.variation(wire, scale=0.004, colour=0.2, roughness=0.12, seed=9.0)
    return paint, stencil, fuze, lever, wire


def finish_high(obj, angle=40.0, bevel=None):
    if bevel:
        kc.bevel(obj, bevel, segments=2, angle=30.0)
    bpy.context.view_layer.objects.active = obj
    kc.smooth_by_angle(obj, angle)
    return obj


def build_high():
    paint, stencil, fuze_mat, lever_mat, wire_mat = materials()
    high = []

    high.append(kc.lathe("high_body", body_profile_high(), segments=96, mat=paint))
    fuze_profile = [(0.0, 0.0735), (0.0128, 0.0735)] + FUZE
    high.append(kc.lathe("high_fuze", fuze_profile, segments=64, mat=fuze_mat))
    for n, y in enumerate((0.0815, 0.0825)):
        high.append(kc.torus("high_collar_ring_%d" % n, 0.0132, 0.0007, centre=(0, y, 0), axis="Y",
                             major_segments=64, minor_segments=6, mat=fuze_mat))

    high.append(strip("high_lever", lever_path(), LEVER_T, lever_mat))
    for side, label in ((1, "right"), (-1, "left")):
        high.append(ear("high_ear_" + label, side, True, lever_mat))
    high.append(wire("high_pin_shank", SHANK, SHANK_R, 10, wire_mat))
    high.append(kc.torus("high_pin_eye", 0.0030, 0.0010, centre=(0.0170, PIN_Y, 0), axis="Y",
                         major_segments=24, minor_segments=8, mat=wire_mat))
    for label, points in pin_halves():
        high.append(wire("high_" + label, points, LEG_R, 8, wire_mat))
    high.append(kc.torus("high_ring", 0.0115, 0.0015, centre=(0.0170 + 0.0115, PIN_Y, 0), axis="Z",
                         major_segments=64, minor_segments=10, mat=wire_mat))

    high += stencil_row("high_mark", 0.0435, 0.0490, -26.0, 10.0, 3.5, [3, 0, 2, 1], stencil)

    for obj in high:
        if obj.name.startswith("high_mark"):
            continue
        finish_high(obj, bevel=0.0003 if obj.name in ("high_lever", "high_ear_right", "high_ear_left") else None)
    for obj in high:
        if obj.name.startswith("high_mark"):
            kc.smooth_by_angle(obj, 80.0)
    return high


def set_attr(obj, name, value):
    attr = obj.data.attributes.new(name=name, type="INT", domain="FACE")
    attr.data.foreach_set("value", [value] * len(obj.data.polygons))


BODY, SPOON, PIN = 0, 1, 2


def build_low():
    segments = 36
    shell = kc.lathe("low_shell", shell_profile(True) + list(FUZE), segments=segments)
    parts = [(shell, BODY)]
    parts.append((strip("low_lever", lever_path(), LEVER_T), SPOON))
    for side, label in ((1, "right"), (-1, "left")):
        parts.append((ear("low_ear_" + label, side, False), SPOON))
    parts.append((wire("low_pin_shank", SHANK, SHANK_R, 6), PIN))
    parts.append((kc.torus("low_pin_eye", 0.0030, 0.0010, centre=(0.0170, PIN_Y, 0), axis="Y",
                           major_segments=12, minor_segments=4), PIN))
    for label, points in pin_halves():
        parts.append((wire("low_" + label, points[:1] + points[2:], LEG_R, 6), PIN))
    parts.append((kc.torus("low_ring", 0.0115, 0.0015, centre=(0.0170 + 0.0115, PIN_Y, 0), axis="Z",
                           major_segments=26, minor_segments=5), PIN))
    for obj, piece in parts:
        set_attr(obj, "piece", piece)
    return kc.join([obj for obj, _ in parts], NAME + "_bake")


SPOON_PIVOT = (0.0, CAP_Y + 0.0004, -0.0100)
PIN_PIVOT = (0.0, PIN_Y, 0.0)
RING_CENTRE = (0.0170 + 0.0115, PIN_Y, 0.0)


BAKE_APART = {SPOON: Vector((0.3, 0.0, 0.0)), PIN: Vector((-0.3, 0.0, 0.0))}


def high_piece(obj):
    if obj.name in ("high_lever", "high_ear_right", "high_ear_left"):
        return SPOON
    if obj.name.startswith("high_pin") or obj.name == "high_ring":
        return PIN
    return BODY


def carry(low, high, sign):
    pieces = [d.value for d in low.data.attributes["piece"].data]
    moved = {}
    for poly in low.data.polygons:
        for v in poly.vertices:
            moved[v] = pieces[poly.index]
    for v, piece in moved.items():
        if piece in BAKE_APART:
            low.data.vertices[v].co += BAKE_APART[piece] * sign
    low.data.update()
    for obj in high:
        piece = high_piece(obj)
        if piece in BAKE_APART:
            obj.location = obj.location + BAKE_APART[piece] * sign


def split_low(low):
    made = {}
    for piece, name in ((SPOON, NAME + ".spoon"), (PIN, NAME + ".pin")):
        bpy.ops.object.select_all(action="DESELECT")
        low.select_set(True)
        bpy.context.view_layer.objects.active = low
        before = set(bpy.data.objects.keys())
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type="FACE")
        bpy.ops.mesh.select_all(action="DESELECT")
        bm = bmesh.from_edit_mesh(low.data)
        layer = bm.faces.layers.int["piece"]
        for face in bm.faces:
            if face[layer] == piece:
                face.select_set(True)
        bmesh.update_edit_mesh(low.data)
        bpy.ops.mesh.separate(type="SELECTED")
        bpy.ops.object.mode_set(mode="OBJECT")
        new = bpy.data.objects[next(iter(set(bpy.data.objects.keys()) - before))]
        new.name = new.data.name = name
        made[piece] = new
    low.name = low.data.name = NAME
    return low, made[SPOON], made[PIN]


def set_pivot(obj, pivot):
    p = Vector(kc.game(*pivot))
    obj.data.transform(Matrix.Translation(-p))
    obj.location = p


def adopt(child, parent):
    bpy.context.view_layer.update()
    world = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_world = world


def orientation(name, location, y_axis, z_axis):
    y = Vector(y_axis).normalized()
    z = Vector(z_axis).normalized()
    x = y.cross(z)
    basis = Matrix((kc.game(*x).normalized(), kc.game(*(-z)).normalized(), kc.game(*y).normalized())).transposed()
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(empty)
    empty.matrix_world = Matrix.Translation(kc.game(*location)) @ basis.to_4x4()
    return empty, (x, y, z)


def spoon_tip():
    (z0, y0, _, _), (z1, y1, _, _) = lever_path()[-2:]
    length = math.hypot(z1 - z0, y1 - y0)
    tz, ty = (z1 - z0) / length, (y1 - y0) / length
    return (0.0, y1, z1), (0.0, ty, tz), (0.0, tz, -ty)


def make_sockets():
    expected = {}
    hand, axes = orientation("socket.hand", (0.0, SEAM_Y, 0.0), (0, 1, 0), (0, 0, 1))
    expected["socket.hand"] = ((0.0, SEAM_Y, 0.0), axes)
    pin, axes = orientation("socket.pin", RING_CENTRE, (1, 0, 0), (0, 0, 1))
    expected["socket.pin"] = (RING_CENTRE, axes)
    location, tangent, normal = spoon_tip()
    spoon, axes = orientation("socket.spoon", location, tangent, normal)
    expected["socket.spoon"] = (location, axes)
    return {"hand": hand, "pin": pin, "spoon": spoon}, expected


def move_all(body, spoon, pin, sockets, delta):
    body.data.transform(Matrix.Translation(delta))
    for child in (spoon, pin, sockets["hand"]):
        child.location = child.location + delta
    bpy.context.view_layer.update()


def export_glb(objects):
    sockets = kc._sockets()
    path = os.path.join(kc.KIT_DIR, NAME + ".glb")
    os.makedirs(kc.KIT_DIR, exist_ok=True)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in list(objects) + sockets:
        o.select_set(True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True,
        export_yup=True, export_image_format="AUTO", export_materials="EXPORT",
        export_extras=True, export_cameras=False, export_lights=False, export_animations=False)
    print("kit: wrote %s (%d bytes)" % (path, os.path.getsize(path)))
    return path


def verify_glb(path, expected, origin):
    with open(path, "rb") as handle:
        data = handle.read()
    length, kind = struct.unpack("<II", data[12:20])
    doc = json.loads(data[20:20 + length])
    nodes = doc["nodes"]
    parent = {c: i for i, n in enumerate(nodes) for c in n.get("children", [])}

    def local(node):
        if "matrix" in node:
            m = node["matrix"]
            return Matrix([[m[c * 4 + r] for c in range(4)] for r in range(4)])
        t = node.get("translation", [0, 0, 0])
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        s = node.get("scale", [1, 1, 1])
        return (Matrix.Translation(t) @ Quaternion((w, x, y, z)).to_matrix().to_4x4()
                @ Matrix.Diagonal((s[0], s[1], s[2], 1.0)))

    def world(i):
        m = local(nodes[i])
        while i in parent:
            i = parent[i]
            m = local(nodes[i]) @ m
        return m

    by_name = {n.get("name"): i for i, n in enumerate(nodes)}
    meshes = (NAME, NAME + ".spoon", NAME + ".pin")
    problems = []
    for name in meshes + ("socket.hand", "socket.pin", "socket.spoon"):
        if name not in by_name:
            problems.append("node %s is missing" % name)
    if problems:
        raise SystemExit("kit: GLB check failed: " + "; ".join(problems))
    for name in meshes[1:]:
        if parent.get(by_name[name]) != by_name[NAME]:
            problems.append("%s is not a child of %s" % (name, NAME))
    for socket_name, owner in (("socket.hand", NAME), ("socket.pin", NAME + ".pin"),
                               ("socket.spoon", NAME + ".spoon")):
        if parent.get(by_name[socket_name]) != by_name[owner]:
            problems.append("%s is not a child of %s" % (socket_name, owner))
    for name in meshes:
        if "mesh" not in nodes[by_name[name]]:
            problems.append("%s has no mesh" % name)
    tri_counts = {}
    for name in meshes:
        mesh = doc["meshes"][nodes[by_name[name]]["mesh"]]
        tri_counts[name] = sum(doc["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
        if tri_counts[name] == 0:
            problems.append("%s has no triangles" % name)
    total = sum(tri_counts.values())
    if not LOW_TRIS[0] <= total <= LOW_TRIS[1]:
        problems.append("%d triangles outside %s" % (total, LOW_TRIS))
    materials = {p.get("material") for name in meshes
                 for p in doc["meshes"][nodes[by_name[name]]["mesh"]]["primitives"]}
    if len(materials) != 1 or None in materials:
        problems.append("the three meshes do not share one material: %s" % materials)
    for name, (position, axes) in expected.items():
        m = world(by_name[name])
        want = Vector(position) - Vector(origin)
        if (m.translation - want).length > 2e-5:
            problems.append("%s at %s, expected %s" % (name, tuple(round(c, 5) for c in m.translation), tuple(want)))
        rot = m.to_3x3()
        for label, column, axis in zip("XYZ", range(3), axes):
            got = rot.col[column].normalized()
            if (got - Vector(axis).normalized()).length > 1e-3:
                problems.append("%s %s axis is %s, expected %s" % (
                    name, label, tuple(round(c, 3) for c in got), tuple(round(c, 3) for c in axis)))
    if problems:
        raise SystemExit("kit: GLB check failed: " + "; ".join(problems))
    print("kit: GLB check passed: %s tris, sockets at %s" % (
        tri_counts, {n: tuple(round(c * 1000, 2) for c in world(by_name[n]).translation) for n in expected}))


def report(result):
    print("kit: QA pass=%s" % result["pass"])
    for e in result["errors"]:
        print("kit: QA error:", e)
    for w in result["warnings"]:
        print("kit: QA warning:", w)


def main():
    kc.reset_scene()
    high = build_high()
    low = build_low()

    check_clearance()
    sockets, expected = make_sockets()

    low.hide_render = True
    low.hide_set(True)
    print("kit: high tris %d, low tris %d, low %s mm" % (kc.tris(high), kc.tris([low]), kc.dimensions_mm([low])))
    if not LOW_TRIS[0] <= kc.tris([low]) <= LOW_TRIS[1]:
        raise SystemExit("kit: %d tris outside %s" % (kc.tris([low]), LOW_TRIS))
    if TURN:
        for o in high:
            o.rotation_euler.z = math.radians(TURN)
    kc.render_iteration(NAME, TAG, high)
    for o in high:
        o.rotation_euler.z = 0.0
    if not BAKE:
        return
    low.hide_set(False)
    low.hide_render = False
    carry(low, high, 1)
    try:
        kc.bake_high_to_low(low, high, NAME, extrusion=0.0025)
    finally:
        carry(low, high, -1)
    body, spoon, pin = split_low(low)
    set_pivot(spoon, SPOON_PIVOT)
    set_pivot(pin, PIN_PIVOT)
    adopt(spoon, body)
    adopt(pin, body)
    adopt(sockets["hand"], body)
    adopt(sockets["pin"], pin)
    adopt(sockets["spoon"], spoon)
    kc.carry_socket(body, spoon, [body, spoon, pin])
    bpy.context.view_layer.update()
    for obj in (body, spoon, pin):
        print("kit: %s %d tris" % (obj.name, kc.tris([obj])))

    result = kc.qa([body, spoon, pin])
    report(result)
    for o in high:
        o.hide_set(True)
        o.hide_render = True
    hand = Vector(kc.game(0.0, SEAM_Y, 0.0))
    move_all(body, spoon, pin, sockets, -hand)
    try:
        path = export_glb([body, spoon, pin])
        verify_glb(path, expected, (0.0, SEAM_Y, 0.0))
    finally:
        move_all(body, spoon, pin, sockets, hand)
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [body, spoon, pin], sockets=True)
    if not result["pass"]:
        raise SystemExit("kit: QA failed")


main()
