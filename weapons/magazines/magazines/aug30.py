import math

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556, shading

mm = mesh.mm_

COLLECTION = "Mag_AUG30"
PREFIX = "AUG30"

TOP, MIDDLE, FLOOR = (189.5, 184.0), (177.8, 100.0), (152.5, 14.0)
HALF_X = 16.6
HALF_D = 34.0
FLARE = 1.0
CORNER = 5.0
STATIONS = 14
PLATE = (1.2, 5.0)
PITCH = 10.6
COLUMN_X = 4.0
HEAD_IN = 3.5
TOP_ROUND = 6.5
ROUNDS = 30
ROUND_SIDES = 6
LIP_OPEN, LIP_DEPTH, CAP = 11.0, 2.2, 11.0
TOP_ARCS = (((-125.0, 125.0), 6), ((-60.0, 60.0), 4))


def _circle(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    ux = ((ax * ax + ay * ay) * (by - cy) + (bx * bx + by * by) * (cy - ay)
          + (cx * cx + cy * cy) * (ay - by)) / d
    uy = ((ax * ax + ay * ay) * (cx - bx) + (bx * bx + by * by) * (ax - cx)
          + (cx * cx + cy * cy) * (bx - ax)) / d
    return (ux, uy), math.hypot(ax - ux, ay - uy)


_CENTRE, _RADIUS = _circle(TOP, MIDDLE, FLOOR)
_A0 = math.atan2(TOP[1] - _CENTRE[1], TOP[0] - _CENTRE[0])
_A1 = math.atan2(FLOOR[1] - _CENTRE[1], FLOOR[0] - _CENTRE[0])
LENGTH = abs(_A1 - _A0) * _RADIUS


def axis(s):
    a = _A0 + (_A1 - _A0) * s / LENGTH
    y = _CENTRE[0] + _RADIUS * math.cos(a)
    z = _CENTRE[1] + _RADIUS * math.sin(a)
    sign = 1.0 if _A1 > _A0 else -1.0
    t = Vector((-math.sin(a) * sign, math.cos(a) * sign))
    d = Vector((-t.y, t.x))
    if d.x < 0:
        d = -d
    return Vector((mm(y - TOP[0]), mm(z - TOP[1]))), t, d


def _section(s, hx, hd, r):
    p, _, d = axis(s)
    hd += FLARE * max(0.0, min(1.0, s / LENGTH))
    out = []
    for x, dd in mesh.fillet([(-hx, -hd), (hx, -hd), (hx, hd), (-hx, hd)], r, 3):
        q = p + d * mm(dd)
        out.append((mm(x), q.x, q.y))
    return out


def build_body(bm):
    inner = (LIP_OPEN / 2, HALF_D - LIP_DEPTH, 2.0)
    rings = [_section(CAP, *inner), _section(0.0, *inner)]
    rings += [_section(LENGTH * i / (STATIONS - 1), HALF_X, HALF_D, CORNER)
              for i in range(STATIONS)]
    mesh.loft(bm, rings)


def _round_at(k):
    p, t, d = axis(TOP_ROUND + k * PITCH / 2)
    head = p + d * mm(HALF_D - HEAD_IN)
    x = mm(COLUMN_X) * (1 if k % 2 == 0 else -1)
    return (x, head.x, head.y), (0, -d.x, -d.y), (0, -t.x, -t.y)


def build_top_rounds(bm):
    for k, (arc, sides) in enumerate(TOP_ARCS):
        round556.build(bm, *_round_at(k), 0, 1, sides=sides, arc=arc)


def build_plate(bm):
    grow, thick = PLATE
    rings = [_section(LENGTH - 1.0, HALF_X + grow, HALF_D + grow, CORNER + grow),
             _section(LENGTH + thick, HALF_X + grow, HALF_D + grow, CORNER + grow)]
    mesh.loft(bm, rings)


def build_rounds(bm, sides=ROUND_SIDES):
    for k in range(ROUNDS):
        round556.build(bm, *_round_at(k), 0, 1, sides=sides)


def well(location, grow=0.8, depth=100.0):
    def build(bm):
        rings = []
        for s in (4.0, depth * 0.5, depth):
            ring = _section(s, HALF_X + grow, HALF_D + grow, CORNER + grow)
            rings.append([(x + location[0], y + location[1], z + location[2])
                          for x, y, z in ring])
        mesh.loft(bm, rings)
    return build


def place(location, collection=COLLECTION):
    body = part(PREFIX + "_Body", collection, build_body, shading.material("AugOlive"))
    finish(body, mm(0.8))
    plate = part(PREFIX + "_Plate", collection, build_plate, shading.material("AugPolymer"),
                 parent=body)
    finish(plate, mm(0.6))
    part(PREFIX + "_Rounds", collection, build_top_rounds,
         [shading.material("Brass"), shading.material("Copper")], parent=body)
    body.location = body.location + Vector(location)
    return body


SHOW, FADE_MM, FADE_TO, SIDE_SHADE, TINT, GAP = 0.85, 22.0, 0.5, 0.15, 0.35, 0.6
PAINT_SIDES = 16
LOOK_MM = 2 * HALF_X
SAMPLES, SPREAD = 3, 1.6
EDGE_PX = 1.5


def _srgb(c):
    c = np.clip(np.asarray(c, np.float64), 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def _texels(me, w, h):
    me.calc_loop_triangles()
    uv = np.empty(len(me.loops) * 2, np.float64)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) * (w, h)
    co = np.empty(len(me.vertices) * 3, np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    rows, cols, points, normals, outside, sizes = [], [], [], [], [], []
    for tri in me.loop_triangles:
        a, b, c = (uv[i] for i in tri.loops)
        p = co[list(tri.vertices)]
        lo = np.floor(np.minimum(np.minimum(a, b), c) - EDGE_PX).astype(int)
        hi = np.ceil(np.maximum(np.maximum(a, b), c) + EDGE_PX).astype(int)
        lo = np.maximum(lo, 0)
        hi = np.minimum(hi, (w - 1, h - 1))
        if (hi < lo).any():
            continue
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        q = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], axis=1)
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(area) < 1e-9:
            continue
        inside = np.ones(len(q), bool)
        out_px = np.zeros(len(q))
        weights = []
        for u, v, opposite in ((b, c, a), (c, a, b), (a, b, c)):
            e = v - u
            cross = e[0] * (q[:, 1] - u[1]) - e[1] * (q[:, 0] - u[0])
            sign = np.sign(e[0] * (opposite[1] - u[1]) - e[1] * (opposite[0] - u[0]))
            dist = cross * sign / np.linalg.norm(e)
            inside &= dist >= -EDGE_PX
            out_px = np.maximum(out_px, -dist)
            weights.append(cross * sign / abs(area))
        wts = np.stack(weights, axis=1)[inside]
        q = q[inside]
        rows.append(q[:, 1].astype(int))
        cols.append(q[:, 0].astype(int))
        points.append(wts @ p)
        normals.append(np.repeat([tuple(tri.normal)], len(q), axis=0))
        outside.append(out_px[inside])
        sizes.append(np.full(len(q), math.sqrt(tri.area / (abs(area) / 2))))
    rows, cols = np.concatenate(rows), np.concatenate(cols)
    points, normals = np.concatenate(points), np.concatenate(normals)
    sizes = np.concatenate(sizes)
    order = np.argsort(np.concatenate(outside), kind="stable")
    _, first = np.unique((rows * w + cols)[order], return_index=True)
    keep = order[first]
    return rows[keep], cols[keep], points[keep], normals[keep], sizes[keep]


