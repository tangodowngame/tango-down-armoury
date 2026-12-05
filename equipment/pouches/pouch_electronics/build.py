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

NAME = "pouch_electronics"
MM = 0.001


def P(x, y, z):
    return kc.game(x * MM, y * MM, z * MM)


def V(v):
    return P(v[0], v[1], v[2])


A, H, ZC, B, R = 50.0, 160.0, -32.0, 26.5, 14.0
N_FRONT, N_BACK = 2.7, 8.0
CROWN = 0.10
BOW_R, BOW_L = 4.0, 2.0
BOW_PEAK_R, BOW_PEAK_L = 90.0, 66.0
SLUMP = 1.8
BACK_Z = ZC + B

RES = {
    "high": dict(ring=120, corner=14, mid_step=3.5, arc=14, tube=8, cord=22, turn=30, cap=(12, 8),
                 cyl=32, ring_sym=48, grid=(24, 16), lug=16),
    "low": dict(ring=48, corner=8, mid_step=40.0, arc=4, tube=6, cord=10, turn=10, cap=(6, 4),
                cyl=12, ring_sym=20, grid=(4, 3), lug=10),
}

SLIDER_A, SLIDER_B = 26.0, 85.0
G0, G1 = 32.5, 78.5
SLIDER_LEN = 12.0
BAND_OUT = 1.95


def inset(y):
    d = min(y, H - y)
    return R - math.sqrt(R * R - (R - d) ** 2) if d < R else 0.0


def bow(y, side):
    amp, peak = (BOW_R, BOW_PEAK_R) if side >= 0 else (BOW_L, BOW_PEAK_L)
    t = (y - peak) / (peak if y < peak else H - peak)
    return amp * max(0.0, 1 - t * t)


def half_w(y, side=1):
    return A - inset(y) + bow(y, side)


def slump(x, y):
    across = max(0.0, 1.0 - (x / (A + 6.0)) ** 2)
    k = min(1.0, max(0.0, (y - (H - 50.0)) / 50.0))
    return SLUMP * across * k * k * (3 - 2 * k)


def slumped(obj):
    for v in obj.data.vertices:
        v.co.z -= slump(v.co.x / MM, v.co.z / MM) * MM
    return obj


def depth_back(y):
    return B - 0.9 * inset(y)


def depth_front(y):
    t = (y - 74.0) / 80.0
    return B * (1 - CROWN * t * t) - 0.9 * inset(y)


def front_z(x, y):
    a, b = half_w(y, 1 if x >= 0 else -1), depth_front(y)
    u = min(abs(x) / a, 0.999999)
    return ZC - b * (1 - u ** N_FRONT) ** (1 / N_FRONT)


def front_frame(x, y, h=0.0):
    e = 0.05
    p = Vector((x, y, front_z(x, y)))
    tx = Vector((2 * e, 0, front_z(x + e, y) - front_z(x - e, y)))
    ty = Vector((0, 2 * e, front_z(x, y + e) - front_z(x, y - e)))
    n = -(tx.cross(ty)).normalized()
    return p + n * h, n


def _outline():
    cx, ct, cb = A - R, H - R, R
    quarter = math.pi * R / 2

    def line(p0, p1, n):
        length = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        return ("line", length, lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t,
                                           n[0], n[1]))

    def arc(c, a0, a1):
        def f(t):
            a = math.radians(a0 + (a1 - a0) * t)
            return (c[0] + R * math.cos(a), c[1] + R * math.sin(a), math.cos(a), math.sin(a))
        return ("arc", quarter, f)

    return [line((0, H), (cx, H), (0, 1)), arc((cx, ct), 90, 0),
            line((A, ct), (A, cb), (1, 0)), arc((cx, cb), 0, -90),
            line((cx, 0), (-cx, 0), (0, -1)), arc((-cx, cb), -90, -180),
            line((-A, cb), (-A, ct), (-1, 0)), arc((-cx, ct), 180, 90),
            line((-cx, H), (0, H), (0, 1))]


SEGMENTS = _outline()
PERIM = sum(length for _, length, _ in SEGMENTS)


def outline_at(s):
    s %= PERIM
    for _, length, f in SEGMENTS:
        if s <= length:
            x, y, nx, ny = f(s / length)
            return (x + math.copysign(bow(y, x), x), y, nx, ny)
        s -= length
    x, y, nx, ny = SEGMENTS[-1][2](1.0)
    return (x + math.copysign(bow(y, x), x), y, nx, ny)


