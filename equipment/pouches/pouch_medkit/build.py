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

NAME = "pouch_medkit"
MM = 0.001


PLAT_HW, PLAT_H, PLAT_T, PLAT_CORNER = 0.098, 0.158, 0.0035, 0.006
ROW_H, ROW_PITCH, ROW_TOP_GAP = 0.025, 0.0381, 0.0045
CELL, LOOP_LEN = 0.0381, 0.0310

HX, HY = 0.0845, 0.0620
CY = 0.0695
W0, W1 = 0.0015, 0.0715
CW, HW = (W0 + W1) / 2, (W1 - W0) / 2
CORNER = 0.012
BACK_R = 0.003
ARCS = 12
B_FRONT, B_SIDE, B_TOP = 0.0065, 0.0035, 0.0035
SEAM = 0.036
PINCH, PINCH_SIGMA = 0.0022, 0.0035

ZIP_HALF = 0.0045
ZIP_TOP = HY - CORNER
PANEL_C = (0.0, 0.0695)
PANEL_HALF = (0.050, 0.035)
PATCH_HALF = (0.042, 0.027)
FIELD_TOP, PATCH_TOP = 0.0019, 0.0033
STITCH_HALF = (0.0635, 0.0425)
HANDLE_W = 0.0415


def P(x, y, w):
    return kc.game(x, y, -w)


