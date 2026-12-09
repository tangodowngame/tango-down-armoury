import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))
import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))

NAME = "pouch_smoke"
SMOKE = os.path.join(kc.KIT_DIR, "smoke_nato.glb")
MM = 0.001


WALL = 1.8
A, B_BACK, B_FRONT = 35.3, 37.2, 35.3
N_BACK, N_FRONT = 5.0, 2.0
LOOP_T = 2.0
AXIS_Z = LOOP_T + B_BACK
FLOOR = 2.6
SHOWING = 18.0
CAN_TOP = 114.0
MOUTH = FLOOR + CAN_TOP - SHOWING
BIND_H, BIND_OUT = 6.0, 0.8
ROLL = 5.0
STRAP_W, STRAP_T, GAP = 16.0, 1.8, 0.4
STRAP_END = MOUTH - 30.0
PATCH = (-12.0, 12.0, MOUTH - 36.0, MOUTH - 9.0)
TAB = ((-1.0, -3.0), (-3.2, -7.0))
PATCH_T = 1.2
FRONT_CLEAR = 0.7
LOOP_W, LOOP_Y0, FOLD = 40.0, 38.0, 6.0
BELT_ABOVE = 12.0
KIT_ENVELOPE = (0.070, 0.150, 0.072)
SPECULAR = 0.2

RES = {
    "high": dict(ring=96, roll=8, rows=24, strap_step=1.5, strap_sides=1),
    "low": dict(ring=40, roll=3, rows=4, strap_step=0.0, strap_sides=0),
}


def P(x, y, z):
    return kc.game(x * MM, y * MM, z * MM)


def G(v):
    return Vector((v.x / MM, v.z / MM, -v.y / MM))


def ring_point(theta, d, y, wrinkle=0.0):
    c, s = math.cos(theta), math.sin(theta)
    back = s > 0
    n = N_BACK if back else N_FRONT
    a = A + d + wrinkle
    b = (B_BACK if back else B_FRONT) + d + wrinkle
    e = 2.0 / n
    x = a * math.copysign(abs(c) ** e, c)
    z = -AXIS_Z + b * math.copysign(abs(s) ** e, s)
    return Vector((x, y, z))


def profile(res):
    r = RES[res]
    rows = []
    for i in range(r["roll"] + 1):
        phi = math.radians(90.0 * i / r["roll"])
        rows.append((-ROLL * (1 - math.sin(phi)), ROLL * (1 - math.cos(phi)), i > 0))
    wall0, wall1 = ROLL, MOUTH - BIND_H
    for i in range(1, r["rows"]):
        rows.append((0.0, wall0 + (wall1 - wall0) * i / r["rows"], True))
    rows.append((0.0, wall1, False))
    inner = -WALL - BIND_OUT
    rows.append((BIND_OUT, wall1, False))
    mid, rad = (BIND_OUT + inner) / 2, (BIND_OUT - inner) / 2
    steps = 6 if res == "high" else 3
    rows.append((BIND_OUT, MOUTH - rad, False))
    for i in range(1, steps):
        a = math.pi * i / steps
        rows.append((mid + rad * math.cos(a), MOUTH - rad + rad * math.sin(a), False))
    rows.append((inner, MOUTH - rad, False))
    rows.append((inner, wall1, False))
    rows.append((-WALL, wall1, False))
    rows.append((-WALL, FLOOR + 1.0, False))
    rows.append((-WALL - 1.0, FLOOR, False))
    return rows


def wrinkle(theta, y):
    c, s = math.cos(theta), math.sin(theta)
    w = 0.0
    k = max(0.0, 1.0 - y / 22.0)
    w += 0.35 * k * k * math.sin(theta * 14.0 + 0.7) * (0.6 + 0.4 * math.sin(theta * 5.0))
    if s < 0:
        band = max(0.0, 1.0 - abs(y - (MOUTH - 20.0)) / 14.0)
        w += 0.28 * band * math.sin(y * 0.55 + 2.0 * c) * (-s)
    w += 0.25 * (1.0 - abs(c) ** 6) * min(1.0, y / 10.0) * max(0.0, 1.0 - (y - (MOUTH - 10.0)) / 4.0)
    return max(-0.55, min(0.55, w))