def seam_point(s, out=0.0, dz=0.0):
    x, y, nx, ny = outline_at(s)
    ahead = outline_at(s + 0.01)
    behind = outline_at(s - 0.01)
    t = Vector((ahead[0] - behind[0], ahead[1] - behind[1], 0)).normalized()
    n = Vector((nx, ny, 0))
    return Vector((x, y, ZC + dz)) + n * out, t, n


def s_samples(s0, s1, res):
    steps = RES[res]["arc"]
    found = {round(s0, 4), round(s1, 4)}
    acc = 0.0
    breaks = []
    for kind, length, _ in SEGMENTS:
        breaks.append(acc)
        if kind == "arc":
            breaks += [acc + length * i / steps for i in range(1, steps)]
        elif length > 100:
            cuts = max(2, round(length / (10.0 if res == "high" else 22.0)))
            breaks += [acc + length * i / cuts for i in range(1, cuts)]
        acc += length
    for lap in (-1, 0, 1, 2):
        for b in breaks:
            v = b + lap * PERIM
            if s0 < v < s1:
                found.add(round(v, 4))
    out = []
    for v in sorted(found):
        if not out or v - out[-1] > 0.05:
            out.append(v)
    return out


def add_box(bm, c, ex, ey, ez, sx, sy, sz):
    vs = [bm.verts.new(V(c + ex * (a * sx / 2) + ey * (b * sy / 2) + ez * (d * sz / 2)))
          for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    for quad in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in quad])


def finish_closed(bm, name, mat):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def tube(name, pts, radii, sides, mat, closed=False, caps=True):
    pts = [Vector(p) for p in pts]
    n = len(pts)
    radii = [radii] * n if isinstance(radii, (int, float)) else list(radii)
    tans = []
    for i in range(n):
        if closed:
            t = pts[(i + 1) % n] - pts[(i - 1) % n]
        else:
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        tans.append(t.normalized())
    ref = Vector((0, 1, 0)) if abs(tans[0].y) < 0.9 else Vector((1, 0, 0))
    nrm = (ref - tans[0] * ref.dot(tans[0])).normalized()
    frames = []
    for i in range(n):
        if i:
            nrm = (nrm - tans[i] * nrm.dot(tans[i])).normalized()
        frames.append((nrm.copy(), tans[i].cross(nrm)))
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(pts):
        a, b = frames[i]
        rings.append([bm.verts.new(V(p + (a * math.cos(2 * math.pi * k / sides)
                                          + b * math.sin(2 * math.pi * k / sides)) * radii[i]))
                      for k in range(sides)])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((r0[k], r0[j], r1[j], r1[k]))
    if closed:
        best = min(range(sides), key=lambda s: sum(
            (Vector(rings[-1][k].co) - Vector(rings[0][(k + s) % sides].co)).length
            for k in range(sides)))
        for k in range(sides):
            j = (k + 1) % sides
            bm.faces.new((rings[-1][k], rings[-1][j], rings[0][(j + best) % sides],
                          rings[0][(k + best) % sides]))
    elif caps:
        ends = []
        if caps in (True, "near"):
            ends.append((rings[0], pts[0]))
        if caps in (True, "far"):
            ends.append((rings[-1], pts[-1]))
        for ring, p in ends:
            c = bm.verts.new(V(p))
            for k in range(sides):
                bm.faces.new((ring[k], ring[(k + 1) % sides], c))
    return finish_closed(bm, name, mat)


