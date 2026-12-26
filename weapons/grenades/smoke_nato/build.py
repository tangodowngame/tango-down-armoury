import argparse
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
sys.path.insert(0, kc.ITEM_DIR)
from colours import COLOURS, DEFAULT, asset_name

NAME = asset_name(DEFAULT)


R_CAN = 0.03175
CAN_TOP = 0.114
LID_Y = 0.1125
BEAD = 0.0015
BEAD_H = 0.0065
RIB_Y = 0.044
LOW_SEGMENTS = 40
LID_RINGS = (0.0265, 0.0215, 0.0150, 0.0080)

HOLE_R = 0.0042
HOLE_AT = 0.0215
HOLE_DEPTH = 0.008
HOLE_ANGLES = [math.radians(45 + 90 * k) for k in range(4)]

FUZE_TOP = 0.1435
R_HEAD = 0.0125
R_BODY = 0.0108
R_NECK = R_BODY - 0.0006
PIN_Y = 0.1372
PIN_X0 = -0.0112
PIN_X1 = 0.0218
LUG_X = 0.0148
RING_MAJOR, RING_MINOR = 0.0058, 0.0014
RING_TILT = math.radians(40)
RING_CENTRE = (PIN_X1 + RING_MAJOR - RING_MINOR - 0.0010, PIN_Y, 0.0)

LEVER_TOP_Y = FUZE_TOP + 0.0012
LEVER_CTRL = [(0.0020, LEVER_TOP_Y), (0.0090, LEVER_TOP_Y), (0.0120, LEVER_TOP_Y - 0.0002),
              (0.0138, FUZE_TOP - 0.0008), (0.0144, FUZE_TOP - 0.0030), (0.0144, FUZE_TOP - 0.0060),
              (0.0144, 0.1300), (0.0155, 0.1250), (0.0190, 0.1214), (0.0245, 0.1188),
              (0.0295, 0.1170), (0.0332, 0.1154), (0.0350, 0.1128), (0.0351, 0.1095),
              (0.0345, 0.1020), (0.0339, 0.0940), (0.0337, 0.0880)]
LEVER_THICK = 0.0014
LEVER_HALF_WIDTH = 0.0070
LEVER_CAMBER = 0.0005
SPOON_TIP = (0.0, LEVER_CTRL[-1][1], LEVER_CTRL[-1][0])
LOW_TRIS = (1500, 3000)
SPOON_PARTS = ("lever", "hinge_0", "hinge_1")
PIN_PARTS = ("pin_0", "ring")

SEAM_PHI = math.radians(207)
TEXT_PHI = math.radians(90)
WORDS = (("smoke", 0.0150, 0.0800), ("colour", 0.0110, 0.0590), ("type", 0.0110, 0.0330))


def can_profile(bead_points, lid_rings=(), rib=False):
    def bead(y0, y1):
        return [(R_CAN + BEAD * math.sin(math.pi * k / (bead_points + 1)),
                 y0 + (y1 - y0) * k / (bead_points + 1)) for k in range(1, bead_points + 1)]
    profile = [(0, 0), (R_CAN - 0.0012, 0), (R_CAN - 0.0003, 0.0003)]
    profile += bead(0.0003, BEAD_H)
    profile += [(R_CAN, BEAD_H)]
    if rib:
        profile += [(R_CAN + 0.0005 * math.sin(math.pi * k / 6), RIB_Y - 0.0012 + 0.0024 * k / 6)
                    for k in range(1, 6)]
    profile += [(R_CAN, CAN_TOP - BEAD_H)]
    profile += bead(CAN_TOP - BEAD_H, CAN_TOP - 0.0003)
    profile += [(R_CAN - 0.0003, CAN_TOP - 0.0003), (R_CAN - 0.0014, CAN_TOP),
                (R_CAN - 0.0032, LID_Y)]
    profile += [(r, LID_Y) for r in lid_rings]
    profile += [(0, LID_Y)]
    return profile


