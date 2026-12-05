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

NAME = "goggles"


LENS_HALF = 89.0
LENS_HALF_H = 30.0
LENS_THICK = 2.5
LENS_BULGE = 3.5
LENS_GROW = 1.8
NOSE_W, NOSE_H = 21.0, 16.0
Z_FRONT = -127.5
SIDE_RISE = 74.0
WRAP_HALF, WRAP_POW = 90.0, 2.4
TILT = 0.10
K_LOW, K_HIGH = 40, 80
EDGE = 0.03

HEAD_X, HEAD_Z = 80.0, 100.0
STRAP_W, STRAP_T = 40.0, 3.2
TAIL_LEN = 88.0
LUG_OUT = 16.0
TAIL_START = LUG_OUT + 1.5
TAIL_W = 36.8
TAIL_OFF = 2.15
TAIL_TAPER = 6.0
SLIDE_AT = 62.0
BACK_Z = 108.5
CELL = 16.0
CELL_PX = 4.0


def gm(p):
    return kc.game(p[0] / 1000.0, p[1] / 1000.0, p[2] / 1000.0)


def wrap_z(x):
    return Z_FRONT + SIDE_RISE * (abs(x) / WRAP_HALF) ** WRAP_POW


def wrap_dz(x):
    return math.copysign(SIDE_RISE * WRAP_POW / WRAP_HALF * (abs(x) / WRAP_HALF) ** (WRAP_POW - 1.0), x)


def surf(x, y):
    return Vector((x, y, wrap_z(x) + TILT * y))


def normal(x):
    return Vector((wrap_dz(x), TILT, -1.0)).normalized()


def lens_edges(x):
    sx = min(abs(x) / LENS_HALF, 1.0)
    base = max(0.0, 1.0 - sx ** 6.0) ** (1.0 / 6.0)
    taper = 1.0 - 0.27 * sx ** 2.5
    ax = abs(x)
    nose = NOSE_H * 0.5 * (1.0 + math.cos(math.pi * ax / NOSE_W)) if ax < NOSE_W else 0.0
    return LENS_HALF_H * base * taper, -LENS_HALF_H * base * taper + nose


class Station:

    def __init__(self, p, n):
        self.P, self.N = p, n
        self.out = Vector((0, 1, 0))
        self.W = 8.0