def smooth_path(pts, per_span):
    pts = [Vector(p) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(per_span):
            t = k / per_span
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1])
    return out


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
    m["fabric"] = kc.pbr("ranger_nylon", hx("#4a5a3a"), 0.0, 0.88)
    kc.variation(m["fabric"], scale=0.035, colour=0.16, roughness=0.06, seed=1.0)
    weave_bump(m["fabric"], 0.0011, 0.00028)
    m["webbing"] = kc.pbr("webbing", hx("#6a7852"), 0.0, 0.8)
    kc.variation(m["webbing"], scale=0.02, colour=0.12, roughness=0.05, seed=4.0)
    weave_bump(m["webbing"], 0.0016, 0.00045)
    m["strap"] = kc.pbr("strap", hx("#38452d"), 0.0, 0.85)
    kc.variation(m["strap"], scale=0.02, colour=0.12, roughness=0.05, seed=5.0)
    weave_bump(m["strap"], 0.0012, 0.0003)
    m["tape"] = kc.pbr("zip_tape", hx("#3b4830"), 0.0, 0.9)
    kc.variation(m["tape"], scale=0.02, colour=0.12, roughness=0.05, seed=2.0)
    weave_bump(m["tape"], 0.0009, 0.00022)
    m["teeth"] = kc.pbr("zip_teeth", hx("#151515"), 0.0, 0.45)
    m["thread"] = kc.pbr("thread", hx("#9aa573"), 0.0, 0.75)
    m["dark"] = kc.pbr("zip_interior", hx("#070807"), 0.0, 0.95)
    m["loop"] = kc.pbr("loop_pile", hx("#1c1e1b"), 0.0, 0.95)
    kc.variation(m["loop"], scale=0.01, colour=0.25, roughness=0.04, seed=3.0)
    kc.bump(m["loop"], "noise", pitch=0.0009, depth=0.00035)
    m["symbol"] = kc.pbr("embroidery", hx("#c4a56b"), 0.0, 0.7)
    kc.bump(m["symbol"], "weave", pitch=0.0009, depth=0.00018, axis="Y")
    m["cord"] = kc.pbr("paracord", hx("#7d5f3a"), 0.0, 0.8)
    kc.bump(m["cord"], "noise", pitch=0.0012, depth=0.0003)
    m["steel"] = kc.pbr("nickel", hx("#b9bcc0"), 0.9, 0.32)
    m["slider"] = kc.pbr("slider_metal", hx("#8d9094"), 0.85, 0.42)
    m["cable"] = kc.pbr("cable_grey", hx("#8e9194"), 0.0, 0.5)
    m["rubber"] = kc.pbr("rubber_black", hx("#111211"), 0.0, 0.62)
    return m


def ring_pts(y, n):
    bf, bb = depth_front(y), depth_back(y)
    pts = []
    for i in range(n):
        th = 2 * math.pi * i / n
        c, s = math.cos(th), math.sin(th)
        a = half_w(y, 1 if c >= 0 else -1)
        back = s > 1e-9
        e = 2.0 / (N_BACK if back else N_FRONT)
        pts.append(Vector((a * math.copysign(abs(c) ** e, c), y,
                           ZC + (bb if back else bf) * math.copysign(abs(s) ** e, s))))
    return pts


def body_ys(res):
    k = RES[res]["corner"]
    bottom = [R * (1 - math.cos(math.radians(90 * i / k))) for i in range(k + 1)]
    n = max(1, round((H - 2 * R) / RES[res]["mid_step"]))
    mid = [R + (H - 2 * R) * i / n for i in range(1, n)]
    return bottom + mid + [H - y for y in reversed(bottom)]


def smoothstep(x, lo, hi):
    t = min(1.0, max(0.0, (x - lo) / (hi - lo)))
    return t * t * (3 - 2 * t)


PUCKER_AT = [(sx * 36.0, sy) for sx in (-1, 1) for sy in (142.0, 18.0)]


def pucker(x, y):
    total = 0.0
    for cx, cy in PUCKER_AT:
        dx, dy = x - cx, y - cy
        r = math.hypot(dx, dy)
        if r < 1e-6:
            continue
        toward = math.atan2(H / 2 - cy, -cx)
        d = (math.atan2(dy, dx) - toward + math.pi) % (2 * math.pi) - math.pi
        fan = math.exp(-(d / 0.75) ** 2)
        radial = smoothstep(r, 4.0, 14.0) * math.exp(-r / 34.0)
        total += math.cos(d * 7.0 + 0.5 * math.sin(r / 6.0)) * fan * radial
    return total


CAGE_LIMIT = 2.6


def lump(bm):
    from mathutils import noise
    bm.normal_update()
    x0, x1, y0, y1 = PATCH
    for v in bm.verts:
        gx, gy, gz = v.co.x / MM, v.co.z / MM, -v.co.y / MM
        n = v.normal
        front = min(1.0, max(0.0, (n.y - 0.15) / 0.6))
        seam = smoothstep(abs(gz - ZC), 5.0, 13.0)
        gap = math.hypot(max(x0 - gx, 0.0, gx - x1), max(y0 - gy, 0.0, gy - y1))
        flat = smoothstep(gap, 2.0, 9.0)
        swell = noise.noise(Vector((v.co.x, v.co.y, v.co.z)) * (1.0 / 0.018)) * 2.6 * smoothstep(n.y, -0.8, 0.0)
        belly = 1.6 * math.exp(-(((gx + 8.0) / 30.0) ** 2 + ((gy - 42.0) / 26.0) ** 2))
        amount = (swell + front * (pucker(gx, gy) * 4.0 + belly)) * seam * flat
        v.co += n * (CAGE_LIMIT * math.tanh(amount / CAGE_LIMIT) * MM)