def body(res, mat):
    n = RES[res]["ring"]
    rows = profile(res)
    bm = bmesh.new()
    rings = []
    for d, y, outside in rows:
        ring = []
        for i in range(n):
            theta = 2 * math.pi * (i + 0.5) / n
            w = wrinkle(theta, y) if (res == "high" and outside) else 0.0
            ring.append(bm.verts.new(P(*ring_point(theta, d, y, w))))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for ring, y, flip in ((rings[0], 0.0, True), (rings[-1], FLOOR, False)):
        c = bm.verts.new(P(0.0, y, -AXIS_Z))
        for i in range(n):
            j = (i + 1) % n
            face = (ring[j], ring[i], c) if flip else (ring[i], ring[j], c)
            bm.faces.new(face)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(res[:2] + "_body", bm, mat)


def seams(mat):
    bm = bmesh.new()
    for theta in (0.0, math.pi):
        pts = [ring_point(theta, 0.15, y) for y in
               [ROLL * (1 - math.cos(math.radians(a))) for a in range(40, 91, 10)] +
               [ROLL + (MOUTH - BIND_H - ROLL) * k / 30 for k in range(1, 31)]]
        pts = [ring_point(theta, -ROLL * (1 - math.sin(math.acos(1 - p.y / ROLL))) + 0.15, p.y)
               if p.y < ROLL else p for p in pts]
        add_tube(bm, pts, 0.75, 8)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link("hi_seams", bm, mat)


def add_tube(bm, pts, radius, sides):
    pts = [Vector(p) for p in pts]
    ring_prev = None
    ref = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = (ref - t * ref.dot(t)).normalized()
        b = t.cross(a)
        ring = [bm.verts.new(P(*(p + (a * math.cos(2 * math.pi * k / sides)
                                      + b * math.sin(2 * math.pi * k / sides)) * radius)))
                for k in range(sides)]
        if ring_prev:
            for k in range(sides):
                j = (k + 1) % sides
                bm.faces.new((ring_prev[k], ring_prev[j], ring[j], ring[k]))
        ring_prev = ring


def add_box(bm, c, ex, ey, ez, sx, sy, sz):
    vs = [bm.verts.new(P(*(c + ex * (a * sx / 2) + ey * (b * sy / 2) + ez * (d * sz / 2))))
          for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    for quad in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in quad])