def stations(k_cols):
    phis = [-math.pi / 2 + EDGE + (math.pi - 2 * EDGE) * k / k_cols for k in range(k_cols + 1)]
    xs = [LENS_HALF * math.sin(p) for p in phis]
    pts = [(x, lens_edges(x)[1]) for x in xs] + [(x, lens_edges(x)[0]) for x in reversed(xs)]
    sts = [Station(surf(x, y), normal(x)) for x, y in pts]
    n = len(sts)
    for i, s in enumerate(sts):
        tangent = (sts[(i + 1) % n].P - sts[i - 1].P).normalized()
        s.out = tangent.cross(s.N).normalized()
    if sts[k_cols + 1 + k_cols // 2].out.y < 0:
        for s in sts:
            s.out = -s.out
    smooth = [(sts[i - 1].out + 2 * sts[i].out + sts[(i + 1) % n].out).normalized() for i in range(n)]
    for s, o in zip(sts, smooth):
        s.out = o
        s.W = 6.6 + 3.8 * abs(o.y)
    return sts


def column_top(k_cols, k):
    return 2 * k_cols + 1 - k


def sweep(sts, profile, seg_mat=None):
    bm = bmesh.new()
    n, m = len(sts), len(profile)
    rows = [[bm.verts.new(gm(s.P + (wa + wr * s.W) * s.out + h * s.N)) for wa, wr, h in profile]
            for s in sts]
    for i in range(n):
        j = (i + 1) % n
        for a in range(m):
            b = (a + 1) % m
            face = bm.faces.new((rows[i][a], rows[i][b], rows[j][b], rows[j][a]))
            face.material_index = (seg_mat or {}).get(a, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


FRAME_PROFILE = [(0.0, 0.0, 2.5), (0.5, 0.45, 5.5), (0.0, 1.0, 1.5), (1.2, 1.0, -5.0),
                 (1.2, 1.0, -15.0), (0.0, 0.0, -15.0)]
FOAM_PROFILE = [(1.6, 0.0, -12.5), (1.2, 1.0, -12.5), (2.2, 1.0, -22.0), (0.4, 0.94, -27.5),
                (1.4, 0.16, -27.5), (1.2, 0.0, -22.0)]


def lens_bm(sts, k_cols):
    bm = bmesh.new()
    half = LENS_THICK / 2

    def point(k, t, h):
        bottom, top = sts[k], sts[column_top(k_cols, k)]
        a = bottom.P + LENS_GROW * bottom.out
        b = top.P + LENS_GROW * top.out
        sx = abs(a.x) / LENS_HALF
        bulge = LENS_BULGE * max(0.0, 1.0 - sx ** 2) * (1.0 - abs(2 * t - 1.0))
        return bm.verts.new(gm(a.lerp(b, t) + (h + bulge) * bottom.N))

    ts = (0.0, 0.5, 1.0)
    front = [[point(k, t, half) for k in range(k_cols + 1)] for t in ts]
    back = [[point(k, t, -half) for k in range(k_cols + 1)] for t in ts]
    rows = len(ts)
    for k in range(k_cols):
        for r in range(rows - 1):
            bm.faces.new((front[r][k], front[r][k + 1], front[r + 1][k + 1], front[r + 1][k]))
            bm.faces.new((back[r][k], back[r + 1][k], back[r + 1][k + 1], back[r][k + 1]))
        for r in (0, rows - 1):
            bm.faces.new((front[r][k], back[r][k], back[r][k + 1], front[r][k + 1]))
    for k in (0, k_cols):
        for r in range(rows - 1):
            bm.faces.new((front[r][k], front[r + 1][k], back[r + 1][k], back[r][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def box_bm(centre, ax, ay, az, dims):
    bm = bmesh.new()
    verts = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                p = centre + ax * (i * dims[0] / 2) + ay * (j * dims[1] / 2) + az * (k * dims[2] / 2)
                verts[(i, j, k)] = bm.verts.new(gm(p))
    for quad in (((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)),
                 ((-1, -1, 1), (-1, 1, 1), (1, 1, 1), (1, -1, 1)),
                 ((-1, -1, -1), (-1, -1, 1), (1, -1, 1), (1, -1, -1)),
                 ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)),
                 ((-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)),
                 ((1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1))):
        bm.faces.new([verts[c] for c in quad])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def catmull(points, per=30):
    pts = [points[0] * 2 - points[1]] + list(points) + [points[-1] * 2 - points[-2]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(per):
            t = j / per
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(points[-1])
    return out


class Path:

    def __init__(self, control):
        dense = catmull([Vector(p) for p in control])
        self.pos, self.s = [dense[0]], [0.0]
        for a, b in zip(dense, dense[1:]):
            self.pos.append(b)
            self.s.append(self.s[-1] + (b - a).length)
        self.length = self.s[-1]

    def at(self, s):
        s = min(max(s, 0.0), self.length)
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.s[mid] <= s:
                lo = mid
            else:
                hi = mid
        f = (s - self.s[lo]) / max(self.s[hi] - self.s[lo], 1e-9)
        pos = self.pos[lo].lerp(self.pos[hi], f)
        a, b = max(lo - 3, 0), min(hi + 3, len(self.s) - 1)
        t = (self.pos[b] - self.pos[a]).normalized()
        n = Vector((-t.y, t.x))
        if n.dot(pos) < 0:
            n = -n
        return pos, t, n


STRAP_DROP = 10.0


def game3(pos, o_n, n, y):
    drop = STRAP_DROP * (max(pos.y, 0.0) / BACK_Z) ** 2
    return Vector((pos.x + n.x * o_n, y - drop, pos.y + n.y * o_n))


def sample(s0, s1, step):
    out, k = [s0], math.floor(s0 / step + 1e-6) + 1
    while k * step < s1 - 1.5:
        out.append(k * step)
        k += 1
    return out + [s1]


def tail_width(s):
    start = TAIL_LEN - TAIL_TAPER
    if s <= start:
        return TAIL_W
    u = (s - start) / TAIL_TAPER
    return TAIL_W * max(0.3, math.sqrt(max(0.0, 1.0 - u * u)))


def ribbon_bm(path, svals, off, width_fn=None, uv_for=None, dirty=None):
    bm = bmesh.new()
    info = {}
    rows = []
    for s in svals:
        pos, _, n = path.at(s)
        hw = (width_fn(s) if width_fn else STRAP_W) / 2
        row = {}
        for oi, o in ((0, off - STRAP_T / 2), (1, off + STRAP_T / 2)):
            for yi, y in ((0, -hw), (1, hw)):
                v = bm.verts.new(gm(game3(pos, o, n, y)))
                info[v] = (s, oi, y)
                row[(oi, yi)] = v
        rows.append(row)
    roles = {}

    def add(role, s_ref, verts):
        roles[bm.faces.new(verts)] = (role, s_ref)

    spans = sorted(range(len(rows) - 1), key=lambda i: not (dirty and dirty(svals[i], svals[i + 1])))
    for i in spans:
        a, b, r = rows[i], rows[i + 1], svals[i]
        add("outer", r, (a[(1, 0)], a[(1, 1)], b[(1, 1)], b[(1, 0)]))
        add("inner", r, (a[(0, 0)], b[(0, 0)], b[(0, 1)], a[(0, 1)]))
        add("top", r, (a[(0, 1)], b[(0, 1)], b[(1, 1)], a[(1, 1)]))
        add("bottom", r, (a[(0, 0)], a[(1, 0)], b[(1, 0)], b[(0, 0)]))
    add("cap0", svals[0], (rows[0][(0, 0)], rows[0][(0, 1)], rows[0][(1, 1)], rows[0][(1, 0)]))
    add("cap1", svals[-1], (rows[-1][(0, 0)], rows[-1][(1, 0)], rows[-1][(1, 1)], rows[-1][(0, 1)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if uv_for:
        layer = bm.loops.layers.uv.new("UVMap")
        for face, (role, s_ref) in roles.items():
            for loop in face.loops:
                s, oi, y = info[loop.vert]
                loop[layer].uv = uv_for(role, s, s_ref, oi, y)
    return bm


def high_uv(role, s, s_ref, oi, y):
    if role in ("outer", "inner"):
        return (s / 1000.0, y / 1000.0)
    if role in ("top", "bottom"):
        return (s / 1000.0, oi * STRAP_T / 1000.0)
    return (oi * STRAP_T / 1000.0, y / 1000.0)


STRAP_ROWS_PX = 72.0
SHEET = 1024.0


def low_uv(role, s, s_ref, oi, y):
    along = (s - math.floor(s_ref / CELL + 1e-6) * CELL) * CELL_PX
    across = (y + STRAP_W / 2) * CELL_PX
    thick = oi * STRAP_T * CELL_PX
    origin = {"outer": (4, 4, across, along), "inner": (172, 4, across, along),
              "top": (340, 4, along, thick), "bottom": (412, 4, along, thick),
              "cap0": (484, 4, across, thick), "cap1": (652, 4, across, thick)}[role]
    return ((origin[0] + origin[2]) / SHEET, (origin[1] + origin[3]) / SHEET)


def low_uv_tail(role, s, s_ref, oi, y):
    if role != "outer":
        return low_uv(role, s, s_ref, oi, y)
    along = (s - math.floor(s_ref / CELL + 1e-6) * CELL) * CELL_PX
    return ((820 + (y + TAIL_W / 2) * CELL_PX) / SHEET, (4 + along) / SHEET)


def csg(base, steps):
    obj = kc._link("csg_base", base)
    tools = []
    for operation, tool in steps:
        cutter = kc._link("csg_tool", tool)
        tools.append(cutter)
        mod = obj.modifiers.new("csg", "BOOLEAN")
        mod.operation, mod.solver, mod.object = operation, "EXACT", cutter
        kc.apply_modifiers(obj)
    result = bmesh.new()
    result.from_mesh(obj.data)
    for o in tools + [obj]:
        mesh = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(mesh)
    return result


def slide_bm(path, s_c):
    pos, t, n = path.at(s_c)
    t3, n3, up = Vector((t.x, 0, t.y)), Vector((n.x, 0, n.y)), Vector((0, 1, 0))

    def part(s_a, n_a, ds, dn, dy):
        return box_bm(game3(pos, n_a, n, 0.0) + t3 * s_a, t3, up, n3, (ds, dy, dn))

    return csg(part(0, 1.7, 15.0, 12.6, 47.4), [
        ("DIFFERENCE", part(0, 1.35, 20.0, 8.3, 42.4)),
        ("DIFFERENCE", part(-3.0, 6.75, 3.0, 4.5, 41.6)),
        ("DIFFERENCE", part(3.0, 6.75, 3.0, 4.5, 41.6)),
        ("UNION", part(0, 8.5, 2.8, 1.8, 41.6)),
        ("UNION", part(6.0, 8.3, 2.8, 1.2, 41.6))])


def materials():
    hexc = kc.hex_colour
    m = {}
    frame = kc.pbr("goggles_frame", hexc("#7b6845"), 0.0, 0.62)
    kc.variation(frame, scale=0.03, colour=0.14, roughness=0.12, seed=1.0)
    kc.bump(frame, "noise", pitch=0.0006, depth=0.00008)
    kc.edge_wear(frame, colour=hexc("#a8956f"), width=0.0007, metallic=0.0, roughness=0.8)
    m["frame"] = frame
    dark = kc.pbr("goggles_vent_dark", hexc("#121212"), 0.0, 0.95)
    m["dark"] = dark
    foam = kc.pbr("goggles_foam", hexc("#1f2020"), 0.0, 0.96)
    kc.variation(foam, scale=0.012, colour=0.25, roughness=0.05, seed=3.0)
    kc.bump(foam, "noise", pitch=0.0011, depth=0.0005)
    m["foam"] = foam
    m["strap"] = weave_material("goggles_strap", hexc("#4b5233"))
    slide = kc.pbr("goggles_slide", hexc("#161616"), 0.0, 0.42)
    kc.variation(slide, scale=0.02, colour=0.1, roughness=0.08, seed=5.0)
    kc.edge_wear(slide, colour=hexc("#4a4a4a"), width=0.0006, metallic=0.0, roughness=0.6)
    m["slide"] = slide
    lug = kc.pbr("goggles_lug", hexc("#7b6845"), 0.0, 0.62)
    kc.variation(lug, scale=0.03, colour=0.14, roughness=0.12, seed=2.0)
    kc.bump(lug, "noise", pitch=0.0006, depth=0.00008)
    m["lug"] = lug
    lens = kc.pbr("goggles_lens", hexc("#2a2e30"), 0.0, 0.03)
    shader = kc._principled(lens)
    shader.inputs["Alpha"].default_value = 0.55
    shader.inputs["Specular IOR Level"].default_value = 0.8
    lens.surface_render_method = "BLENDED"
    lens.use_backface_culling = True
    m["lens"] = lens
    return m


def weave_material(name, colour, rib=0.0020, thread=0.0020, depth=0.0004):
    mat = kc.pbr(name, colour, 0.0, 0.93)
    nt, shader = mat.node_tree, kc._principled(mat)
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    ribs = kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", v, 2 * math.pi / rib)), 0.5, 0.5)
    cross = kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", u, 2 * math.pi / thread)), 0.1, 0.9)
    height = kc._math(nt, "MULTIPLY", ribs, cross)
    shade = kc._math(nt, "MULTIPLY_ADD", height, 0.38, 0.62)
    grey = nt.nodes.new("ShaderNodeCombineColor")
    for channel in ("Red", "Green", "Blue"):
        nt.links.new(shade, grey.inputs[channel])
    mix, out = kc._mix(nt, "RGBA", 1.0, kc._current(shader, "Base Color"), grey.outputs["Color"])
    mix.blend_type = "MULTIPLY"
    nt.links.new(out, shader.inputs["Base Color"])
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = depth
    nt.links.new(height, node.inputs["Height"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


class Cutter:

    def __init__(self, x, y, h, slope, width=9.5, height=4.4, depth=8.0):
        n = normal(x)
        tx = surf(x + 1.0, y + slope) - surf(x, y)
        tx = (tx - n * tx.dot(n)).normalized()
        ty = n.cross(tx).normalized()
        if ty.y < 0:
            ty = -ty
        self.centre = surf(x, y) + n * h
        self.ax, self.ay, self.az = tx, ty, n
        self.dims = (width, height, depth)

    def mesh(self):
        return box_bm(self.centre, self.ax, self.ay, self.az, self.dims)

    def inside(self, p):
        d = p - self.centre
        return (abs(d.dot(self.ax)) <= self.dims[0] / 2 + 0.4 and abs(d.dot(self.ay)) <= self.dims[1] / 2 + 0.4
                and abs(d.dot(self.az)) <= self.dims[2] / 2 + 0.4)


def edge_slope(x, which):
    return (lens_edges(x + 0.5)[which] - lens_edges(x - 0.5)[which])


def vent_cutters():
    cutters = []
    for i in range(-3, 4):
        x = i * 16.0
        top, _ = lens_edges(x)
        cutters.append(Cutter(x, top + 5.3, 5.5, edge_slope(x, 0)))
    for x in (-52, -37, 37, 52):
        _, bottom = lens_edges(x)
        cutters.append(Cutter(x, bottom - 4.8, 5.5, edge_slope(x, 1)))
    return cutters


def to_game_mm(p):
    return Vector((p.x * 1000.0, p.z * 1000.0, -p.y * 1000.0))


def cut_vents(frame, cutters, mark=True):
    tools = []
    for c in cutters:
        obj = kc._link("cutter", c.mesh())
        tools.append(obj)
    for obj in tools:
        mod = frame.modifiers.new("Vent", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.solver = "EXACT"
        mod.object = obj
        kc.apply_modifiers(frame)
    for obj in tools:
        bpy.data.objects.remove(obj)
    for poly in frame.data.polygons if mark else []:
        centre = to_game_mm(poly.center)
        facing = Vector((poly.normal.x, poly.normal.z, -poly.normal.y))
        if any(c.inside(centre) and facing.dot(c.az) > 0.9 for c in cutters):
            poly.material_index = 1
    return frame


def smooth(obj, degrees=40.0):
    kc.smooth_by_angle(obj, degrees)
    return obj


LUG_RINGS = ((-6.0, 13.0, 46.0, 3.0), (4.0, 12.0, 44.0, 3.0), (11.0, 10.8, 42.8, 3.2),
             (14.5, 9.8, 41.8, 3.0), (LUG_OUT + 1.0, 8.8, 41.2, 2.6))


def lug_bm(anchor, direction):
    ax = Vector((direction.x, 0, direction.y)).normalized()
    az = Vector((-ax.z, 0, ax.x))
    up = Vector((0, 1, 0))
    bm = bmesh.new()
    rings = []
    for a, thick, height, c in LUG_RINGS:
        w, h = thick / 2, height / 2
        pts = [(w - c, h), (w, h - c), (w, c - h), (w - c, -h), (c - w, -h), (-w, c - h), (-w, h - c), (c - w, h)]
        rings.append([bm.verts.new(gm(anchor + ax * a + az * u + up * v)) for u, v in pts])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def clearance(path):
    ring = [(HEAD_X * math.cos(a * math.pi / 180), HEAD_Z * math.sin(a * math.pi / 180)) for a in range(0, 360)]
    worst = 1e9
    for i in range(0, 400):
        s = path.length * i / 400
        pos, _, n = path.at(s)
        if pos.y < -20:
            continue
        inner = pos - n * (STRAP_T / 2)
        worst = min(worst, min(math.hypot(inner.x - x, inner.y - z) for x, z in ring))
    return worst


def build(m):
    sts_high, sts_low = stations(K_HIGH), stations(K_LOW)

    k = K_LOW
    end = (sts_low[k].P + sts_low[k + 1].P) / 2
    end_st = sts_low[k]
    anchor = end + end_st.out * 6.0 - end_st.N * 8.0
    right = [Vector((anchor.x, anchor.z)), Vector((anchor.x + 0.5, -30.0)), Vector((87.0, -6.0)),
             Vector((85.8, 24.0)), Vector((75.5, 58.0)), Vector((54.5, 87.0)),
             Vector((27.5, 103.5)), Vector((0.0, BACK_Z))]
    left = [Vector((-p.x, p.y)) for p in right]
    path = Path(left + right[::-1][1:])
    start_dir = path.at(0.0)[1]
    left_anchor = Vector((-anchor.x, 0, anchor.z))
    right_anchor = Vector((anchor.x, 0, anchor.z))
    right_dir = path.at(path.length)[1]
    print("goggles: strap path %.0f mm, lug anchor x=%.1f z=%.1f, %.1f mm clear of the %dx%d head" % (
        path.length, anchor.x, anchor.z, clearance(path), 2 * HEAD_X, 2 * HEAD_Z))

    high = []

    def keep(obj, mat, bevel=0.0006, segments=2):
        obj.data.materials.append(mat)
        if bevel:
            kc.bevel(obj, bevel, segments)
            kc.apply_modifiers(obj)
        smooth(obj)
        high.append(obj)
        return obj

    inner_dark = {4: 1, 5: 1}
    frame = kc._link("hi_frame", sweep(sts_high, FRAME_PROFILE, inner_dark), m["frame"])
    frame.data.materials.append(m["dark"])
    cut_vents(frame, vent_cutters())
    kc.bevel(frame, 0.0007, 2)
    kc.apply_modifiers(frame)
    smooth(frame)
    high.append(frame)
    keep(kc._link("hi_foam", sweep(sts_high, FOAM_PROFILE)), m["foam"], 0.0008, 2)
    keep(kc._link("hi_lug_l", lug_bm(left_anchor, start_dir)), m["lug"], 0.0016, 3)
    keep(kc._link("hi_lug_r", lug_bm(right_anchor, -right_dir)), m["lug"], 0.0016, 3)
    main = ribbon_bm(path, [LUG_OUT + (path.length - 2 * LUG_OUT) * i / 160 for i in range(161)], 0.0, None, high_uv)
    tail_s = sample(TAIL_START, TAIL_LEN - TAIL_TAPER, 2.0) + [TAIL_LEN - TAIL_TAPER + 1.0 * i for i in range(1, 7)]
    tail = ribbon_bm(path, tail_s, TAIL_OFF, tail_width, high_uv)
    keep(kc.join([kc._link("hi_strap", main), kc._link("hi_tail", tail)], "hi_strap"), m["strap"], 0.0006, 2)
    keep(kc._link("hi_slide", slide_bm(path, SLIDE_AT)), m["slide"], 0.0006, 2)

    plain = kc.pbr("goggles_low_plain", kc.hex_colour("#808080"), 0.0, 0.7)
    lo_frame = kc._link("lo_frame", sweep(sts_low, FRAME_PROFILE), plain)
    cut_vents(lo_frame, vent_cutters(), mark=False)
    parts = [lo_frame,
             kc._link("lo_foam", sweep(sts_low, FOAM_PROFILE), plain),
             kc._link("lo_lug_l", lug_bm(left_anchor, start_dir), plain),
             kc._link("lo_lug_r", lug_bm(right_anchor, -right_dir), plain),
             kc._link("lo_slide", slide_bm(path, SLIDE_AT), plain)]
    rest = kc.join(parts, "lo_rest")
    kc._ensure_uv(rest, 1024, 4)
    scale = (1024.0 - STRAP_ROWS_PX) / 1024.0
    layer = rest.data.uv_layers.active
    layer.name = "UVMap"
    for item in layer.data:
        item.uv = (item.uv[0] * scale, item.uv[1] * scale + STRAP_ROWS_PX / 1024.0)
    low_step = 8.0

    def dirty(a, b):
        near_slide = b > SLIDE_AT - 11.0 and a < SLIDE_AT + 11.0
        round_end = b > TAIL_LEN - TAIL_TAPER - 0.5 and a < TAIL_LEN + 0.5
        return near_slide or round_end or a < LUG_OUT + 1.0 or b > path.length - LUG_OUT - 1.0

    main_low = kc._link("lo_strap", ribbon_bm(path, sample(LUG_OUT, path.length - LUG_OUT, low_step), 0.0, None, low_uv, dirty), plain)
    tail_low = kc._link("lo_tail", ribbon_bm(path, sample(TAIL_START, TAIL_LEN - TAIL_TAPER, low_step)
                                             + [TAIL_LEN - TAIL_TAPER + d for d in (2.0, 4.0, 6.0)],
                                             TAIL_OFF, tail_width, low_uv_tail, dirty), plain)
    low = kc.join([rest, main_low, tail_low], "goggles")
    kc.smooth_by_angle(low, 35.0)

    lens = kc._link("goggles_lens", lens_bm(sts_low, K_LOW), m["lens"])
    kc._ensure_uv(lens, 1024, 4)
    smooth(lens, 60.0)
    high_all = high + [lens]

    pts = kc._corners([low, lens])
    lift = -min(p.z for p in pts)
    shift = Matrix.Translation(Vector((0, 0, lift)))
    for obj in high + [low, lens]:
        obj.data.transform(shift)
    return high_all, low, lens, lift * 1000.0


def volume(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = obj.evaluated_get(deps).to_mesh()
    total = 0.0
    for tri in mesh.loop_triangles:
        a, b, c = (mesh.vertices[i].co for i in tri.vertices)
        total += a.dot(b.cross(c)) / 6.0
    obj.evaluated_get(deps).to_mesh_clear()
    return total * 1e9


def head_ghost(lift):
    bm = bmesh.new()
    rings = []
    for y in (lift - 70.0, lift + 50.0):
        rings.append([bm.verts.new(gm((HEAD_X * math.cos(2 * math.pi * i / 64), y,
                                       HEAD_Z * math.sin(2 * math.pi * i / 64)))) for i in range(64)])
    for i in range(64):
        j = (i + 1) % 64
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(rings[1])
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link("head_ghost", bm, kc.pbr("goggles_head_ghost", kc.hex_colour("#b98f76"), 0.0, 0.8))


def add_rear_view():
    kc.VIEWS["rear"] = ((0.5, -0.35, -0.8), (0, 1, 0))
    kc.VIEWS["left"] = ((0.9, -0.4, 0.25), (0, 1, 0))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    parser.add_argument("--rear", action="store_true", help="add a view from behind")
    parser.add_argument("--only", help="render only these high objects (comma separated), close up")
    parser.add_argument("--head", action="store_true", help="also render the goggles on a 160 x 200 mm head")
    parser.add_argument("--qa", action="store_true", help="QA the unbaked low mesh and stop")
    args = parser.parse_args(argv)
    if args.rear:
        add_rear_view()

    kc.reset_scene()
    m = materials()
    high, low, lens, lift = build(m)

    kc.socket("socket.head", (0.0, lift / 1000.0, 0.0), low)

    print("goggles: low %d tris (lens %d), high %d tris, %s mm (x/y/z), eye height %.1f mm" % (
        kc.tris([low, lens]), kc.tris([lens]), kc.tris(high), kc.dimensions_mm([low, lens]), lift))
    for obj in high + [low, lens]:
        if volume(obj) < 0:
            print("goggles: WARNING %s has inward-facing normals" % obj.name)
    if args.qa:
        result = kc.qa([low, lens])
        for line in result["errors"] + result["warnings"]:
            print("goggles: QA %s" % line)
        for poly in low.data.polygons:
            if poly.area < 1e-8:
                print("goggles: zero-area face at %s mm (%d verts)" % (to_game_mm(poly.center), len(poly.vertices)))
        return
    shown = [o for o in high if not args.only or o.name in args.only.split(",")]
    kc.render_iteration(NAME, args.tag, shown)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low, lens])
    if args.head:
        head = head_ghost(lift)
        kc.render_iteration(NAME, args.tag + "-head", high + [head])
        bpy.data.objects.remove(head)
    if not args.bake:
        return

    body_high = [o for o in high if o is not lens]
    kc.bake_high_to_low(low, body_high, NAME, size=1024, extrusion=0.004, max_ray_distance=0.009)
    result = kc.qa([low, lens])
    print("goggles: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("goggles: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("goggles: QA warning %s" % line)
    for obj in body_high:
        obj.hide_set(True)
        obj.hide_render = True
    kc.export_glb(NAME, [low, lens])
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [low, lens])
    print("goggles: low %d tris, %s mm" % (kc.tris([low, lens]), kc.dimensions_mm([low, lens])))


main()