def body(res, m):
    ys, n = body_ys(res), RES[res]["ring"]
    bm = bmesh.new()
    rings = [[bm.verts.new(V(p)) for p in ring_pts(y, n)] for y in ys]
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    for ring, y in ((rings[0], ys[0]), (rings[-1], ys[-1])):
        c = bm.verts.new(V(Vector((0, y, ZC))))
        for i in range(n):
            bm.faces.new((ring[i], ring[(i + 1) % n], c))
    if res == "high":
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        lump(bm)
    return [finish_closed(bm, "body", m["fabric"] if m else None)]


CLOSED_LOW = [(-7, -0.8), (-5.6, BAND_OUT), (5.6, BAND_OUT), (7, -0.8)]
CLOSED_HIGH = [(-7, -0.8), (-6.7, 0.7), (-6.1, 1.5), (-5.3, BAND_OUT), (5.3, BAND_OUT), (6.1, 1.5),
               (6.7, 0.7), (7, -0.8)]
FLAP_L = [(-7, -0.8), (-5.6, BAND_OUT), (-3.0, BAND_OUT), (-2.6, 0.2)]
FLAP_R = [(2.6, 0.2), (3.0, BAND_OUT), (5.6, BAND_OUT), (7, -0.8)]

CORNER_S = [48.0, 202.0, 298.0, 452.0]


def tape_width(s):
    near = max(math.exp(-(((s - c + PERIM / 2) % PERIM - PERIM / 2) / 15.0) ** 2) for c in CORNER_S)
    return 0.82 + 0.30 * near + 0.05 * math.sin(2 * math.pi * s / 71.0)


def tape_height(s):
    return 1.0 + 0.14 * math.sin(2 * math.pi * s / 47.0 + 1.0)


def tape_wander(s):
    return 0.35 * math.sin(2 * math.pi * s / 63.0 + 2.0)


def tape_at(s, dz=0.0, out=0.0):
    s %= PERIM
    p, t, n = seam_point(s, out * tape_height(s) if out > 0 else out,
                         dz * tape_width(s) + tape_wander(s))
    return p, t, n


def sweep(name, s0, s1, profile, mat, res):
    bm = bmesh.new()
    cols = []
    for s in s_samples(s0, s1, res):
        cols.append([bm.verts.new(V(tape_at(s, dz, out)[0])) for dz, out in profile])
    for c0, c1 in zip(cols, cols[1:]):
        for k in range(len(profile) - 1):
            bm.faces.new((c0[k], c0[k + 1], c1[k + 1], c1[k]))
    return kc._link(name, bm, mat)


def zip_tape(res, m):
    closed = CLOSED_HIGH if res == "high" else CLOSED_LOW
    mat = m["tape"] if m else None
    parts = [sweep("tape", G1, G0 + PERIM, closed, mat, res),
             sweep("flap_l", G0 + 0.4, G1 - 0.4, FLAP_L, mat, res),
             sweep("flap_r", G0 + 0.4, G1 - 0.4, FLAP_R, mat, res)]
    if res == "high":
        parts.append(sweep("hi_interior", G0, G1, [(-3.2, 0.25), (3.2, 0.25)], m["dark"], res))
    return parts


def teeth_ranges():
    return [(SLIDER_B + SLIDER_LEN / 2, TEETH_END), (303.0, PERIM + SLIDER_A - SLIDER_LEN / 2)]


TEETH_END = 207.0


def teeth(m):
    bm = bmesh.new()
    pitch = 2.8
    for s0, s1 in teeth_ranges():
        flip, s = 1, s0 + pitch / 2
        while s < s1:
            p, t, n = tape_at(s, 1.35 * flip, BAND_OUT + 0.45)
            add_box(bm, p, t, n, Vector((0, 0, 1)), 2.2, 1.3, 2.8)
            s += pitch
            flip = -flip
    p, t, n = tape_at(TEETH_END + 2.0, 0.0, BAND_OUT + 0.7)
    add_box(bm, p, t, n, Vector((0, 0, 1)), 3.2, 2.2, 6.0)
    return finish_closed(bm, "hi_teeth", m["teeth"])


def slider_frame(s):
    p, t, n = tape_at(s, 0.0, 0.0)
    return p, t, n, Vector((0, 0, 1))