def paint_rounds(path, body):
    bm = bmesh.new()
    build_rounds(bm, PAINT_SIDES)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    bm.faces.ensure_lookup_table()
    slots = [f.material_index for f in bm.faces]
    bm.free()
    colours = [(_srgb(shading.FINISHES[f]["base"]), _srgb(shading.FINISHES[f]["wear_col"]))
               for f in ("Brass", "Copper")]
    olive = _srgb(shading.FINISHES["AugOlive"]["base"])
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rows, cols, points, normals, sizes = _texels(body.data, w, h)
    look, fade = mm(LOOK_MM), mm(FADE_MM)
    offsets = [((i + 0.5) / SAMPLES - 0.5) * SPREAD for i in range(SAMPLES)]
    shown = 0
    for row, col, p, n, size in zip(rows, cols, points, normals, sizes):
        d = Vector(-n)
        u = d.orthogonal().normalized()
        v = d.cross(u)
        under = px[row, col, :3].copy()
        total = np.zeros(3)
        hits = 0
        for a in offsets:
            for b in offsets:
                start = Vector(p) + (u * a + v * b) * size + d * mm(-0.2)
                hit, hit_n, face, dist = tree.ray_cast(start, d, look)
                if hit is None:
                    total += under * GAP
                    continue
                hits += 1
                face_on = abs(hit_n.dot(d))
                base, lit = colours[slots[face]]
                shade = SIDE_SHADE + (1.0 - SIDE_SHADE) * face_on ** 1.5
                depth = max(0.0, dist - mm(3.0)) / fade
                strength = SHOW * (1.0 - (1.0 - FADE_TO) * min(1.0, depth))
                seen = (base + (lit - base) * face_on ** 4) * shade * (1.0 - TINT) + olive * TINT
                total += under * (1.0 - strength) + seen * strength
        shown += hits / SAMPLES ** 2
        px[row, col, :3] = total / SAMPLES ** 2
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)
    share = shown / max(1, len(rows))
    print("AUG30 rounds painted on %.0f%% of %d body texels" % (100 * share, len(rows)))
    return share