def lines(h, radius, arcs, interior):
    ds = sorted(radius * (1 - math.tan(math.pi / 2 * j / arcs)) for j in range(arcs // 2 + 1))
    lo = [-h + d for d in ds]
    hi = [h - d for d in reversed(ds)]
    mid = [(-h + radius) + (2 * (h - radius)) * k / (interior + 1) for k in range(1, interior + 1)]
    return lo + mid + hi


LOW_DEPTHS = [0.0200, 0.0300, 0.0340, 0.0360, 0.0380, 0.0420, 0.0500]
LOW_INTERIOR = (3, 3)


def grid_lines(hi):
    arcs = 16 if hi else ARCS
    ix, iy = (26, 24) if hi else LOW_INTERIOR
    return lines(HX, CORNER, arcs, ix), lines(HY, CORNER, arcs, iy), arcs


def depth_lines(arcs, back_arcs, mids):
    back = sorted(BACK_R * (1 - math.tan(math.pi / 2 * j / back_arcs)) for j in range(back_arcs // 2 + 1))
    front = sorted(CORNER * (1 - math.tan(math.pi / 2 * j / arcs)) for j in range(arcs // 2 + 1))
    lo = [-HW + d for d in back]
    hi = [HW - d for d in reversed(front)]
    inner = [m - CW for m in mids if lo[-1] + 0.0004 < m - CW < hi[0] - 0.0004]
    return lo + sorted(inner) + hi


def half_pillow(w):
    if w <= SEAM:
        t = (w - (W0 + SEAM) / 2) / ((SEAM - W0) / 2)
    else:
        t = (w - (SEAM + W1) / 2) / ((W1 - SEAM) / 2)
    return max(0.0, 1.0 - t * t)


def rounded(x, y, w):
    rw = BACK_R if w < 0 else CORNER
    cx = max(-(HX - CORNER), min(HX - CORNER, x))
    cy = max(-(HY - CORNER), min(HY - CORNER, y))
    cw = max(-(HW - BACK_R), min(HW - CORNER, w))
    d = Vector((x - cx, y - cy, (w - cw) * CORNER / rw))
    n = d.normalized() if d.length > 1e-9 else Vector((0, 0, 1))
    return Vector((cx, cy, cw)) + Vector((n.x * CORNER, n.y * CORNER, n.z * rw)), n


def surface(x, y, w, wrinkle=0.0):
    p, n = rounded(x, y, w)
    sx, sy = max(-1.0, min(1.0, p.x / HX)), max(-1.0, min(1.0, p.y / HY))
    wa = CW + p.z
    bulge = (B_FRONT * (1 - sx * sx) * (1 - sy * sy) * max(n.z, 0.0) ** 3
             + B_SIDE * (1 - sy * sy) * half_pillow(wa) * abs(n.x) ** 3
             + B_TOP * (1 - sx * sx) * half_pillow(wa) * abs(n.y) ** 3)
    if wrinkle:
        bulge += wrinkle * (math.sin(52 * p.x + 3.0 * math.sin(31 * p.y)) * math.cos(47 * p.y + 38 * wa)
                            + 0.6 * math.sin(23 * p.x + 29 * p.y + 61 * wa))
    p = p + n * bulge
    pinch = PINCH * math.exp(-((wa - SEAM) / PINCH_SIGMA) ** 2)
    p = p - Vector((n.x, n.y, 0.0)) * pinch
    return Vector((p.x, CY + p.y, CW + p.z)), n


def front_point(x, y, off=0.0):
    f = lambda a, b: surface(a, b - CY, HW)[0]
    e = 0.0005
    dx = f(x + e, y) - f(x - e, y)
    dy = f(x, y + e) - f(x, y - e)
    n = dx.cross(dy).normalized()
    return f(x, y) + n * off


def pouch_body(name, detail, mat=None):
    hi = detail == "high"
    xs, ys, arcs = grid_lines(hi)
    if hi:
        mids = [0.0155 + (0.0635 - 0.0155) * k / 34 for k in range(35)]
        mids += [SEAM + o * MM for o in (-8, -6, -4.5, -3, -2, -1, 0, 1, 2, 3, 4.5, 6, 8)]
    else:
        mids = LOW_DEPTHS
    ws = depth_lines(arcs, 6 if hi else 4, mids)
    wrinkle = 0.0004 if hi else 0.0
    bm = bmesh.new()
    cache = {}

    def vert(i, j, k):
        key = (i, j, k)
        if key not in cache:
            p, _ = surface(xs[i], ys[j], ws[k], wrinkle)
            cache[key] = bm.verts.new(P(p.x, p.y, p.z))
        return cache[key]

    ni, nj, nk = len(xs) - 1, len(ys) - 1, len(ws) - 1
    back = []
    for i in range(ni):
        for j in range(nj):
            bm.faces.new((vert(i, j, nk), vert(i + 1, j, nk), vert(i + 1, j + 1, nk), vert(i, j + 1, nk)))
            back.append(bm.faces.new((vert(i, j, 0), vert(i + 1, j, 0), vert(i + 1, j + 1, 0), vert(i, j + 1, 0))))
    for j in range(nj):
        for k in range(nk):
            for i in (0, ni):
                bm.faces.new((vert(i, j, k), vert(i, j + 1, k), vert(i, j + 1, k + 1), vert(i, j, k + 1)))
    for i in range(ni):
        for k in range(nk):
            for j in (0, nj):
                bm.faces.new((vert(i, j, k), vert(i + 1, j, k), vert(i + 1, j, k + 1), vert(i, j, k + 1)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if not hi:
        bmesh.ops.delete(bm, geom=[f for f in back if f.is_valid], context="FACES")
    obj = kc._link(name, bm, mat)
    if hi:
        smooth(obj)
    return obj


def smooth(obj):
    obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
    obj.data.update()
    return obj


def slab(name, top, bottom, mats=(), row_mat=None, keep_bottom=False, keep_ends=True):
    n, m = len(top), len(top[0])
    bm = bmesh.new()
    T = [[bm.verts.new(P(*p)) for p in row] for row in top]
    B = [[bm.verts.new(P(*p)) for p in row] for row in bottom]
    drop = []

    def quad(a, b, c, d, i, bucket=None):
        f = bm.faces.new((a, b, c, d))
        f.material_index = row_mat(min(i, n - 2)) if row_mat else 0
        if bucket is not None:
            bucket.append(f)

    for i in range(n - 1):
        for j in range(m - 1):
            quad(T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1], i)
            quad(B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j], i, None if keep_bottom else drop)
        for j in (0, m - 1):
            quad(T[i][j], B[i][j], B[i + 1][j], T[i + 1][j], i)
    for i in (0, n - 1):
        for j in range(m - 1):
            quad(T[i][j], T[i][j + 1], B[i][j + 1], B[i][j], i, None if keep_ends else drop)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.delete(bm, geom=[f for f in drop if f.is_valid], context="FACES")
    obj = kc._link(name, bm)
    for mat in mats:
        obj.data.materials.append(mat)
    return obj


def grid(x0, x1, y0, y1, nx, ny, fn):
    return [[fn(x0 + (x1 - x0) * i / nx, y0 + (y1 - y0) * j / ny) for j in range(ny + 1)]
            for i in range(nx + 1)]


def front_slab(name, centre, half, nx, ny, off_top, off_bottom, mat, keep_bottom=False):
    cx, cy = centre
    top = grid(cx - half[0], cx + half[0], cy - half[1], cy + half[1], nx, ny,
               lambda x, y: tuple(front_point(x, y, off_top)))
    bottom = grid(cx - half[0], cx + half[0], cy - half[1], cy + half[1], nx, ny,
                  lambda x, y: tuple(front_point(x, y, off_bottom)))
    return slab(name, top, bottom, [mat], keep_bottom=keep_bottom)


def front_patch(name, centre, half, radius, edge, top, mat, hi, shrink=(0.5,), extras=(3, 2)):
    cx, cy = centre
    segs = 4 if hi else 2
    rings = []
    for inset, offset in edge:
        hw, hh = half[0] - inset, half[1] - inset
        outline = rounded_outline(hw, 2 * hh, max(radius - inset, 0.0006), segs)
        ring = []
        for i, (x, y) in enumerate(outline):
            ring.append((cx + x, cy + y - hh, offset))
            if i % (segs + 1) == segs:
                nx, ny = outline[(i + 1) % len(outline)]
                count = extras[i // (segs + 1) % 2]
                for k in range(1, count + 1):
                    t = k / (count + 1)
                    ring.append((cx + x + (nx - x) * t, cy + y + (ny - y) * t - hh, offset))
        rings.append(ring)
    last = rings[-1]
    fractions = (0.78, 0.55, 0.32, 0.12) if hi else shrink
    for f in fractions:
        rings.append([(cx + (x - cx) * f, cy + (y - cy) * f, top) for x, y, _ in last])
    bm = bmesh.new()
    verts = [[bm.verts.new(P(*front_point(x, y, off))) for x, y, off in ring] for ring in rings]
    middle = bm.verts.new(P(*front_point(cx, cy, top)))
    n = len(rings[0])
    faces = []
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((verts[r][i], verts[r][j], verts[r + 1][j], verts[r + 1][i])))
    for i in range(n):
        faces.append(bm.faces.new((verts[-1][i], verts[-1][(i + 1) % n], middle)))
    bm.normal_update()
    if sum(f.normal.y * f.calc_area() for f in faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    obj = kc._link(name, bm, mat)
    if hi:
        kc.smooth_by_angle(obj, 45)
    return obj


def prism(name, profile, y0, y1, mat=None, keep_bottom=False):
    bm = bmesh.new()
    a = [bm.verts.new(P(x, y0, w)) for x, w in profile]
    b = [bm.verts.new(P(x, y1, w)) for x, w in profile]
    n = len(profile)
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    bottom = None
    for i in range(n):
        f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
        if i == n - 1:
            bottom = f
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if not keep_bottom:
        bmesh.ops.delete(bm, geom=[bottom], context="FACES")
    return kc._link(name, bm, mat)


def tilted_box(name, size, centre, turn_deg, mat=None, drop_facing=None):
    bm = bmesh.new()
    scale = Matrix.Diagonal((size[0], size[2], size[1], 1.0))
    spin = Matrix.Rotation(math.radians(turn_deg), 4, kc.game(0, 0, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(kc.game(*centre)) @ spin @ scale,
                          calc_uvs=True)
    if drop_facing is not None:
        want = kc.game(*drop_facing).normalized()
        face = max(bm.faces, key=lambda f: f.normal.dot(want))
        bmesh.ops.delete(bm, geom=[face], context="FACES")
    return kc._link(name, bm, mat)


def rounded_outline(hw, h, radius, segs):
    pts = []
    for cx, cy, a0 in ((hw - radius, h - radius, 0), (-hw + radius, h - radius, 90),
                       (-hw + radius, radius, 180), (hw - radius, radius, 270)):
        for k in range(segs + 1):
            a = math.radians(a0 + 90 * k / segs)
            pts.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
    return pts


def platform(name, detail, mat=None):
    hi = detail == "high"
    pts = rounded_outline(PLAT_HW, PLAT_H, PLAT_CORNER, 6 if hi else 3)
    bm = bmesh.new()
    back = [bm.verts.new(P(x, y, 0.0)) for x, y in pts]
    front = [bm.verts.new(P(x, y, PLAT_T)) for x, y in pts]
    n = len(pts)
    for ring, flip in ((back, True), (front, False)):
        centre = bm.verts.new(P(0.0, PLAT_H / 2, 0.0 if flip else PLAT_T))
        for i in range(n):
            bm.faces.new((centre, ring[(i + 1) % n], ring[i]) if flip else (centre, ring[i], ring[(i + 1) % n]))
    for i in range(n):
        bm.faces.new((back[i], back[(i + 1) % n], front[(i + 1) % n], front[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = kc._link(name, bm, mat)
    if hi:
        kc.bevel(obj, 0.0006, segments=2, angle=40)
        kc.smooth_by_angle(obj, 40)
    return obj


def row_centres():
    top = PLAT_H - ROW_TOP_GAP
    return [top - ROW_H / 2 - k * ROW_PITCH for k in range(4)]


LIFT, STRAP_T = 0.0026, 0.0013
END_X = 0.0917
TAIL_X = 0.0968


def arch(name, x0, x1, yc, mat, hi, ramp=(0.0035, 0.0035)):
    t_in, floor = 0.0013, PLAT_T - 0.0004
    top = PLAT_T + LIFT
    outer = [(x0, floor), (x0 + ramp[0], top), (x1 - ramp[1], top), (x1, floor)]
    inner = [(x0 + t_in, floor), (x0 + ramp[0] + 0.0004, top - STRAP_T),
             (x1 - ramp[1] - 0.0004, top - STRAP_T), (x1 - t_in, floor)]
    bm = bmesh.new()
    rows = []
    for y in (yc - ROW_H / 2, yc + ROW_H / 2):
        o = [bm.verts.new(P(x, y, w)) for x, w in outer]
        i = [bm.verts.new(P(x, y, w)) for x, w in inner]
        rows.append((o, i))
    (o0, i0), (o1, i1) = rows
    feet = []
    for k in range(3):
        bm.faces.new((o0[k], o0[k + 1], i0[k + 1], i0[k]))
        bm.faces.new((o1[k], o1[k + 1], i1[k + 1], i1[k]))
        bm.faces.new((o0[k], o0[k + 1], o1[k + 1], o1[k]))
        bm.faces.new((i0[k], i0[k + 1], i1[k + 1], i1[k]))
    for k in (0, 3):
        feet.append(bm.faces.new((o0[k], i0[k], i1[k], o1[k])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if not hi:
        bmesh.ops.delete(bm, geom=feet, context="FACES")
    obj = kc._link(name, bm, mat)
    if hi:
        kc.bevel(obj, 0.0003, segments=2, angle=40)
        kc.smooth_by_angle(obj, 45)
    return obj


def pad(name, x0, x1, yc, mat, hi):
    floor, top = PLAT_T - 0.0004, PLAT_T + 0.0013
    obj = prism(name, [(x0, floor), (x0 + 0.0005, top), (x1 - 0.0005, top), (x1, floor)],
                yc - ROW_H / 2, yc + ROW_H / 2, mat)
    if hi:
        kc.smooth_by_angle(obj, 45)
    return obj


def webbing(detail, mat):
    hi = detail == "high"
    parts = []
    half = LOOP_LEN / 2
    for r, yc in enumerate(row_centres()):
        for side in (-1, 1):
            x_in, x_out, ramp = ((2 * CELL - half, END_X, 0.0035) if r == 0 else (0.0865, 0.0940, 0.0024))
            lo, hi_x = sorted((side * x_in, side * x_out))
            parts.append(arch("loop_%d_%d" % (r, side * 2), lo, hi_x, yc, mat, hi, ramp=(ramp, ramp)))
            lo, hi_x = sorted((side * x_out, side * TAIL_X))
            parts.append(pad("tail_%d_%d" % (r, side), lo, hi_x, yc, mat, hi))
        if r > 0:
            continue
        for k in range(-1, 2):
            xc = k * CELL
            parts.append(arch("loop_%d_%d" % (r, k), xc - half, xc + half, yc, mat, hi, ramp=(0.0035, 0.0035)))
        for k in range(-2, 2):
            xc = k * CELL + CELL / 2
            parts.append(pad("tack_%d_%d" % (r, k), xc - CELL / 2 + half,
                             xc + CELL / 2 - half, yc, mat, hi))
    return parts


def zip_tape(name, detail, mats):
    hi = detail == "high"
    xs, ys, arcs = grid_lines(hi)
    y_top = ZIP_TOP
    left = [(-HX, y) for y in reversed([v for v in ys if v <= y_top + 1e-9])]
    along = left + [(x, -HY) for x in xs[1:-1]] + [(HX, y) for y in ys if y <= y_top + 1e-9]
    flat_y = -(HY - CORNER)

    def section(point):
        x, y = point
        return 0 if abs(x) == HX and y >= flat_y - 1e-9 else 1

    offs = [(-ZIP_HALF + 2 * ZIP_HALF * j / (8 if hi else 2)) for j in range(9 if hi else 3)]
    top, bottom_grid = [], []
    for (x, y) in along:
        row_t, row_b = [], []
        for o in offs:
            p, n = surface(x, y, SEAM + o - CW)
            nominal, _ = surface_nominal(x, y, SEAM + o - CW)
            row_t.append(tuple(nominal + n * 0.0004))
            row_b.append(tuple(nominal - n * 0.0030))
        top.append(row_t)
        bottom_grid.append(row_b)
    return slab(name, top, bottom_grid, mats, row_mat=lambda i: min(section(along[i]), section(along[i + 1])))


def surface_nominal(x, y, w):
    p, n = rounded(x, y, w)
    return Vector((p.x, CY + p.y, CW + p.z)), n


def zip_pulls(detail, mat_slider, mat_tab):
    hi = detail == "high"
    parts = []
    slider_y = CY + ZIP_TOP - 0.0075
    swing = 5.0
    for side in (-1, 1):
        face, _ = surface_nominal(side * HX, slider_y - CY, SEAM - CW)
        x0 = side * (abs(face.x) + 0.0004)
        slider = tilted_box("slider_%d" % side, (0.0065, 0.0125, 0.0116),
                            (x0 + side * 0.0022, slider_y, -SEAM), 0.0, mat_slider,
                            drop_facing=None if hi else (-side, 0, 0))
        a = math.radians(swing)
        pivot = (x0 + side * 0.0030, slider_y - 0.0050)
        length = 0.0120
        direction = (side * math.sin(a), -math.cos(a))
        centre = (pivot[0] + direction[0] * (length / 2 - 0.0020), pivot[1] + direction[1] * (length / 2 - 0.0020))
        tab = tilted_box("tab_%d" % side, (0.0018, length, 0.0050), (centre[0], centre[1], -SEAM),
                         side * swing, mat_tab)
        major, minor = 0.0050, 0.0011
        reach = length - 0.0020 - 0.0015 + major + minor
        ring_c = (pivot[0] + direction[0] * reach, pivot[1] + direction[1] * reach, -SEAM)
        ring = kc.torus("cord_%d" % side, major, minor, centre=ring_c, axis="X",
                        major_segments=14 if hi else 10, minor_segments=6 if hi else 4, mat=mat_tab)
        tilt = Matrix.Translation(kc.game(*ring_c)) @ Matrix.Rotation(math.radians(side * swing), 4, kc.game(0, 0, 1)) \
            @ Matrix.Translation(-kc.game(*ring_c))
        ring.data.transform(tilt)
        parts += [slider, tab, ring]
        if hi:
            for p in (slider, tab):
                kc.bevel(p, 0.0004, segments=2, angle=40)
                kc.smooth_by_angle(p, 45)
            kc.smooth_by_angle(ring, 45)
    return parts


HANDLE_LEAN = 12.0
HANDLE_LEG_X = 0.0280
HANDLE_LEG = (0.1260, 0.1440)
HANDLE_ARCH = 0.0165
HANDLE_WIDTH, HANDLE_THICK = 0.0150, 0.0024


def handle(detail, mat):
    hi = detail == "high"
    leg_bottom, leg_top = HANDLE_LEG
    rx, ry = HANDLE_LEG_X, HANDLE_ARCH
    arc = 24 if hi else 12
    path = [(-rx, leg_bottom), (-rx, leg_top)]
    path += [(rx * math.cos(math.pi - math.pi * k / arc), leg_top + ry * math.sin(math.pi * k / arc))
             for k in range(1, arc)]
    path += [(rx, leg_top), (rx, leg_bottom)]
    peak = [0.0, 0.0] + [math.sin(math.pi * k / arc) for k in range(1, arc)] + [0.0, 0.0]
    lean = math.radians(HANDLE_LEAN)
    pivot_y, pivot_w = leg_bottom, HANDLE_W

    def place(x, y, w):
        dy, dw = y - pivot_y, w - pivot_w
        return (x, pivot_y + dy * math.cos(lean) - dw * math.sin(lean),
                pivot_w + dy * math.sin(lean) + dw * math.cos(lean))

    cols = 4 if hi else 2
    top, bottom = [], []
    for i, ((px, py), lift) in enumerate(zip(path, peak)):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        length = math.hypot(tx, ty)
        normal = Vector((-ty / length, tx / length, 0.0))
        across = Vector((0.0, 0.0, 1.0))
        twist = math.radians(24.0) * lift * (1.0 if px < 0 else -1.0) * min(1.0, lift * 1.6)
        n2 = normal * math.cos(twist) + across * math.sin(twist)
        e2 = across * math.cos(twist) - normal * math.sin(twist)
        half = HANDLE_WIDTH / 2 * (1.0 - 0.22 * lift)
        row_t, row_b = [], []
        for j in range(cols + 1):
            u = -1.0 + 2.0 * j / cols
            c = Vector((px, py, HANDLE_W)) + e2 * (u * half)
            row_t.append(place(*(c + n2 * HANDLE_THICK / 2)))
            row_b.append(place(*(c - n2 * HANDLE_THICK / 2)))
        top.append(row_t)
        bottom.append(row_b)
    strap = slab("handle", top, bottom, [mat], keep_bottom=True, keep_ends=False)
    if hi:
        kc.bevel(strap, 0.0004, segments=2, angle=40)
        kc.smooth_by_angle(strap, 45)
    return strap


def object_xyz(nt):
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
    return sep.outputs["X"], sep.outputs["Y"], sep.outputs["Z"]


def thin_line(nt, distance, half=0.00040, soft=0.00025):
    return kc._math(nt, "DIVIDE", kc._math(nt, "SUBTRACT", half, kc._math(nt, "ABSOLUTE", distance)),
                    soft, clamp=True)


def rr_sdf(nt, x, y, hx, hy, r):
    qx = kc._math(nt, "SUBTRACT", kc._math(nt, "ABSOLUTE", x), hx - r)
    qy = kc._math(nt, "SUBTRACT", kc._math(nt, "ABSOLUTE", y), hy - r)
    outside = nt.nodes.new("ShaderNodeVectorMath")
    outside.operation = "LENGTH"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(kc._math(nt, "MAXIMUM", qx, 0.0), comb.inputs["X"])
    nt.links.new(kc._math(nt, "MAXIMUM", qy, 0.0), comb.inputs["Y"])
    nt.links.new(comb.outputs["Vector"], outside.inputs[0])
    inside = kc._math(nt, "MINIMUM", kc._math(nt, "MAXIMUM", qx, qy), 0.0)
    return kc._math(nt, "SUBTRACT", kc._math(nt, "ADD", outside.outputs["Value"], inside), r)


def thread(nt, shader, mask, colour, height=0.0005):
    _, painted = kc._mix(nt, "RGBA", kc._math(nt, "MULTIPLY", mask, 0.85),
                         kc._current(shader, "Base Color"), colour)
    nt.links.new(painted, shader.inputs["Base Color"])
    return kc._math(nt, "MULTIPLY", mask, height)


def bump_height(nt, shader, height, distance=1.0):
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = distance
    nt.links.new(height, node.inputs["Height"])
    existing = kc._source(shader, "Normal")
    if existing:
        nt.links.new(existing, node.inputs["Normal"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])


def stitch_nodes(nt):
    x, depth, up = object_xyz(nt)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    nsep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], nsep.inputs["Vector"])
    front = kc._math(nt, "DIVIDE", kc._math(nt, "SUBTRACT", nsep.outputs["Y"], 0.80), 0.12, clamp=True)
    side = kc._math(nt, "SUBTRACT", 1.0, front)
    dash = kc._math(nt, "GREATER_THAN",
                    kc._math(nt, "SINE", kc._math(nt, "MULTIPLY",
                                                  kc._math(nt, "ADD", kc._math(nt, "ADD", x, depth), up),
                                                  2 * math.pi / 0.0036)), -0.15)
    sdf = rr_sdf(nt, x, kc._math(nt, "SUBTRACT", up, CY), STITCH_HALF[0], STITCH_HALF[1], 0.006)
    rect = kc._math(nt, "MULTIPLY", thin_line(nt, sdf), front)
    seam = kc._math(nt, "MAXIMUM", thin_line(nt, kc._math(nt, "SUBTRACT", depth, SEAM - 0.0075)),
                    thin_line(nt, kc._math(nt, "SUBTRACT", depth, SEAM + 0.0075)))
    return kc._math(nt, "MULTIPLY", kc._math(nt, "MAXIMUM", rect, kc._math(nt, "MULTIPLY", seam, side)), dash)


def noise_field(nt, scale, detail=1.0):
    coord = nt.nodes.new("ShaderNodeTexCoord")
    node = nt.nodes.new("ShaderNodeTexNoise")
    node.inputs["Scale"].default_value = scale
    node.inputs["Detail"].default_value = detail
    nt.links.new(coord.outputs["Object"], node.inputs["Vector"])
    return node.outputs["Fac"]


def fabric(mat, pitch=0.0028, depth=0.00025, stitched=False):
    nt, shader = mat.node_tree, kc._principled(mat)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs["Vector"])
    weights = []
    for out in sep.outputs:
        a = kc._math(nt, "ABSOLUTE", out)
        a2 = kc._math(nt, "MULTIPLY", a, a)
        weights.append(kc._math(nt, "MULTIPLY", a2, a2))
    total = kc._math(nt, "ADD", kc._math(nt, "ADD", weights[0], weights[1]), weights[2])
    w = 2 * math.pi / pitch
    wander = kc._math(nt, "MULTIPLY", kc._math(nt, "SUBTRACT", noise_field(nt, 38.0), 0.5), pitch * 0.9)
    slub = kc._math(nt, "MULTIPLY_ADD", noise_field(nt, 120.0), 0.9, 0.55)
    parts = []
    for axis, weight in zip("XYZ", weights):
        u, v = kc._pattern_coords(nt, axis, None, (0, 0, 0))
        su = kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", kc._math(nt, "ADD", u, wander), w))
        sv = kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", kc._math(nt, "SUBTRACT", v, wander), w))
        height = kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "MULTIPLY", su, sv), 0.5, 0.5)
        parts.append(kc._math(nt, "MULTIPLY", height, weight))
    weave = kc._math(nt, "DIVIDE", kc._math(nt, "ADD", kc._math(nt, "ADD", parts[0], parts[1]), parts[2]), total)
    height = kc._math(nt, "MULTIPLY", kc._math(nt, "MULTIPLY", weave, slub), depth)
    if stitched:
        height = kc._math(nt, "ADD", height,
                          thread(nt, shader, stitch_nodes(nt), kc.hex_colour("#35291a") + (1.0,), 0.00055))
    bump_height(nt, shader, height)
    return mat


def webbing_bartacks(mat):
    nt, shader = mat.node_tree, kc._principled(mat)
    x, _, up = object_xyz(nt)
    band = kc._math(nt, "GREATER_THAN",
                    kc._math(nt, "COSINE", kc._math(nt, "MULTIPLY", kc._math(nt, "SUBTRACT", x, CELL / 2),
                                                    2 * math.pi / CELL)), 0.955)
    zigzag = kc._math(nt, "GREATER_THAN",
                      kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", kc._math(nt, "ADD", x, up),
                                                    2 * math.pi / 0.0017)), 0.0)
    mask = kc._math(nt, "MULTIPLY", band, zigzag)
    bump_height(nt, shader, thread(nt, shader, mask, kc.hex_colour("#3a2d1a") + (1.0,), 0.0004))


def handle_stitching(mat):
    nt, shader = mat.node_tree, kc._principled(mat)
    x, depth, up = object_xyz(nt)
    lean = math.tan(math.radians(HANDLE_LEAN))
    zc = 0.1385
    centre = kc._math(nt, "ADD", kc._math(nt, "MULTIPLY", kc._math(nt, "SUBTRACT", up, HANDLE_LEG[0]), lean), HANDLE_W)
    a = kc._math(nt, "SUBTRACT", depth, centre)
    b = kc._math(nt, "SUBTRACT", up, zc)
    aa, bb = kc._math(nt, "ABSOLUTE", a), kc._math(nt, "ABSOLUTE", b)
    m = kc._math(nt, "MAXIMUM", aa, bb)
    box = thin_line(nt, kc._math(nt, "SUBTRACT", m, 0.0060), half=0.00045, soft=0.0003)
    diag = kc._math(nt, "MULTIPLY", thin_line(nt, kc._math(nt, "SUBTRACT", aa, bb), half=0.00045, soft=0.0003),
                    kc._math(nt, "LESS_THAN", m, 0.0062))
    on_leg = kc._math(nt, "GREATER_THAN", kc._math(nt, "ABSOLUTE", x), HANDLE_LEG_X - 0.0035)
    mask = kc._math(nt, "MULTIPLY", kc._math(nt, "MAXIMUM", box, diag), on_leg)
    bump_height(nt, shader, thread(nt, shader, mask, kc.hex_colour("#2b1410") + (1.0,), 0.0004))


def teeth_bump(mat, axis, pitch=0.0013, depth=0.0005, tooth=(0.49, 0.48, 0.34)):
    nt, shader = mat.node_tree, kc._principled(mat)
    u, _ = kc._pattern_coords(nt, axis, None, (0, 0, 0))
    ridge = kc._math(nt, "DIVIDE", kc._math(nt, "PINGPONG", u, pitch / 2), pitch / 2)
    _, depth_axis, _ = object_xyz(nt)
    off = kc._math(nt, "ABSOLUTE", kc._math(nt, "SUBTRACT", depth_axis, SEAM))
    band = kc._math(nt, "DIVIDE", kc._math(nt, "SUBTRACT", 0.0026, off), 0.0006, clamp=True)
    teeth = kc._math(nt, "MULTIPLY", ridge, band)
    _, painted = kc._mix(nt, "RGBA", kc._math(nt, "MULTIPLY", teeth, 0.9),
                         kc._current(shader, "Base Color"), kc.hex_colour("#a29c76") + (1.0,))
    nt.links.new(painted, shader.inputs["Base Color"])
    bump_height(nt, shader, teeth, distance=depth)
    return mat


def patch_paint(mat):
    nt, shader = mat.node_tree, kc._principled(mat)
    x, _, up = object_xyz(nt)
    dx = kc._math(nt, "ABSOLUTE", kc._math(nt, "SUBTRACT", x, PANEL_C[0]))
    dy = kc._math(nt, "ABSOLUTE", kc._math(nt, "SUBTRACT", up, PANEL_C[1]))
    soft = 0.0005

    def box(hx, hy):
        return kc._math(nt, "MULTIPLY",
                        kc._math(nt, "DIVIDE", kc._math(nt, "SUBTRACT", hx, dx), soft, clamp=True),
                        kc._math(nt, "DIVIDE", kc._math(nt, "SUBTRACT", hy, dy), soft, clamp=True))

    # Green, the first aid colour: a red cross on white is a protected emblem.
    arm, reach = 0.0065, 0.0215
    cross = kc._math(nt, "MAXIMUM", box(arm, reach), box(reach, arm))
    sdf = rr_sdf(nt, kc._math(nt, "SUBTRACT", x, PANEL_C[0]), kc._math(nt, "SUBTRACT", up, PANEL_C[1]),
                 PATCH_HALF[0], PATCH_HALF[1], 0.003)
    edge = kc._math(nt, "DIVIDE", kc._math(nt, "ADD", sdf, 0.0035), soft, clamp=True)
    _, field = kc._mix(nt, "RGBA", cross, kc.hex_colour("#dedacb") + (1.0,), kc.hex_colour("#14733a") + (1.0,))
    _, painted = kc._mix(nt, "RGBA", edge, field, kc.hex_colour("#8a7a5c") + (1.0,))
    nt.links.new(painted, shader.inputs["Base Color"])
    dash = kc._math(nt, "GREATER_THAN",
                    kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", kc._math(nt, "ADD", x, up), 2 * math.pi / 0.0030)), -0.1)
    stitch = kc._math(nt, "MULTIPLY", thin_line(nt, kc._math(nt, "ADD", sdf, 0.0017), half=0.00035, soft=0.0002), dash)
    height = kc._math(nt, "ADD", kc._math(nt, "MULTIPLY", cross, 0.6), kc._math(nt, "MULTIPLY", stitch, 0.7))
    height = kc._math(nt, "ADD", height, thread(nt, shader, stitch, kc.hex_colour("#4a3f2a") + (1.0,), 0.0))
    bump_height(nt, shader, kc._math(nt, "MULTIPLY", height, 1.0), distance=0.0003)
    return mat


def materials():
    nylon = kc.pbr("nylon_coyote", kc.hex_colour("#7e6341"), 0.0, 0.88)
    kc.variation(nylon, scale=0.03, colour=0.14, roughness=0.06, seed=1.0)
    fabric(nylon, stitched=True)
    panel = kc.pbr("nylon_panel", kc.hex_colour("#5c4a31"), 0.0, 0.9)
    kc.variation(panel, scale=0.03, colour=0.14, roughness=0.06, seed=4.0)
    fabric(panel)
    web = kc.pbr("webbing", kc.hex_colour("#9b7f55"), 0.0, 0.85)
    kc.variation(web, scale=0.02, colour=0.12, roughness=0.05, seed=2.0)
    fabric(web, pitch=0.0030, depth=0.0002)
    webbing_bartacks(web)
    field = kc.pbr("hook_loop", kc.hex_colour("#5e4d33"), 0.0, 0.95)
    kc.variation(field, scale=0.012, colour=0.25, roughness=0.04, seed=6.0)
    kc.bump(field, "noise", pitch=0.0012, depth=0.0004)
    patch = kc.pbr("patch", kc.hex_colour("#dedacb"), 0.0, 0.8)
    patch_paint(patch)
    tape_v = kc.pbr("zip_tape_v", kc.hex_colour("#46452f"), 0.0, 0.7)
    kc.variation(tape_v, scale=0.01, colour=0.1, roughness=0.05, seed=8.0)
    teeth_bump(tape_v, "Y")
    tape_h = kc.pbr("zip_tape_h", kc.hex_colour("#46452f"), 0.0, 0.7)
    kc.variation(tape_h, scale=0.01, colour=0.1, roughness=0.05, seed=9.0)
    teeth_bump(tape_h, "Z")
    slider = kc.pbr("zip_slider", kc.hex_colour("#3a3a38"), 0.55, 0.38)
    tab = kc.pbr("zip_tab", kc.hex_colour("#3b3f2c"), 0.0, 0.6)
    kc.bump(tab, "weave", pitch=0.0012, depth=0.00025, axis="X")
    red = kc.pbr("handle_red", kc.hex_colour("#a4191b"), 0.0, 0.82)
    kc.variation(red, scale=0.015, colour=0.12, roughness=0.05, seed=3.0)
    fabric(red, pitch=0.0022, depth=0.0002)
    handle_stitching(red)
    return dict(nylon=nylon, panel=panel, web=web, field=field, patch=patch, tape_v=tape_v,
                tape_h=tape_h, slider=slider, tab=tab, red=red)


def build(detail, m):
    mat = (lambda key: m[key]) if m else (lambda key: None)
    hi = detail == "high"
    parts = [pouch_body("body", detail, mat("nylon")),
             platform("panel", detail, mat("panel"))]
    parts += webbing(detail, mat("web"))
    parts.append(zip_tape("zip", detail, [mat("tape_v"), mat("tape_h")] if m else []))
    parts += zip_pulls(detail, mat("slider"), mat("tab"))
    parts.append(handle(detail, mat("red")))
    parts.append(front_patch("field", PANEL_C, PANEL_HALF, 0.004,
                             [(0.0, -0.0012), (0.0016, FIELD_TOP)], FIELD_TOP, mat("field"), hi,
                             shrink=(0.5,), extras=(3, 2) if not hi else (9, 6)))
    parts.append(front_patch("patch", PANEL_C, PATCH_HALF, 0.003,
                             [(0.0, FIELD_TOP - 0.0006), (0.0014, PATCH_TOP)],
                             PATCH_TOP, mat("patch"), hi, shrink=(0.5,), extras=(2, 1) if not hi else (7, 5)))
    if hi:
        for p in parts:
            if p.name.startswith(("zip", "handle")):
                kc.smooth_by_angle(p, 45)
    return parts


DENSE_PREFIXES = ("zip", "slider", "tab", "cord", "handle", "patch")
DENSE_FACTOR = 1.6
DENSITY = (1.0, DENSE_FACTOR, 0.5, 0.25)


def layout_uvs(low, tagged, size=1024, gutter_px=8):
    bm = bmesh.new()
    bm.from_mesh(low.data)
    bm.faces.ensure_lookup_table()
    uv = bm.loops.layers.uv.new("UVMap")
    group = []
    for f in bm.faces:
        n = f.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        sign = n[axis] >= 0
        group.append(axis * 2 + sign)
        for l in f.loops:
            x, y, z = l.vert.co
            u, v = ((x, y) if sign else (x, -y)) if axis == 2 else \
                ((y, z) if sign else (-y, z)) if axis == 0 else ((-x, z) if sign else (x, z))
            l[uv].uv = (u, v)
    parent = list(range(len(bm.faces)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for v in bm.verts:
        seen = {}
        for loop in v.link_loops:
            g = group[loop.face.index]
            if g in seen:
                parent[find(loop.face.index)] = find(seen[g])
            else:
                seen[g] = loop.face.index
    islands = {}
    for f in bm.faces:
        islands.setdefault(find(f.index), []).append(f)

    def uv_area(face):
        pts = [l[uv].uv.copy() for l in face.loops]
        return abs(sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y
                       for i in range(len(pts)))) / 2

    def tightest_turn(faces):
        pts = [(l[uv].uv.x, l[uv].uv.y) for f in faces for l in f.loops]
        best = None
        for step in range(0, 90, 3):
            c, sn = math.cos(math.radians(step)), math.sin(math.radians(step))
            rx = [x * c - y * sn for x, y in pts]
            ry = [x * sn + y * c for x, y in pts]
            w, h = max(rx) - min(rx), max(ry) - min(ry)
            if best is None or w * h < best[2] * best[3] - 1e-12:
                best = (c, sn, w, h)
        return best

    def chunks(faces, size=8):
        members = set(f.index for f in faces)
        order, seen, queue = [], {faces[0].index}, [faces[0]]
        while queue:
            f = queue.pop(0)
            order.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index in members and g.index not in seen:
                        seen.add(g.index)
                        queue.append(g)
        return [order[i:i + size] for i in range(0, len(order), size)]

    pieces = []
    for faces in islands.values():
        a2 = sum(uv_area(f) for f in faces)
        _, _, w, h = tightest_turn(faces)
        if len(faces) > 8 and a2 < 0.35 * w * h:
            pieces += chunks(faces)
        else:
            pieces.append(faces)

    boxes = []
    for faces in pieces:
        a3 = sum(f.calc_area() for f in faces)
        a2 = sum(uv_area(f) for f in faces)
        if a2 <= 1e-12 or a3 <= 1e-12:
            continue
        factor = min(DENSITY[tagged[f.index]] for f in faces)
        scale = factor * math.sqrt(a3 / a2)
        c, sn, _, _ = tightest_turn(faces)
        for f in faces:
            for l in f.loops:
                x, y = l[uv].uv.x, l[uv].uv.y
                l[uv].uv = (x * c - y * sn, x * sn + y * c)
        xs = [l[uv].uv.x for f in faces for l in f.loops]
        ys = [l[uv].uv.y for f in faces for l in f.loops]
        x0, y0 = min(xs), min(ys)
        for f in faces:
            for l in f.loops:
                l[uv].uv = ((l[uv].uv.x - x0) * scale, (l[uv].uv.y - y0) * scale)
        boxes.append((faces, (max(xs) - x0) * scale, (max(ys) - y0) * scale))
    if os.environ.get("POUCH_UV_DEBUG"):
        for faces, w, h in sorted(boxes, key=lambda b: -b[1] * b[2])[:14]:
            print("pouch_medkit: island of %d faces, tag %d, %.0f mm2, box %.0f x %.0f mm" % (
                len(faces), tagged[faces[0].index], sum(f.calc_area() for f in faces) * 1e6, w * 1e3, h * 1e3))
    gutter = gutter_px / size
    items = [(faces, max(w, h), min(w, h), w < h) for faces, w, h in boxes]
    items.sort(key=lambda item: -item[2])

    def pack(g):
        shelves, placed = [], []
        for faces, w, h, turned in items:
            w, h = w * g + gutter, h * g + gutter
            if w > 1.0:
                return None
            for shelf in shelves:
                if h <= shelf[1] + 1e-12 and shelf[2] + w <= 1.0:
                    break
            else:
                top = sum(sh[1] for sh in shelves)
                if top + h > 1.0:
                    return None
                shelf = [top, h, 0.0]
                shelves.append(shelf)
            placed.append((faces, shelf[2], shelf[0], g, turned, h - gutter))
            shelf[2] += w
        return placed

    lo, hi = 1e-4, 1e4
    for _ in range(40):
        mid = math.sqrt(lo * hi)
        if pack(mid):
            lo = mid
        else:
            hi = mid
    for faces, x, y, g, turned, height in pack(lo):
        for f in faces:
            for l in f.loops:
                u, v = l[uv].uv.x * g, l[uv].uv.y * g
                if turned:
                    u, v = v, height - u
                l[uv].uv = (u + x + gutter / 2, v + y + gutter / 2)
    print("pouch_medkit: UV sheet use %.0f%% (island boxes %.0f%% of the sheet)" % (
        100 * sum(sum(uv_area(f) for f in fa) for fa, _, _ in boxes),
        100 * sum(w * h for _, w, h in boxes) * lo * lo))
    bm.to_mesh(low.data)
    bm.free()
    print("pouch_medkit: UV texel on the body %.2f mm, on the small parts %.2f mm" % (
        1000.0 / (lo * size), 1000.0 / (lo * size * DENSE_FACTOR)))


def build_low():
    parts = build("low", None)
    tags = [bpy.data.materials.new(n) for n in ("uv_body", "uv_dense", "uv_panel", "uv_panel_back")]
    for part in parts:
        part.data.materials.clear()
        dense = part.name.startswith(DENSE_PREFIXES)
        is_panel = part.name.startswith("panel")
        part.data.materials.append(tags[1 if dense else 2 if is_panel else 0])
        if is_panel:
            part.data.materials.append(tags[3])
            for poly in part.data.polygons:
                poly.material_index = 1 if poly.normal.y < -0.9 else 0
    low = kc.join(parts, NAME + "_low")
    bm = bmesh.new()
    bm.from_mesh(low.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bm.to_mesh(low.data)
    bm.free()
    kc.smooth_by_angle(low, 35.0)
    slots = [tags.index(m) for m in low.data.materials]
    tagged = [slots[p.material_index] for p in low.data.polygons]
    low.data.materials.clear()
    for p in low.data.polygons:
        p.material_index = 0
    for tag in tags:
        bpy.data.materials.remove(tag)
    layout_uvs(low, tagged)
    return low


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    parser.add_argument("--qa", action="store_true", help="run the QA on the unbaked low mesh (UVs made on the spot)")
    args = parser.parse_args(argv)

    kc.reset_scene()
    m = materials()
    high = build("high", m)
    low = build_low()

    kc.socket("socket.attach", (0.0, CY, 0.0), low, turn=(0.0, 0.0, 180.0))
    low["kit_kind"] = "pouch"

    print("pouch_medkit: low %d tris, high %d tris, %s mm (x/y/z)" % (
        kc.tris([low]), kc.tris(high), kc.dimensions_mm([low])))
    kc.render_iteration(NAME, args.tag, high)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low])

    if args.qa:
        result = kc.qa([low])
        print("pouch_medkit: QA pass=%s" % result["pass"])
        for line in result["errors"] + result["warnings"]:
            print("pouch_medkit: QA %s" % line)

    if not args.bake:
        return

    kc.bake_high_to_low(low, high, NAME, size=1024, extrusion=0.003)
    result = kc.qa([low])
    print("pouch_medkit: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("pouch_medkit: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("pouch_medkit: QA warning %s" % line)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
    kc.export_glb(NAME, [low])
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [low])
    print("pouch_medkit: low %d tris, %s mm" % (kc.tris([low]), kc.dimensions_mm([low])))


main()