def loft_box(bm, c, t, n, z, sizes_a, sizes_b, length):
    verts = []
    for sign, (sz, sn) in ((-1, sizes_a), (1, sizes_b)):
        for dz in (-1, 1):
            for dn in (-1, 1):
                verts.append(bm.verts.new(V(c + t * (sign * length / 2) + z * (dz * sz / 2) + n * (dn * sn / 2))))
    for quad in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([verts[i] for i in quad])


def sliders(res, m):
    parts = []
    for tag, s, direction in (("a", SLIDER_A, -1), ("b", SLIDER_B, 1)):
        p, t, n, z = slider_frame(s)
        t = t * direction
        bm = bmesh.new()
        loft_box(bm, p + n * 2.1, t, n, z, (8.2, 6.8), (5.4, 5.6), SLIDER_LEN)
        parts.append(finish_closed(bm, "slider_" + tag, m["slider"] if m else None))
        centre = p + n * RING_H + t * (SLIDER_LEN / 2 + RING_R - 0.7)
        steps = RES[res]["lug"]
        pts = [centre + (t * math.cos(2 * math.pi * k / steps) + n * math.sin(2 * math.pi * k / steps)) * RING_R
               for k in range(steps)]
        parts.append(tube("ring_" + tag, pts, RING_TUBE, 5 if res == "low" else 8,
                          m["slider"] if m else None, closed=True))
    return parts


RING_R, RING_TUBE, RING_H = 2.2, 0.7, 3.5
CORD_R = 1.25


def pull_cord(tag, s_tab, direction, res, m):
    steps = RES[res]["cord"]
    length, width = 34.0, 4.6
    pts = []
    for k in range(steps):
        tau = 2 * math.pi * k / steps
        u = length * (1 - math.cos(tau)) / 2
        w = width * math.sin(tau) * (0.3 + 0.7 * u / length)
        p, t, n = tape_at(s_tab + direction * u, w, 0.0)
        pts.append(p + n * RING_H)
    parts = [tube("cord_" + tag, pts, CORD_R, 5 if res == "low" else 8, m["cord"] if m else None,
                  closed=True)]
    p, t, n = tape_at(s_tab + direction * length, 0.0, 0.0)
    segs, rings = RES[res]["cap"]
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=2.3 * MM,
                              matrix=Matrix.Translation(V(p + n * RING_H)))
    parts.append(kc._link("knot_" + tag, bm, m["cord"] if m else None))
    return parts


PATCH = (-34.0, 34.0, 56.0, 106.0)
PATCH_TOP, SYMBOL_TOP = 1.6, 2.7
CENTRE = (0.0, 81.0)