def patch(res, mat):
    x0, x1, y0, y1 = PATCH
    nx, ny = (16, 10) if res == "high" else (4, 1)

    def at(x, y, d):
        u = max(-0.999, min(0.999, x / (A + d)))
        c = math.copysign(abs(u) ** (N_FRONT / 2.0), u)
        theta = -math.acos(c)
        return ring_point(theta, d, y)

    bm = bmesh.new()
    top = [[bm.verts.new(P(*at(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, PATCH_T)))
            for i in range(nx + 1)] for j in range(ny + 1)]
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((top[j][i], top[j + 1][i], top[j + 1][i + 1], top[j][i + 1]))
    edge = ([(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] +
            [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)])
    base = []
    for i, j in edge:
        x, y = x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny
        base.append(bm.verts.new(P(*at(x, y, -0.3))))
    for k in range(len(edge)):
        a, b = edge[k], edge[(k + 1) % len(edge)]
        bm.faces.new((top[a[1]][a[0]], top[b[1]][b[0]], base[(k + 1) % len(edge)], base[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(res[:2] + "_patch", bm, mat)


def loop(res, mat):
    top = MOUTH + BELT_ABOVE
    radius = FOLD / 2.0 + LOOP_T / 2.0
    centre = Vector((-LOOP_T / 2.0 + radius, top - radius))
    steps = 8 if res == "high" else 3
    line = [(Vector((-LOOP_T / 2.0, LOOP_Y0)), Vector((-1.0, 0.0)), True),
            (Vector((-LOOP_T / 2.0, MOUTH - 2.0)), Vector((-1.0, 0.0)), True)]
    for i in range(steps + 1):
        a = math.pi * (1.0 - i / steps)
        n = Vector((math.cos(a), math.sin(a)))
        line.append((centre + n * radius, n, False))
    line.append((centre + Vector((radius, -14.0)), Vector((1.0, 0.0)), False))
    half = LOOP_W / 2.0
    bm = bmesh.new()
    rows = []
    for c, n, on_back in line:
        outside = c + n * (LOOP_T / 2.0 + (0.3 if on_back else 0.0))
        inside = c - n * LOOP_T / 2.0
        rows.append(([bm.verts.new(P(sx * half, outside.y, outside.x)) for sx in (-1, 1)],
                     [bm.verts.new(P(sx * half, inside.y, inside.x)) for sx in (-1, 1)],
                     on_back))
    for (o0, i0, b0), (o1, i1, b1) in zip(rows, rows[1:]):
        bm.faces.new((i0[0], i0[1], i1[1], i1[0]))
        bm.faces.new((o0[0], i0[0], i1[0], o1[0]))
        bm.faces.new((i0[1], o0[1], o1[1], i1[1]))
        if not (b0 and b1):
            bm.faces.new((o0[1], o0[0], o1[0], o1[1]))
    for o, i, _ in (rows[0], rows[-1]):
        bm.faces.new((o[0], o[1], i[1], i[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(res[:2] + "_loop", bm, mat)


def import_smoke():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=SMOKE)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    meshes = [o for o in new if o.type == "MESH"]
    can = next(o for o in meshes if o.name == "smoke_nato")
    pts = [G(can.matrix_world @ v.co) for v in can.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    shift = Vector((-(lo.x + hi.x) / 2, FLOOR - lo.y, -AXIS_Z - (lo.z + hi.z) / 2))
    roots = [o for o in new if o.parent is None]
    for o in roots:
        o.matrix_world = Matrix.Translation(P(*shift)) @ o.matrix_world
    bpy.context.view_layer.update()
    attach = next(o for o in new if o.name.startswith("socket.attach"))
    print("pouch: smoke can %.1f mm across, %.1f tall; its socket.attach at %s mm" % (
        hi.x - lo.x, hi.y - lo.y, tuple(round(c, 1) for c in G(attach.matrix_world.translation))))
    return new, meshes, attach


def hull(points):
    pts = sorted(set(points))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def strap_path(smoke_meshes, res):
    half = STRAP_W / 2.0 + 1.0
    pts = []
    for o in smoke_meshes:
        for v in o.data.vertices:
            p = G(o.matrix_world @ v.co)
            if abs(p.x) <= half and p.y > MOUTH - 1.0:
                pts.append((round(p.z, 2), round(p.y, 2)))
    front = -AXIS_Z - B_FRONT
    anchor = (-AXIS_Z + B_BACK - WALL / 2.0 - GAP - STRAP_T / 2.0, MOUTH - 2.5)
    lie = front - max(PATCH_T, BIND_OUT) - FRONT_CLEAR
    end = (lie, STRAP_END)
    outline = pts + [anchor, end, (lie, MOUTH - BIND_H), (lie, MOUTH - 1.5), (lie, PATCH[3])]
    poly = hull(outline)
    ia, ie = poly.index(anchor), poly.index(end)
    chain, k = [], ia
    while True:
        chain.append(Vector(poly[k]))
        if k == ie:
            break
        k = (k + 1) % len(poly)
    off = GAP + STRAP_T / 2.0
    normal = [Vector(((q - p).normalized().y, -(q - p).normalized().x))
              for p, q in zip(chain, chain[1:])]
    out = []
    for i, p in enumerate(chain):
        n0 = normal[i - 1] if i > 0 else normal[0]
        n1 = normal[i] if i < len(normal) else normal[-1]
        a0 = math.atan2(n0.y, n0.x)
        da = (math.atan2(n1.y, n1.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        steps = max(1, int(abs(math.degrees(da)) / (10 if res == "high" else 25)))
        for s in range(steps + 1):
            a = a0 + da * s / steps
            out.append(p + Vector((math.cos(a), math.sin(a))) * off)
    end_at = out[-1]
    out += [end_at + Vector(t) for t in TAB]
    return resample(out, RES[res]["strap_step"])


def resample(pts, step):
    clean = [pts[0]]
    for p in pts[1:]:
        if (p - clean[-1]).length > 0.3:
            clean.append(p)
    if step <= 0:
        return clean
    out = [clean[0]]
    carry = 0.0
    for a, b in zip(clean, clean[1:]):
        seg = (b - a).length
        s = step - carry
        while s < seg:
            out.append(a + (b - a) * (s / seg))
            s += step
        carry = seg - (s - step)
    out.append(clean[-1])
    return out


def strap(path, res, mat):
    bm = bmesh.new()
    rows = []
    for k, p in enumerate(path):
        t = (path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]).normalized()
        n = Vector((t.y, -t.x))
        half = STRAP_W / 2.0 - (0.6 if res == "high" and p.y > MOUTH + 28.0 else 0.0)
        thick = STRAP_T - (0.8 if p.y < MOUTH and p.x > -AXIS_Z else 0.0)
        rows.append([bm.verts.new(P(side * half, q.y, q.x))
                     for side in (-1, 1) for q in (p - n * thick / 2.0, p + n * thick / 2.0)])
    for r0, r1 in zip(rows, rows[1:]):
        for i0, i1 in ((0, 1), (1, 3), (3, 2), (2, 0)):
            bm.faces.new((r0[i0], r0[i1], r1[i1], r1[i0]))
    bm.faces.new((rows[0][0], rows[0][2], rows[0][3], rows[0][1]))
    bm.faces.new((rows[-1][0], rows[-1][1], rows[-1][3], rows[-1][2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = kc._link(res[:2] + "_strap", bm, mat)
    if res == "high":
        kc.bevel(obj, 0.0004, segments=2, angle=40)
    return obj


def stitching(mat, strap_line):
    bm = bmesh.new()

    def row_on_body(samples, d):
        for theta, y in samples:
            p = ring_point(theta, d, y)
            q = ring_point(theta + 0.01, d, y)
            t = (q - p).normalized()
            n = (p - Vector((0.0, y, -AXIS_Z))).normalized()
            n.y = 0.0
            n.normalize()
            add_box(bm, p + n * 0.25, t, n, t.cross(n), 2.4, 0.5, 0.7)

    n = 120
    row_on_body([(2 * math.pi * (i + 0.5) / n, MOUTH - BIND_H + 1.6) for i in range(n)], BIND_OUT)
    x0, x1, y0, y1 = PATCH
    perim = []
    for i in range(10):
        perim += [(x0 + 1.5 + (x1 - x0 - 3) * i / 10, y0 + 1.5)]
        perim += [(x0 + 1.5 + (x1 - x0 - 3) * i / 10, y1 - 1.5)]
    for j in range(9):
        perim += [(x0 + 1.5, y0 + 1.5 + (y1 - y0 - 3) * j / 9)]
        perim += [(x1 - 1.5, y0 + 1.5 + (y1 - y0 - 3) * j / 9)]
    for x, y in perim:
        u = max(-0.999, min(0.999, x / (A + PATCH_T)))
        c = math.copysign(abs(u) ** (N_FRONT / 2.0), u)
        p = ring_point(-math.acos(c), PATCH_T + 0.2, y)
        add_box(bm, p, Vector((1, 0, 0)), Vector((0, 0, -1)), Vector((0, 1, 0)), 2.0, 0.5, 0.7)
    for y in (LOOP_Y0 + 4.0, MOUTH - 8.0):
        for k in range(9):
            add_box(bm, Vector((-LOOP_W / 2 + 4 + k * (LOOP_W - 8) / 8, y, 0.25)),
                    Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), 3.0, 0.6, 0.8)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link("hi_stitching", bm, mat)


def weave_bump(mat, pitch, depth):
    nt, shader = mat.node_tree, kc._principled(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
    x, y, z = sep.outputs
    w = 2 * math.pi / pitch

    def cell(u, v):
        s = lambda a: kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", a, w))
        return kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "MULTIPLY", s(u), s(v)), 0.5, 0.5)

    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nsep.inputs["Vector"])
    weights = [kc._math(nt, "POWER", kc._math(nt, "ABSOLUTE", c), 4.0) for c in nsep.outputs]
    heights = [cell(y, z), cell(x, z), cell(x, y)]
    total = kc._math(nt, "ADD", kc._math(nt, "ADD", weights[0], weights[1]), weights[2])
    mixed = kc._math(nt, "ADD", kc._math(nt, "ADD", kc._math(nt, "MULTIPLY", heights[0], weights[0]),
                                         kc._math(nt, "MULTIPLY", heights[1], weights[1])),
                     kc._math(nt, "MULTIPLY", heights[2], weights[2]))
    height = kc._math(nt, "DIVIDE", mixed, kc._math(nt, "MAXIMUM", total, 1e-4))
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = depth
    nt.links.new(height, node.inputs["Height"])
    existing = kc._source(shader, "Normal")
    if existing:
        nt.links.new(existing, node.inputs["Normal"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def materials():
    hx = kc.hex_colour
    m = {}
    m["fabric"] = kc.pbr("cordura_black", hx("#161616"), 0.0, 0.86)
    kc.variation(m["fabric"], scale=0.03, colour=0.18, roughness=0.05, seed=1.0)
    weave_bump(m["fabric"], 0.0012, 0.0003)
    m["webbing"] = kc.pbr("webbing_black", hx("#141414"), 0.0, 0.82)
    kc.variation(m["webbing"], scale=0.02, colour=0.12, roughness=0.05, seed=4.0)
    weave_bump(m["webbing"], 0.0008, 0.0002)
    m["elastic"] = kc.pbr("elastic_black", hx("#131313"), 0.0, 0.78)
    kc.variation(m["elastic"], scale=0.02, colour=0.1, roughness=0.05, seed=6.0)
    kc.bump(m["elastic"], "weave", pitch=0.0011, depth=0.00025, axis="X")
    m["loop"] = kc.pbr("loop_pile_black", hx("#101010"), 0.0, 0.95)
    kc.variation(m["loop"], scale=0.01, colour=0.25, roughness=0.04, seed=3.0)
    kc.bump(m["loop"], "noise", pitch=0.0009, depth=0.00035)
    m["thread"] = kc.pbr("thread_black", hx("#262626"), 0.0, 0.75)
    return m


def parts_for(res, m, smoke_meshes):
    get = (lambda k: m[k]) if m else (lambda k: None)
    parts = [body(res, get("fabric")), loop(res, get("webbing")), patch(res, get("loop"))]
    line = strap_path(smoke_meshes, res)
    parts.append(strap(line, res, get("elastic")))
    return parts, line


def build_high(m, smoke_meshes):
    high, line = parts_for("high", m, smoke_meshes)
    high += [seams(m["webbing"]), stitching(m["thread"], line)]
    for obj in high:
        obj.name = obj.name if obj.name.startswith("hi_") else "hi_" + obj.name
        kc.smooth_by_angle(obj, 45.0)
    for obj in high:
        if obj.name.startswith(("hi_loop", "hi_patch")):
            kc.bevel(obj, 0.0004, segments=2, angle=40)
    return high


def triangulate(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()


def build_low(smoke_meshes):
    parts, _ = parts_for("low", None, smoke_meshes)
    for obj in parts:
        obj.data.materials.clear()
    print("pouch: low parts (tris): " + ", ".join(
        "%s %d" % (o.name, sum(max(len(p.vertices) - 2, 1) for p in o.data.polygons)) for o in parts))
    if os.environ.get("POUCH_PART_QA"):
        result = kc.qa(parts)
        for line in result["errors"] + result["warnings"]:
            print("pouch: PART QA %s" % line)
    low = kc.join(parts, NAME + "_low")
    triangulate(low)
    kc.smooth_by_angle(low, 35.0)
    return low


def add_views():
    kc.VIEWS["back"] = ((0, 0, -1), (0, 1, 0))
    kc.VIEWS["front"] = ((0.15, -0.1, 1), (0, 1, 0))
    kc.VIEWS["down"] = ((0.2, -1, 0.35), (0, 0, -1))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--qa", action="store_true", help="run the QA on the unbaked low mesh and stop")
    args = parser.parse_args(argv)

    add_views()
    kc.reset_scene()
    before = {k: set(getattr(bpy.data, k)) for k in ("materials", "images")}
    smoke_objs, smoke_meshes, smoke_attach = import_smoke()
    smoke_data = {k: [d for d in getattr(bpy.data, k) if d not in v] for k, v in before.items()}
    for o in smoke_objs:
        if o.type == "EMPTY":
            o.name = "smoke_" + o.name.replace("socket.", "")
    m = materials()
    high = build_high(m, smoke_meshes)
    low = build_low(smoke_meshes)

    kc.socket("socket.attach", (0.0, MOUTH / 2.0 * MM, 0.0), low, turn=(0.0, 0.0, 180.0))
    low["kit_kind"] = "pouch"
    pocket = bpy.data.objects.new("socket.pocket", None)
    pocket.empty_display_type = "PLAIN_AXES"
    pocket.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(pocket)
    pocket.matrix_world = smoke_attach.matrix_world.copy()
    pocket.parent = low
    pocket.matrix_parent_inverse = low.matrix_world.inverted()
    pocket["kit_accepts"] = "grenade"
    pocket["kit_envelope"] = list(KIT_ENVELOPE)

    print("pouch: low %d tris, high %d tris, %s mm (x/y/z); mouth %.1f mm up" % (
        kc.tris([low]), kc.tris(high), kc.dimensions_mm([low]), MOUTH))
    if args.qa:
        result = kc.qa([low])
        for line in result["errors"] + result["warnings"]:
            print("pouch: QA %s" % line)
        return
    kc.render_iteration(NAME, args.tag, high)
    kc.render_iteration(NAME, args.tag + "-smoke", high + smoke_meshes)
    if not args.bake:
        return

    kc.bake_high_to_low(low, high, NAME, size=1024, extrusion=0.0015, max_ray_distance=0.003)
    for mat in low.data.materials:
        kc._principled(mat).inputs["Specular IOR Level"].default_value = SPECULAR
    result = kc.qa([low])
    print("pouch: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("pouch: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("pouch: QA warning %s" % line)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
    smoke_keep = [o for o in smoke_objs]
    for o in smoke_keep:
        o.hide_set(True)
        o.hide_render = True
    kc.export_glb(NAME, [low])
    kc.render_iteration(NAME, "baked", [low])
    for o in smoke_meshes:
        o.hide_set(False)
        o.hide_render = False
    kc.render_iteration(NAME, "baked-smoke", [low] + smoke_meshes)
    for o in smoke_objs:
        bpy.data.objects.remove(o)
    for k, items in smoke_data.items():
        for d in items:
            getattr(bpy.data, k).remove(d)
    kc.save_blend(NAME)
    print("pouch: low %d tris, %s mm" % (kc.tris([low]), kc.dimensions_mm([low])))


main()