FUZE_PROFILE = [(0.0138, 0.1105), (0.0138, 0.1135), (0.0128, 0.1148), (R_BODY, 0.1150),
                (R_BODY, 0.1255), (0.0116, 0.1258), (0.0116, 0.1290), (R_BODY, 0.1293),
                (R_BODY, 0.1360), (R_NECK, 0.1364), (R_NECK, 0.1380), (R_BODY, 0.1384),
                (R_HEAD, 0.1390), (R_HEAD, FUZE_TOP - 0.0010),
                (R_HEAD - 0.0010, FUZE_TOP), (0, FUZE_TOP)]


def triangulate(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def hole_cutters(segments):
    parts = [kc.cylinder("cut_%d" % k, HOLE_R, HOLE_DEPTH + 0.004,
                         centre=(HOLE_AT * math.sin(phi), LID_Y - HOLE_DEPTH / 2 + 0.002,
                                 HOLE_AT * math.cos(phi)), segments=segments)
             for k, phi in enumerate(HOLE_ANGLES)]
    return kc.join(parts, "cutters")


def can_body(name, segments, bead_points, hole_segments, mats=None, lid_rings=(), rib=False):
    body = kc.lathe(name, can_profile(bead_points, lid_rings, rib), segments=segments)
    cutters = hole_cutters(hole_segments)
    mod = body.modifiers.new("Holes", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutters
    kc.apply_modifiers(body)
    bpy.data.objects.remove(cutters)
    wall = body.data.attributes.new("wall", "INT", "FACE")
    for poly in body.data.polygons:
        c = poly.center
        wall.data[poly.index].value = int(0.00005 < c.z < CAN_TOP - 0.00005 and
                                          math.hypot(c.x, c.y) > R_CAN - 0.0013)
    lid = body.data.attributes.new("lid", "INT", "FACE")
    for poly in body.data.polygons:
        c = poly.center
        lid.data[poly.index].value = int(poly.normal.z > 0.9 and LID_Y - HOLE_DEPTH - 0.0010 < c.z < LID_Y + 0.0001 and
                                         math.hypot(c.x, c.y) < R_CAN - 0.0025)
    if mats:
        body.data.materials.clear()
        for mat in mats:
            body.data.materials.append(mat)
        centres = [(HOLE_AT * math.sin(p), HOLE_AT * math.cos(p)) for p in HOLE_ANGLES]
        for poly in body.data.polygons:
            c = poly.center
            gx, gy, gz = c.x, c.z, -c.y
            near = min(math.hypot(gx - hx, gz - hz) for hx, hz in centres)
            if near < HOLE_R + 0.0004 and gy < LID_Y - 0.0002:
                poly.material_index = 2
            elif gy > LID_Y - 0.0004 and math.hypot(gx, gz) < R_CAN - 0.0005:
                poly.material_index = 1
            elif gy > CAN_TOP - 0.0030:
                poly.material_index = 1
    return body


def seam(name, mat):
    bm = bmesh.new()
    y0, y1 = BEAD_H + 0.0005, CAN_TOP - BEAD_H - 0.0005
    cross = [(-0.0014, R_CAN - 0.0004), (0.0014, R_CAN - 0.0004), (0.0010, R_CAN + 0.0007),
             (-0.0010, R_CAN + 0.0007)]
    rings = []
    for y in (y0, y1):
        ring = []
        for lateral, r in cross:
            x = r * math.sin(SEAM_PHI) + lateral * math.cos(SEAM_PHI)
            z = r * math.cos(SEAM_PHI) - lateral * math.sin(SEAM_PHI)
            ring.append(bm.verts.new(kc.game(x, y, z)))
        rings.append(ring)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def lever_dense():
    pts = [LEVER_CTRL[0]] + LEVER_CTRL + [LEVER_CTRL[-1]]
    dense = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for k in range(24):
            t = k / 24
            dense.append(tuple(0.5 * ((2 * p1[c]) + (-p0[c] + p2[c]) * t +
                                      (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t +
                                      (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t ** 3)
                               for c in (0, 1)))
    dense.append(LEVER_CTRL[-1])
    return dense


def lever_centre_line(samples_in_between):
    dense = lever_dense()
    along = [0.0]
    for a, b in zip(dense, dense[1:]):
        along.append(along[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total = along[-1]
    ends = [0.0, 0.0010, 0.0024, 0.0045]
    knuckle = [0.0070, 0.0090] + [0.0100 + 0.0016 * k for k in range(5)]
    wanted = sorted(set([d for d in ends] + [total - d for d in ends] + knuckle +
                        [0.0045 + (total - 0.009) * k / (samples_in_between + 1)
                         for k in range(1, samples_in_between + 1)]))
    out, j = [], 0
    for d in wanted:
        while j < len(along) - 2 and along[j + 1] < d:
            j += 1
        span = max(along[j + 1] - along[j], 1e-9)
        f = min(max((d - along[j]) / span, 0.0), 1.0)
        out.append((dense[j][0] + (dense[j + 1][0] - dense[j][0]) * f,
                    dense[j][1] + (dense[j + 1][1] - dense[j][1]) * f, d, total))
    return out


def swept_strip(name, samples, thickness, half_width, across, mat=None):
    bm = bmesh.new()
    n = len(samples)
    normals = []
    for i in range(n):
        a, b = samples[max(i - 1, 0)], samples[min(i + 1, n - 1)]
        tr, ty = b[0] - a[0], b[1] - a[1]
        length = math.hypot(tr, ty)
        normals.append((-ty / length, tr / length))

    def width(d, total):
        e = min(d, total - d) / 0.0045
        return half_width * (1.0 if e >= 1.0 else 0.4 + 0.6 * math.sqrt(max(1.0 - (1.0 - e) ** 2, 0.0)))

    grid = {}
    for side in (1, -1):
        for i, ((r, y, d, total), (nr, ny)) in enumerate(zip(samples, normals)):
            hw = width(d, total)
            arch = min(max((y - (FUZE_TOP - 0.0030)) / 0.0025, 0.0), 1.0)
            for j in range(across):
                x = -hw + 2 * hw * j / (across - 1)
                rr = r + side * thickness / 2 * nr
                yy = y + side * thickness / 2 * ny - arch * LEVER_CAMBER * (x / half_width) ** 2
                wrap = min(max((FUZE_TOP - 0.0030 - y) / 0.0060, 0.0), 1.0)
                wrap = wrap * wrap * (3 - 2 * wrap)
                z = rr + wrap * (math.sqrt(max(rr * rr - x * x, 1e-8)) - rr)
                grid[side, i, j] = bm.verts.new(kc.game(x, yy, z))
    faces = []
    for side in (1, -1):
        for i in range(n - 1):
            for j in range(across - 1):
                faces.append(bm.faces.new((grid[side, i, j], grid[side, i + 1, j],
                                           grid[side, i + 1, j + 1], grid[side, i, j + 1])))
    for i in range(n - 1):
        for j in (0, across - 1):
            faces.append(bm.faces.new((grid[1, i, j], grid[1, i + 1, j], grid[-1, i + 1, j], grid[-1, i, j])))
    for i in (0, n - 1):
        for j in range(across - 1):
            faces.append(bm.faces.new((grid[1, i, j], grid[1, i, j + 1], grid[-1, i, j + 1], grid[-1, i, j])))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return kc._link(name, bm, mat)


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _mirror(width, polys):
    return polys + [[(width - x, y) for x, y in poly] for poly in polys]


_K_UPPER = [(1.95, 4.95), (3.3, 5.6), (6.0, 9.0), (4.3, 9.0)]
_D_UPPER = [[(1.95, 7.5), (3.7, 7.5), (4.3, 9), (1.95, 9)], [(3.7, 7.5), (4.5, 6.7), (6, 7.3), (4.3, 9)]]
STENCIL = {
    "S": (5.5, [_rect(0, 7.5, 5.5, 9), _rect(0, 5.7, 1.5, 7.05), _rect(0, 3.75, 5.5, 5.25),
                _rect(4.0, 1.95, 5.5, 3.3), _rect(0, 0, 5.5, 1.5)]),
    "M": (7.0, [_rect(0, 0, 1.5, 9), _rect(5.5, 0, 7, 9),
                [(1.95, 9), (3.3, 9), (3.45, 4.0), (2.9, 3.4)],
                [(5.05, 9), (3.7, 9), (3.55, 4.0), (4.1, 3.4)]]),
    "O": (6.0, [_rect(0, 0, 1.5, 9), _rect(1.5, 7.5, 2.75, 9), _rect(1.5, 0, 2.75, 1.5),
                _rect(3.25, 7.5, 4.5, 9), _rect(3.25, 0, 4.5, 1.5), _rect(4.5, 0, 6, 9)]),
    "K": (6.0, [_rect(0, 0, 1.5, 9), _K_UPPER, [(x, 9 - y) for x, y in _K_UPPER]]),
    "E": (5.0, [_rect(0, 0, 1.5, 9), _rect(1.95, 7.5, 5, 9), _rect(1.95, 3.75, 4.6, 5.25),
                _rect(1.95, 0, 5, 1.5)]),
    "V": (7.0, [[(0, 9), (1.6, 9), (3.45, 0), (2.35, 0)], [(5.4, 9), (7, 9), (4.65, 0), (3.55, 0)]]),
    "I": (1.5, [_rect(0, 0, 1.5, 9)]),
    "L": (5.0, [_rect(0, 0, 1.5, 9), _rect(1.95, 0, 5, 1.5)]),
    "T": (6.0, [_rect(0, 7.5, 6, 9), _rect(2.25, 0, 3.75, 7.05)]),
    "R": (6.0, [_rect(0, 0, 1.5, 9), *_D_UPPER, [(4.5, 5.85), (6, 5.4), (6, 7.3), (4.5, 6.7)],
                [(3.9, 5.25), (4.4, 3.75), (6, 5.4), (4.5, 5.85)], [(1.95, 3.75), (4.4, 3.75), (3.9, 5.25), (1.95, 5.25)],
                [(2.8, 3.3), (4.4, 0), (6, 0), (4.4, 3.3)]]),
    "D": (6.0, [_rect(0, 0, 1.5, 9), *_D_UPPER, [(4.5, 2.3), (6, 1.7), (6, 7.3), (4.5, 6.7)],
                *([(x, 9 - y) for x, y in poly] for poly in _D_UPPER)]),
    "G": (6.0, [_rect(0, 0, 1.5, 9), _rect(1.5, 7.5, 2.75, 9), _rect(3.25, 7.5, 6, 9), _rect(4.5, 6.2, 6, 7.5),
                _rect(1.5, 0, 2.75, 1.5), _rect(3.25, 0, 4.5, 1.5), _rect(4.5, 0, 6, 4.7), _rect(3.25, 3.2, 4.5, 4.7)]),
    "N": (6.5, [_rect(0, 0, 1.5, 9), _rect(5, 0, 6.5, 9), [(1.95, 9), (1.95, 5.6), (4.55, 0), (4.55, 3.4)]]),
    "Y": (7.0, [*_mirror(7.0, [[(0, 9), (1.65, 9), (3.35, 4.2), (2.45, 4.2)]]), _rect(2.75, 0, 4.25, 3.75)]),
    "W": (9.0, _mirror(9.0, [[(0, 9), (1.5, 9), (2.55, 0), (1.45, 0)], [(2.9, 0), (3.7, 0), (4.35, 7), (3.5, 7)]])),
    "H": (6.0, [_rect(0, 0, 1.5, 9), _rect(1.95, 3.75, 4.05, 5.25), _rect(4.5, 0, 6, 9)]),
    "C": (5.5, [_rect(0, 0, 1.5, 9), _rect(1.5, 7.5, 2.75, 9), _rect(3.25, 7.5, 5.5, 9), _rect(4, 6, 5.5, 7.5),
                _rect(1.5, 0, 2.75, 1.5), _rect(3.25, 0, 5.5, 1.5), _rect(4, 1.5, 5.5, 3)]),
}


def stencil_text(name, text, cap_height, phi_centre, y_centre, radius, relief, mat):
    unit = cap_height / 9.0
    gap = 1.5
    total = sum(STENCIL[ch][0] for ch in text) + gap * (len(text) - 1)
    bm = bmesh.new()
    cursor = 0.0
    for ch in text:
        width, polys = STENCIL[ch]
        for poly in polys:
            verts = [bm.verts.new(((cursor + x) * unit, y * unit, 0.0)) for x, y in poly]
            face = bm.faces.new(verts)
            extent = (max(x for x, _ in poly) - min(x for x, _ in poly)) * unit
            bmesh.ops.subdivide_edges(bm, edges=face.edges[:], cuts=max(1, round(extent / 0.0022)),
                                      use_grid_fill=True)
        cursor += width + gap
    solid = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    top = {v for v in solid["geom"] if isinstance(v, bmesh.types.BMVert)}
    for v in bm.verts:
        x, y, _ = v.co
        phi = phi_centre + (x - total * unit / 2) / radius
        r = radius - 0.0002 + (relief + 0.0002 if v in top else 0.0)
        v.co = kc.game(r * math.sin(phi), y_centre + y - cap_height / 2, r * math.cos(phi))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def materials(look):
    paint = kc.pbr("smoke_paint", kc.hex_colour(look["can"]), 0.0, 0.6)
    kc.variation(paint, scale=0.035, colour=0.22, roughness=0.12, seed=1.0)
    kc.bump(paint, "noise", pitch=0.0016, depth=0.00018)
    kc.edge_wear(paint, colour=kc.hex_colour("#7d7f78"), width=0.0007)
    lid = kc.pbr("smoke_lid", kc.hex_colour(look["lid"]), 0.0, 0.55)
    kc.variation(lid, scale=0.02, colour=0.2, roughness=0.1, seed=2.0)
    kc.bump(lid, "noise", pitch=0.0014, depth=0.00015)
    kc.edge_wear(lid, colour=kc.hex_colour("#7d7f78"), width=0.0006)
    dark = kc.pbr("smoke_hole", kc.hex_colour("#0b0b0a"), 0.0, 0.8)
    ink = kc.pbr("smoke_ink", kc.hex_colour(look["ink"]), 0.0, 0.6)
    kc.variation(ink, scale=0.01, colour=0.25, roughness=0.1, seed=4.0)
    fuze = kc.pbr("smoke_fuze", kc.hex_colour("#5c6157"), 0.85, 0.45)
    kc.variation(fuze, scale=0.01, colour=0.25, roughness=0.12, seed=7.0)
    kc.edge_wear(fuze, colour=kc.hex_colour("#b0b2ad"), width=0.0005)
    steel = kc.pbr("smoke_steel", kc.hex_colour("#a9aba5"), 1.0, 0.35)
    kc.variation(steel, scale=0.008, colour=0.2, roughness=0.1, seed=9.0)
    return dict(paint=paint, lid=lid, dark=dark, ink=ink, fuze=fuze, steel=steel)


def open_ends(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.normal.x) > 0.99], context="FACES_ONLY")
    bm.to_mesh(obj.data)
    bm.free()


def lever_hinge():
    return min((p for p in lever_dense() if p[0] > R_HEAD + 0.0005), key=lambda p: abs(p[1] - (FUZE_TOP - 0.0015)))


def build_fittings(m, detail):
    hi = detail == "high"
    parts = [kc.lathe("fuze", FUZE_PROFILE, segments=64 if hi else 20, mat=m["fuze"])]
    samples = lever_centre_line(22 if hi else 10)
    parts.append(swept_strip("lever", samples, LEVER_THICK, LEVER_HALF_WIDTH, 9 if hi else 4, m["steel"]))
    hr, hy = lever_hinge()
    inner, outer = LEVER_HALF_WIDTH + 0.0011, LEVER_HALF_WIDTH + 0.0027
    for k, sign in enumerate((-1, 1)):
        z0 = 0.0084
        parts.append(kc.box("ear_%d" % k, (outer - inner, 0.0040, hr + 0.0010 - z0),
                            centre=(sign * (inner + outer) / 2, hy, (z0 + hr + 0.0010) / 2), mat=m["steel"]))
        tube = kc.cylinder("hinge_%d" % k, 0.0009, outer - 0.0004 - (LEVER_HALF_WIDTH - 0.0001),
                           centre=(sign * (outer - 0.0004 + LEVER_HALF_WIDTH - 0.0001) / 2, hy, hr),
                           axis="X", segments=12 if hi else 6, mat=m["steel"])
        open_ends(tube)
        parts.append(tube)
    parts.append(kc.box("pin_lug", (LUG_X - 0.0092, 0.0056, 0.0044), centre=((LUG_X + 0.0092) / 2, PIN_Y, 0.0),
                        mat=m["fuze"]))
    for k, (dz, radius) in enumerate(((-0.0006, 0.0007), (0.0006, 0.0007)) if hi else ((0.0, 0.0011),)):
        parts.append(kc.cylinder("pin_%d" % k, radius, PIN_X1 - PIN_X0, centre=((PIN_X1 + PIN_X0) / 2, PIN_Y, dz),
                                 axis="X", segments=12 if hi else 6, mat=m["steel"]))
    ring = kc.torus("ring", RING_MAJOR, RING_MINOR, centre=(0, 0, 0), axis="Z",
                    major_segments=40 if hi else 24, minor_segments=10 if hi else 6, mat=m["steel"])
    ring.data.transform(Matrix.Translation(kc.game(*RING_CENTRE)) @ Matrix.Rotation(RING_TILT, 4, "X"))
    parts.append(ring)
    return parts


def lay_out_uv(low):
    mesh = low.data
    mesh.uv_layers.new(name="UVMap")
    bpy.ops.object.select_all(action="DESELECT")
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.mode_set(mode="EDIT")
    bm = bmesh.from_edit_mesh(mesh)
    wall_layer, lid_layer = bm.faces.layers.int["wall"], bm.faces.layers.int["lid"]
    for face in bm.faces:
        face.select_set(False)
    for face in bm.faces:
        if face[wall_layer] == 0 and face[lid_layer] == 0:
            face.select_set(True)
    bm.select_flush_mode()
    bmesh.update_edit_mesh(mesh)
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.015, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = mesh.uv_layers.active.data
    wall = mesh.attributes["wall"].data
    lid = mesh.attributes["lid"].data
    wall_height = (CAN_TOP / (2 * math.pi * R_CAN)) * 0.98
    v0 = 0.99 - wall_height
    pad = 0.01
    strip = v0 - 3 * pad
    lid_r = R_CAN - 0.0030
    for poly in mesh.polygons:
        loops = list(poly.loop_indices)
        if wall[poly.index].value:
            us = []
            for li in loops:
                c = mesh.vertices[mesh.loops[li].vertex_index].co
                phi = math.atan2(c.x, -c.y)
                u = ((math.degrees(phi) - math.degrees(SEAM_PHI)) % 360.0) / 360.0
                us.append(0.0 if u > 0.99999 else u)
            if max(us) - min(us) > 0.5:
                us = [1.0 if u < 0.01 else u for u in us]
            for li, u in zip(loops, us):
                y = mesh.vertices[mesh.loops[li].vertex_index].co.z
                uv[li].uv = (pad + u * (1 - 2 * pad), v0 + y / CAN_TOP * wall_height)
        elif lid[poly.index].value:
            for li in loops:
                c = mesh.vertices[mesh.loops[li].vertex_index].co
                uv[li].uv = (pad + (c.x / lid_r + 1) / 2 * strip, pad + (-c.y / lid_r + 1) / 2 * strip)
        else:
            left = pad + strip + 2 * pad
            for li in loops:
                x, y = uv[li].uv
                uv[li].uv = (left + x * (1 - pad - left), pad + y * strip)


def build_high(m, colour):
    high = []
    body = can_body("hi_body", 128, 8, 24, [m["paint"], m["lid"], m["dark"]], rib=True)
    if colour != DEFAULT:
        # The hole paint also catches wedges of the underside; the accepted violet textures have them, so it keeps them.
        for poly in body.data.polygons:
            if poly.center.z < 0.0001:
                poly.material_index = 0
    kc.bevel(body, 0.0003, segments=2, angle=35)
    high.append(body)
    high.append(seam("hi_seam", m["paint"]))
    for word, (part, height, y) in zip(COLOURS[colour]["words"], WORDS):
        high.append(stencil_text("hi_text_" + part, word, height, TEXT_PHI, y, R_CAN, 0.0005, m["ink"]))
    for part in build_fittings(m, "high"):
        kc.bevel(part, 0.0002, segments=2, angle=35)
        high.append(part)
    return high


def set_piece(obj):
    base = obj.name.split(".")[0]
    piece = 1 if base in SPOON_PARTS else 2 if base in PIN_PARTS else 0
    attr = obj.data.attributes.new(name="piece", type="INT", domain="FACE")
    attr.data.foreach_set("value", [piece] * len(obj.data.polygons))


def build_low():
    parts = [can_body("lo_body", LOW_SEGMENTS, 3, 12, lid_rings=LID_RINGS)]
    parts += build_fittings({k: None for k in ("fuze", "steel")}, "low")
    for part in parts:
        set_piece(part)
        if part.name.split(".")[0] == "ring":
            check_ring(part)
    low = kc.join(parts, NAME + "_low")
    triangulate(low)
    low.data.materials.clear()
    lay_out_uv(low)
    kc.smooth_by_angle(low, 35.0)
    return low


SPOON_PIVOT = (0.0, lever_hinge()[1], lever_hinge()[0])
PIN_PIVOT = (0.0, PIN_Y, 0.0)
HAND = (0.0, CAN_TOP / 2, 0.0)


def ring_axis():
    return (0.0, -math.sin(RING_TILT), math.cos(RING_TILT))


def spoon_frame():
    (r0, y0, _, _), (r1, y1, _, _) = lever_centre_line(10)[-2:]
    length = math.hypot(r1 - r0, y1 - y0)
    tr, ty = (r1 - r0) / length, (y1 - y0) / length
    return (0.0, ty, tr), (0.0, tr, -ty)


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


def make_sockets():
    hand = Vector(HAND)
    expected = {}
    made = {}
    for key, location, y_axis, z_axis in (
            ("hand", HAND, (0, 1, 0), (0, 0, 1)),
            ("pin", RING_CENTRE, (1, 0, 0), ring_axis()),
            ("spoon", SPOON_TIP, *spoon_frame())):
        made[key], axes = orientation("socket." + key, location, y_axis, z_axis)
        expected["socket." + key] = (tuple(Vector(location) - hand), axes)
    return made, expected


def split_low(low):
    made = {}
    for piece, name in ((1, NAME + ".spoon"), (2, NAME + ".pin")):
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
    return low, made[1], made[2]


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


def shift_all(body, spoon, pin, hand, delta):
    body.data.transform(Matrix.Translation(delta))
    for obj in (spoon, pin, hand):
        obj.location = obj.location + delta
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
    print("smoke_nato: wrote %s (%d bytes, origin on socket.hand)" % (path, os.path.getsize(path)))
    return path


def verify_glb(path, expected):
    with open(path, "rb") as handle:
        data = handle.read()
    length, _ = struct.unpack("<II", data[12:20])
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

    meshes = (NAME, NAME + ".spoon", NAME + ".pin")
    by_name = {n.get("name"): i for i, n in enumerate(nodes)}
    missing = ["node %s is missing" % n for n in meshes + tuple(expected) if n not in by_name]
    if missing:
        raise SystemExit("smoke_nato: GLB check failed: " + "; ".join(missing))
    problems = []
    for name in meshes[1:]:
        if parent.get(by_name[name]) != by_name[NAME]:
            problems.append("%s is not a child of %s" % (name, NAME))
    if by_name[NAME] in parent:
        problems.append("%s is not a root node" % NAME)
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
    if not all(tri_counts.values()):
        problems.append("a mesh has no triangles: %s" % tri_counts)
    total = sum(tri_counts.values())
    if not LOW_TRIS[0] <= total <= LOW_TRIS[1]:
        problems.append("%d triangles outside %s" % (total, LOW_TRIS))
    hand = Vector(HAND)
    for name, pivot in ((NAME + ".spoon", SPOON_PIVOT), (NAME + ".pin", PIN_PIVOT)):
        at = world(by_name[name]).translation
        if (at - (Vector(pivot) - hand)).length > 2e-5:
            problems.append("%s origin at %s, expected %s" % (name, tuple(at), tuple(Vector(pivot) - hand)))
    for name, (position, axes) in expected.items():
        m = world(by_name[name])
        if (m.translation - Vector(position)).length > 2e-5:
            problems.append("%s at %s, expected %s" % (name, tuple(round(c, 5) for c in m.translation), position))
        rot = m.to_3x3()
        for label, column, want in zip("XYZ", range(3), axes):
            got = rot.col[column].normalized()
            if (got - Vector(want).normalized()).length > 1e-3:
                problems.append("%s %s axis is %s, expected %s" % (
                    name, label, tuple(round(c, 3) for c in got), tuple(round(c, 3) for c in want)))
    if problems:
        raise SystemExit("smoke_nato: GLB check failed: " + "; ".join(problems))
    print("smoke_nato: GLB check passed: %s tris (total %d)" % (tri_counts, total))
    for name in meshes[1:] + tuple(expected):
        print("smoke_nato:   %s at %s mm" % (name, tuple(round(c * 1000, 2) for c in world(by_name[name]).translation)))
    for name, (_, axes) in expected.items():
        print("smoke_nato:   %s axes %s" % (name, [tuple(round(c, 3) for c in a) for a in axes]))


def check_ring(ring_low):
    axis = Vector(kc.game(*ring_axis()))
    centre = Vector(kc.game(*RING_CENTRE))
    off = max(abs((v.co - centre).dot(axis)) for v in ring_low.data.vertices)
    if off > 0.00125:
        raise SystemExit("smoke_nato: the ring's axis is not socket.pin's Z (%.2f mm off)" % (off * 1000))


def build(colour, args):
    global NAME
    NAME = asset_name(colour)
    kc.VIEWS["seam"] = ((-math.sin(SEAM_PHI), 0.0, -math.cos(SEAM_PHI)), (0, 1, 0))
    kc.VIEWS["lever"] = ((-0.45, -0.30, -0.84), (0, 1, 0))

    kc.reset_scene()
    m = materials(COLOURS[colour])
    high = build_high(m, colour)
    low = build_low()

    sockets, expected = make_sockets()

    print("smoke_nato: low %d tris, high %d tris, %s mm (x/y/z)" % (kc.tris([low]), kc.tris(high),
                                                                     kc.dimensions_mm([low])))
    kc.render_iteration(NAME, args.tag, high)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low])

    if not args.bake:
        return

    kc.bake_high_to_low(low, high, NAME, size=1024, extrusion=0.0009, max_ray_distance=0.003)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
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
    pieces = [body, spoon, pin]
    for obj in pieces:
        print("smoke_nato: %s %d tris" % (obj.name, kc.tris([obj])))

    result = kc.qa(pieces)
    print("smoke_nato: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("smoke_nato: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("smoke_nato: QA warning %s" % line)

    delta = -Vector(kc.game(*HAND))
    shift_all(body, spoon, pin, sockets["hand"], delta)
    try:
        path = export_glb(pieces)
        verify_glb(path, expected)
    finally:
        shift_all(body, spoon, pin, sockets["hand"], -delta)
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", pieces)
    print("smoke_nato: low %d tris, %s mm" % (kc.tris(pieces), kc.dimensions_mm(pieces)))
    if not result["pass"]:
        raise SystemExit("smoke_nato: QA failed")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    parser.add_argument("--colour", default=DEFAULT, help="one or more of %s, with commas between" % ", ".join(COLOURS))
    args = parser.parse_args(argv)
    for colour in args.colour.split(","):
        build(colour, args)


main()