def prism_front(name, loops, h0, h1, mat, drop_bottom=True):
    bm = bmesh.new()

    def make(poly, h):
        return [bm.verts.new(V(front_frame(x, y, h)[0])) for x, y in poly]

    tops = [make(p, h1) for p in loops]
    bots = [make(p, h0) for p in loops]
    if len(loops) == 1:
        bm.faces.new(tops[0])
        bottom = [bm.faces.new(bots[0])]
    else:
        n = len(loops[0])
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((tops[0][i], tops[0][j], tops[1][j], tops[1][i]))
        bottom = [bm.faces.new((bots[0][i], bots[0][(i + 1) % n], bots[1][(i + 1) % n], bots[1][i]))
                  for i in range(n)]
    for ring_top, ring_bot in zip(tops, bots):
        n = len(ring_top)
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((ring_top[i], ring_top[j], ring_bot[j], ring_bot[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if drop_bottom:
        bmesh.ops.delete(bm, geom=bottom, context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def patch(res, m, rect=PATCH, name="patch"):
    x0, x1, y0, y1 = rect
    nx, ny = RES[res]["grid"]
    bm = bmesh.new()
    g = [[bm.verts.new(V(front_frame(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, PATCH_TOP)[0]))
          for j in range(ny + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]))
    edge = ([(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)]
            + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)])
    bots = [bm.verts.new(V(front_frame(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny, -1.0)[0]))
            for i, j in edge]
    for k, (i, j) in enumerate(edge):
        i2, j2 = edge[(k + 1) % len(edge)]
        bm.faces.new((g[i][j], g[i2][j2], bots[(k + 1) % len(edge)], bots[k]))
    bottom = bm.faces.new(bots)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.delete(bm, geom=[bottom], context="FACES")
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return kc._link(name, bm, m["loop"] if m else None)


BOLT = [(-3, 15), (8, 15), (2, 3), (8, 3), (-6, -15), (-1, -2), (-7, -2)]


def symbol(res, m):
    n = RES[res]["ring_sym"]
    cx, cy = CENTRE
    outer = [(cx + 19.5 * math.cos(2 * math.pi * i / n), cy + 19.5 * math.sin(2 * math.pi * i / n))
             for i in range(n)]
    inner = [(cx + 16.5 * math.cos(2 * math.pi * i / n), cy + 16.5 * math.sin(2 * math.pi * i / n))
             for i in range(n)]
    bolt = [(cx + x * 0.92, cy + y * 0.92) for x, y in BOLT]
    mat = m["symbol"] if m else None
    parts = [prism_front("ring", [outer, inner], PATCH_TOP - 0.3, SYMBOL_TOP, mat),
             prism_front("bolt", [bolt], PATCH_TOP - 0.3, SYMBOL_TOP, mat)]
    return parts


ROW_Y = [23.0, 61.0, 99.0, 137.0]
ROW_H, ROW_HALF = 25.0, 43.0
WEB_Z = (-7.0, -2.4)
STRAP_Z = (-5.4, -1.2)
STRAP_X, STRAP_W, STRAP_Y = 30.0, 16.0, (40.0, 153.0)
SNAP_Y, SNAP_TIP = 49.0, -0.1
LOOPS = [(-ROW_HALF, -17.0), (-13.8, 13.8), (17.0, ROW_HALF)]


def webbing(res, m):
    parts = []
    mat = m["webbing"] if m else None
    strap_mat = m["strap"] if m else None
    zc, zt = (WEB_Z[0] + WEB_Z[1]) / 2, WEB_Z[1] - WEB_Z[0]
    for r, y in enumerate(ROW_Y):
        spans = LOOPS if res == "high" else [(-ROW_HALF, ROW_HALF)]
        for k, (xa, xb) in enumerate(spans):
            parts.append(kc.box("web_%d_%d" % (r, k), ((xb - xa) * MM, ROW_H * MM, zt * MM),
                                ((xa + xb) / 2 * MM, y * MM, zc * MM), mat))
    for sgn, tag in ((-1, "l"), (1, "r")):
        y0, y1 = STRAP_Y
        sz = STRAP_Z[1] - STRAP_Z[0]
        parts.append(kc.box("strap_" + tag, (STRAP_W * MM, (y1 - y0) * MM, sz * MM),
                            (sgn * STRAP_X * MM, (y0 + y1) / 2 * MM, (STRAP_Z[0] + STRAP_Z[1]) / 2 * MM),
                            strap_mat))
        parts.append(tube("snap_" + tag, [Vector((sgn * STRAP_X, SNAP_Y, -1.9)),
                                           Vector((sgn * STRAP_X, SNAP_Y, SNAP_TIP))], 5.2,
                          RES[res]["cyl"], m["steel"] if m else None, caps="far"))
    return parts


COIL_R, COIL_TURNS, COIL_PITCH = 5.5, 5.5, 4.0
COIL_END_Y = 127.5
CABLE_R = 1.8
PLUG_F, PLUG_Y = 14.0, 92.0
PLUG_THICK, PLUG_WIDE = 6.0, 11.5


def front_surface(y, f):
    a, b = half_w(y, 1), depth_front(y)
    f = min(f, b * 0.98)
    x = a * (1 - (f / b) ** N_FRONT) ** (1 / N_FRONT)
    return front_frame(x, y)


def tail_path(res):
    steps = 9 if res == "low" else 24
    pts = []
    for i in range(steps + 1):
        t = i / steps
        y = COIL_END_Y - (COIL_END_Y - PLUG_Y) * t
        f = PLUG_F * (1 - (1 - min(t / 0.75, 1.0)) ** 2)
        p, n = front_surface(y, f)
        tape_need = 3.5 * (1 - smoothstep(f, 4.0, 8.0))
        h = max(PLUG_THICK / 2 - 0.4, CABLE_R + tape_need)
        pts.append(p + n * h)
    return pts


def cable(res, m):
    per = RES[res]["turn"]
    n = int(per * COIL_TURNS)
    xa = half_w(COIL_END_Y + COIL_TURNS * COIL_PITCH / 2, 1) - 0.5
    pts = []
    for i in range(n + 1):
        t = i / n
        a = 2 * math.pi * COIL_TURNS * (1 - t)
        pts.append(Vector((xa + COIL_R * math.cos(a),
                           COIL_END_Y + COIL_TURNS * COIL_PITCH * (1 - t),
                           ZC + COIL_R * math.sin(a))))
    tail = tail_path(res)
    path = pts + tail[1:]
    sides = RES[res]["tube"]
    parts = [tube("cable", path, CABLE_R, sides, m["cable"] if m else None, caps="far")]

    tip = path[-1]
    y_mid = PLUG_Y - 16.0
    p, nrm = front_surface(y_mid, PLUG_F)
    t = (front_surface(y_mid - 1.0, PLUG_F)[0] - front_surface(y_mid + 1.0, PLUG_F)[0])
    t = (t - nrm * t.dot(nrm)).normalized()
    w = nrm.cross(t).normalized()
    axis0 = tip
    parts.append(tube("relief", [axis0 - t * 1.0, axis0 + t * 6.0], [2.2, 3.0], sides,
                      m["rubber"] if m else None, caps=False))
    bm = bmesh.new()
    add_box(bm, axis0 + t * 13.0, w, nrm, t, PLUG_WIDE, PLUG_THICK, 14.0)
    parts.append(finish_closed(bm, "plug_body", m["rubber"] if m else None))
    bm = bmesh.new()
    add_box(bm, axis0 + t * 25.5, w, nrm, t, 12.0, 4.4, 14.0)
    parts.append(finish_closed(bm, "plug_shell", m["steel"] if m else None))
    return parts


def antenna(res, m):
    sides = RES[res]["tube"]
    axis = Vector((0.2, 1.0, -0.06)).normalized()
    base = Vector((35.0, H - 3.5, ZC))
    side = [(0.0, 4.7), (5.0, 4.7)]
    parts = [tube("sma_nut", [base + axis * d for d, _ in side], [r for _, r in side], 6,
                  m["steel"] if m else None)]
    rub = [(2.5, 3.4), (13.0, 3.2), (19.0, 2.9), (22.0, 2.5), (23.6, 1.7)]
    parts.append(tube("antenna", [base + axis * d for d, _ in rub], [r for _, r in rub],
                      max(sides, 6), m["rubber"] if m else None, caps="far"))
    return parts


def resample(dense, pitch, closed):
    pts = [p for p, _ in dense]
    lens = [0.0]
    count = len(pts) + (1 if closed else 0)
    for i in range(1, count):
        lens.append(lens[-1] + (pts[i % len(pts)] - pts[i - 1]).length)
    out, s, i = [], pitch / 2, 0
    while s < lens[-1]:
        while lens[i + 1] < s:
            i += 1
        f = (s - lens[i]) / max(lens[i + 1] - lens[i], 1e-9)
        a, b = pts[i], pts[(i + 1) % len(pts)]
        na, nb = dense[i][1], dense[(i + 1) % len(pts)][1]
        out.append((a.lerp(b, f), (b - a).normalized(), na.lerp(nb, f).normalized()))
        s += pitch
    return out


def rrect(x0, x1, y0, y1, r, step=0.6):
    pts = []
    corners = [((x1 - r, y0 + r), -90), ((x1 - r, y1 - r), 0), ((x0 + r, y1 - r), 90),
               ((x0 + r, y0 + r), 180)]
    for (cx, cy), a0 in corners:
        k = max(2, int(math.pi * r / 2 / step))
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def stitch_row(bm, samples, length=2.6, width=0.8, height=0.55, bvh=None):
    for p, t, n in samples:
        if bvh is not None:
            hit, hn, _, _ = bvh.ray_cast(p + n * 12.0, -n, 30.0)
            if hit is not None:
                p, n = hit, hn if hn.dot(n) > 0 else -hn
        ex = (t - n * t.dot(n)).normalized()
        add_box(bm, p + n * (height / 2 + 0.3), ex, n, ex.cross(n), length, height, width)


def body_bvh():
    from mathutils.bvhtree import BVHTree
    obj = body("high", None)[0]
    verts = [Vector((v.co.x / MM, v.co.z / MM, -v.co.y / MM)) for v in obj.data.vertices]
    tris = []
    for poly in obj.data.polygons:
        q = tuple(poly.vertices)
        tris += [q] if len(q) == 3 else [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    tree = BVHTree.FromPolygons(verts, tris)
    bpy.data.objects.remove(obj)
    return tree


def stitching(m):
    bm = bmesh.new()
    for sgn in (-1, 1):
        dense = []
        s = 0.0
        while s < PERIM:
            p, t, n = tape_at(s, sgn * 4.3, BAND_OUT)
            dense.append((p, n))
            s += 0.8
        stitch_row(bm, resample(dense, 3.6, True))
    dense = []
    for x, y in rrect(-41.0, 41.0, 12.0, 148.0, 12.0):
        p, n = front_frame(x, y, 0.0)
        dense.append((p, n))
    stitch_row(bm, resample(dense, 3.6, True), bvh=body_bvh())
    x0, x1, y0, y1 = PATCH
    dense = [(front_frame(x, y, PATCH_TOP)[0], front_frame(x, y, PATCH_TOP)[1])
             for x, y in rrect(x0 + 3, x1 - 3, y0 + 3, y1 - 3, 4.0)]
    stitch_row(bm, resample(dense, 3.3, True), 2.4, 0.75, 0.5)
    back, up = Vector((0, 0, 1)), Vector((0, 1, 0))
    for y in ROW_Y:
        for gx in (-15.4, 15.4):
            for k in range(8):
                add_box(bm, Vector((gx, y - ROW_H / 2 + 1.6 + k * 3.1, BACK_Z + 0.2)),
                        Vector((1, 0, 0)), back, up, 3.4, 0.9, 0.8)
    for sgn in (-1, 1):
        for y in (146.0, 139.0):
            for k in range(4):
                add_box(bm, Vector((sgn * STRAP_X - 5.5 + k * 3.7, y, STRAP_Z[1] - 0.1)),
                        Vector((1, 0, 0)), back, up, 2.8, 0.6, 0.8)
    return finish_closed(bm, "hi_stitching", m["thread"])


def smooth(obj, degrees=40.0):
    kc.smooth_by_angle(obj, degrees)
    return obj


def parts_for(res, m):
    parts = body(res, m) + zip_tape(res, m) + sliders(res, m)
    reach = SLIDER_LEN / 2 + RING_R - 0.7
    parts += pull_cord("a", SLIDER_A - reach, -1, res, m)
    parts += pull_cord("b", SLIDER_B + reach, 1, res, m)
    parts += [patch(res, m)] + symbol(res, m) + webbing(res, m) + cable(res, m) + antenna(res, m)
    return [slumped(o) for o in parts]


def build_high(m):
    high = parts_for("high", m)
    high += [slumped(teeth(m)), slumped(stitching(m))]
    for obj in high:
        obj.name = obj.name if obj.name.startswith("hi_") else "hi_" + obj.name
        smooth(obj, 45.0)
        if obj.name.startswith(("hi_web", "hi_strap", "hi_slider", "hi_snap", "hi_plug")):
            kc.bevel(obj, 0.0007, segments=2, angle=35)
    return high


def triangulate(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.to_mesh(obj.data)
    bm.free()


def build_low():
    parts = parts_for("low", None)
    for obj in parts:
        obj.data.materials.clear()
    print("pouch: low parts (tris): " + ", ".join(
        "%s %d" % (o.name, sum(max(len(p.vertices) - 2, 1) for p in o.data.polygons)) for o in parts))
    if os.environ.get("POUCH_PART_QA"):
        for line in kc.qa(parts)["errors"] + kc.qa(parts)["warnings"]:
            print("pouch: PART QA %s" % line)
    low = kc.join(parts, NAME + "_low")
    triangulate(low)
    kc.smooth_by_angle(low, 35.0)
    return low


def add_rear_views():
    kc.VIEWS["back"] = ((0, 0, -1), (0, 1, 0))
    kc.VIEWS["backq"] = ((0.62, -0.35, -0.7), (0, 1, 0))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    parser.add_argument("--qa", action="store_true", help="run the QA on the unbaked low mesh and stop")
    args = parser.parse_args(argv)

    add_rear_views()
    kc.reset_scene()
    m = materials()
    high = build_high(m)
    low = build_low()

    kc.socket("socket.attach", (0.0, 80.0 * MM, WEB_Z[1] * MM), low, turn=(0.0, 0.0, 180.0))
    low["kit_kind"] = "pouch"

    print("pouch: low %d tris, high %d tris, %s mm (x/y/z)" % (
        kc.tris([low]), kc.tris(high), kc.dimensions_mm([low])))
    if args.qa:
        result = kc.qa([low])
        for line in result["errors"] + result["warnings"]:
            print("pouch: QA %s" % line)
        return
    kc.render_iteration(NAME, args.tag, high)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low])
    if not args.bake:
        return

    kc.bake_high_to_low(low, high, NAME, size=1024, extrusion=0.003, max_ray_distance=0.006)
    result = kc.qa([low])
    print("pouch: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("pouch: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("pouch: QA warning %s" % line)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
    kc.export_glb(NAME, [low])
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [low])
    print("pouch: low %d tris, %s mm" % (kc.tris([low]), kc.dimensions_mm([low])))


main()
