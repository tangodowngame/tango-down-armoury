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

NAME = "flashbang"


R_BODY = 0.022
WALL = 0.0015
R_IN = R_BODY - WALL
BODY_TOP = 0.108
PLATE = 0.003
CHAMFER = 0.0015
R_TUBE = 0.0135
TUBE_BOTTOM, TUBE_TOP = 0.0015, 0.1038

HOLE_W, HOLE_H = 0.012, 0.024
HOLE_ROWS = (0.0385, 0.0715)
HOLE_ANGLES = [math.radians(30 + 60 * k) for k in range(6)]

BAND = (0.088, 0.098)

FUZE_TOP = 0.1300
R_HEAD = 0.0155
PIN_Y = 0.1225
RING_MAJOR, RING_MINOR = 0.0085, 0.0016
PIN2_Y = 0.1165


def ring_xz(r, phi):
    return r * math.sin(phi), r * math.cos(phi)


def revolve(bm, profile, segments):
    rings = []
    for radius, y in profile:
        if radius <= 0:
            rings.append([bm.verts.new(kc.game(0, y, 0))])
        else:
            rings.append([bm.verts.new(kc.game(radius * math.cos(2 * math.pi * i / segments), y,
                                               radius * math.sin(2 * math.pi * i / segments)))
                          for i in range(segments)])
    faces = []
    for a, b in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            pick = lambda ring, k: ring[k if len(ring) > 1 else 0]
            quad = list(dict.fromkeys([pick(a, i), pick(a, j), pick(b, j), pick(b, i)]))
            if len(quad) >= 3:
                faces.append(bm.faces.new(quad))
    return faces


GROOVES = (0.0095, 0.1018)


def hollow_body(name, segments, mat=None, grooves=False, cavity_segments=None):
    bm = bmesh.new()
    side = [(R_BODY, CHAMFER)]
    for y in (GROOVES if grooves else ()):
        side += [(R_BODY, y - 0.0012), (R_BODY - 0.0007, y - 0.0006), (R_BODY - 0.0007, y + 0.0006),
                 (R_BODY, y + 0.0012)]
    side.append((R_BODY, BODY_TOP - CHAMFER))
    outer = revolve(bm, [(0, 0), (R_BODY - CHAMFER, 0)] + side + [(R_BODY - CHAMFER, BODY_TOP), (0, BODY_TOP)],
                    segments)
    cavity = revolve(bm, [(0, PLATE), (R_IN, PLATE), (R_IN, BODY_TOP - PLATE), (0, BODY_TOP - PLATE)],
                     cavity_segments or segments)
    bmesh.ops.recalc_face_normals(bm, faces=outer)
    bmesh.ops.recalc_face_normals(bm, faces=cavity)
    bmesh.ops.reverse_faces(bm, faces=cavity)
    return kc._link(name, bm, mat)


def slot_cutters(name, cap_segments):
    bm = bmesh.new()
    rho = HOLE_W / 2
    half = HOLE_H / 2 - rho
    outline = [(rho * math.cos(math.pi * k / cap_segments), half + rho * math.sin(math.pi * k / cap_segments))
               for k in range(cap_segments + 1)]
    outline += [(rho * math.cos(math.pi + math.pi * k / cap_segments),
                 -half + rho * math.sin(math.pi + math.pi * k / cap_segments))
                for k in range(cap_segments + 1)]
    for yc in HOLE_ROWS:
        for phi in HOLE_ANGLES:
            tx, tz = math.cos(phi), -math.sin(phi)
            dx, dz = math.sin(phi), math.cos(phi)
            rings = [[bm.verts.new(kc.game(r * dx + u * tx, yc + v, r * dz + u * tz)) for u, v in outline]
                     for r in (0.0105, 0.0270)]
            n = len(outline)
            faces = [bm.faces.new((rings[0][i], rings[0][(i + 1) % n], rings[1][(i + 1) % n], rings[1][i]))
                     for i in range(n)]
            faces.append(bm.faces.new(rings[0]))
            faces.append(bm.faces.new(rings[1][::-1]))
            bmesh.ops.recalc_face_normals(bm, faces=faces)
    return kc._link(name, bm)


def perforated_body(name, segments, cap_segments, mat=None, grooves=False, cavity_segments=None):
    body = hollow_body(name, segments, mat, grooves, cavity_segments)
    cutters = slot_cutters(name + "_cutters", cap_segments)
    mod = body.modifiers.new("Vents", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = cutters
    kc.apply_modifiers(body)
    bpy.data.objects.remove(cutters)
    return body


def unwrap_low(low, size, margin=4, boost=2.0):
    kc._ensure_uv(low, size, margin)
    mesh = low.data
    uv = mesh.uv_layers.active.data
    parent = list(range(len(mesh.vertices)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for poly in mesh.polygons:
        first = find(poly.vertices[0])
        for v in poly.vertices[1:]:
            parent[find(v)] = first
    groups = {}
    for poly in mesh.polygons:
        groups.setdefault(find(poly.vertices[0]), []).append(poly)

    def stats(polys):
        area = sum(p.area for p in polys)
        uv_area = 0.0
        for p in polys:
            pts = [uv[l].uv for l in p.loop_indices]
            uv_area += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
        return area, uv_area

    ranked = sorted(groups.values(), key=lambda polys: -stats(polys)[0])
    body_area, body_uv = stats(ranked[0])
    density = math.sqrt(body_uv / body_area)
    def scale_uv(polys, factor):
        loops = [l for p in polys for l in p.loop_indices]
        cx = sum(uv[l].uv.x for l in loops) / len(loops)
        cy = sum(uv[l].uv.y for l in loops) / len(loops)
        for l in loops:
            uv[l].uv = (cx + (uv[l].uv.x - cx) * factor, cy + (uv[l].uv.y - cy) * factor)

    def inside(poly):
        c, n = poly.center, poly.normal
        if poly.area == 0:
            return False
        if abs(n.z) > 0.9:
            return (abs(c.z - PLATE) < 1e-4 and n.z > 0) or (abs(c.z - (BODY_TOP - PLATE)) < 1e-4 and n.z < 0)
        return c.x * n.x + c.y * n.y < 0 and math.hypot(c.x, c.y) < R_IN + 0.0003

    islands = {}
    loop_parent = list(range(len(mesh.loops)))

    def lfind(i):
        while loop_parent[i] != i:
            loop_parent[i] = loop_parent[loop_parent[i]]
            i = loop_parent[i]
        return i

    seen = {}
    for poly in ranked[0]:
        first = poly.loop_start
        for l in poly.loop_indices:
            loop_parent[lfind(l)] = lfind(first)
            key = (mesh.loops[l].vertex_index, round(uv[l].uv.x, 5), round(uv[l].uv.y, 5))
            if key in seen:
                loop_parent[lfind(l)] = lfind(seen[key])
            seen[key] = l
    for poly in ranked[0]:
        islands.setdefault(lfind(poly.loop_start), []).append(poly)
    for polys in islands.values():
        if sum(inside(p) for p in polys) * 2 > len(polys):
            scale_uv(polys, 0.4)
    scale_uv(ranked[1], 0.5)

    for polys in ranked[2:]:
        area, uv_area = stats(polys)
        if uv_area <= 0:
            continue
        factor = boost * density / math.sqrt(uv_area / area)
        if factor <= 1.0:
            continue
        scale_uv(polys, factor)
    bpy.ops.object.select_all(action="DESELECT")
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, margin=margin / size)
    bpy.ops.object.mode_set(mode="OBJECT")
    mesh = low.data
    uv = mesh.uv_layers.active.data
    densities = [math.sqrt(stats(polys)[1] / stats(polys)[0]) * size / 1000 for polys in ranked]
    used = sum(stats(polys)[1] for polys in ranked)
    print("flashbang: texel density after packing, px/mm, by part size: %s; sheet used %.0f%%" %
          (" ".join("%.1f" % d for d in densities), used * 100))


def triangulate(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(obj.data)
    bm.free()
    return obj


FLUTES, FLUTE_DEPTH = 12, 0.0008


def fluted_tube(name, segments, mat=None):
    bm = bmesh.new()
    rings = []
    for y in (TUBE_BOTTOM, TUBE_TOP):
        ring = []
        for i in range(segments):
            theta = 2 * math.pi * i / segments
            r = R_TUBE - FLUTE_DEPTH * (0.5 + 0.5 * math.cos(FLUTES * theta))
            ring.append(bm.verts.new(kc.game(r * math.cos(theta), y, r * math.sin(theta))))
        rings.append(ring)
    faces = [bm.faces.new((rings[0][i], rings[0][(i + 1) % segments], rings[1][(i + 1) % segments], rings[1][i]))
             for i in range(segments)]
    faces.append(bm.faces.new(rings[0]))
    faces.append(bm.faces.new(rings[1][::-1]))
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    return kc._link(name, bm, mat)


def bar(name, a, b, radius, segments, mat=None):
    bm = bmesh.new()
    va, vb = kc.game(*a), kc.game(*b)
    axis = vb - va
    rot = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    from mathutils import Matrix
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius,
                          depth=axis.length, matrix=Matrix.Translation((va + vb) / 2) @ rot)
    return kc._link(name, bm, mat)


def swept_strip(name, path, thickness, half_width, across, mat=None, bare_segments=()):
    bm = bmesh.new()
    n = len(path)
    normals = []
    for i, (r, y) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        tr, ty = b[0] - a[0], b[1] - a[1]
        length = math.hypot(tr, ty)
        normals.append((-ty / length, tr / length))
    lateral = [-half_width + 2 * half_width * j / (across - 1) for j in range(across)]
    grid = {}
    for side in (1, -1):
        for i, ((r, y), (nr, ny)) in enumerate(zip(path, normals)):
            rr, yy = r + side * thickness / 2 * nr, y + side * thickness / 2 * ny
            for j, x in enumerate(lateral):
                t = min(max((rr - 0.0110) / 0.0040, 0.0), 1.0)
                z = (1 - t) * rr + t * math.sqrt(max(rr * rr - x * x, 1e-8))
                grid[side, i, j] = bm.verts.new(kc.game(x, yy, z))
    faces = []
    for side in (1, -1):
        for i in range(n - 1):
            if side == -1 and i in bare_segments:
                continue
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
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    return kc._link(name, bm, mat)


FONT_FILES = ("/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
              "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf")


def stencil_font():
    for path in FONT_FILES:
        if os.path.exists(path):
            return bpy.data.fonts.load(path)
    return None


def wrap_text(name, text, size, phi_centre, y_centre, radius, height, mat):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = text
    curve.size = size
    font = stencil_font()
    if font is not None:
        curve.font = font
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.extrude = height / 2
    curve.resolution_u = 3
    holder = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(holder)
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(deps))
    bpy.data.objects.remove(holder)
    bpy.data.curves.remove(curve)
    for v in mesh.vertices:
        x, y, z = v.co
        phi = phi_centre + x / radius
        r = radius - height * 0.25 + (z + height / 2)
        v.co = kc.game(r * math.sin(phi), y_centre + y, r * math.cos(phi))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def materials():
    paint = kc.pbr("flashbang_paint", kc.hex_colour("#2b2f23"), 0.0, 0.55)
    kc.variation(paint, scale=0.03, colour=0.25, roughness=0.12, seed=1.0)
    kc.bump(paint, "noise", pitch=0.0018, depth=0.00015)
    kc.edge_wear(paint, colour=kc.hex_colour("#8a8c88"), width=0.0007)
    band = kc.pbr("flashbang_band", kc.hex_colour("#c4bfa6"), 0.0, 0.65)
    kc.variation(band, scale=0.02, colour=0.2, roughness=0.1, seed=3.0)
    ink = kc.pbr("flashbang_ink", kc.hex_colour("#14140f"), 0.0, 0.7)
    chalk = kc.pbr("flashbang_stencil", kc.hex_colour("#cfcab0"), 0.0, 0.7)
    tube = kc.pbr("flashbang_charge", kc.hex_colour("#55574f"), 0.5, 0.5)
    kc.variation(tube, scale=0.012, colour=0.35, roughness=0.12, seed=5.0)
    fuze = kc.pbr("flashbang_fuze", kc.hex_colour("#74776f"), 0.55, 0.42)
    kc.variation(fuze, scale=0.01, colour=0.25, roughness=0.12, seed=7.0)
    kc.edge_wear(fuze, colour=kc.hex_colour("#bdbfbb"), width=0.0005)
    steel = kc.pbr("flashbang_steel", kc.hex_colour("#b4b6b3"), 1.0, 0.32)
    kc.variation(steel, scale=0.008, colour=0.2, roughness=0.1, seed=9.0)
    return dict(paint=paint, band=band, ink=ink, chalk=chalk, tube=tube, fuze=fuze, steel=steel)


FUZE_PROFILE = [(0, 0.1065), (0.0183, 0.1065), (0.0185, 0.1075), (0.0185, 0.1100), (0.0170, 0.1112),
                (R_HEAD, 0.1120), (R_HEAD, 0.1246), (0.0148, 0.1254), (0.0148, FUZE_TOP - 0.0010),
                (0.0140, FUZE_TOP), (0, FUZE_TOP)]
FUZE_PROFILE_HIGH = FUZE_PROFILE[:6] + [(R_HEAD, 0.1135), (0.0149, 0.1138), (0.0149, 0.1148),
                                         (R_HEAD, 0.1151)] + FUZE_PROFILE[6:]

LEVER_THICK = 0.0014
LEVER_HALF_WIDTH = 0.0058
LEVER_R_HEAD = R_HEAD + LEVER_THICK / 2 - 0.0002
LEVER_R_BODY = R_BODY + LEVER_THICK / 2 - 0.0001
LEVER_TOP_Y = FUZE_TOP + LEVER_THICK / 2 - 0.0002
LEVER_PATH = [(0.0040, LEVER_TOP_Y), (0.0105, LEVER_TOP_Y), (0.0140, LEVER_TOP_Y - 0.0002),
              (0.0154, LEVER_TOP_Y - 0.0010), (LEVER_R_HEAD, LEVER_TOP_Y - 0.0026),
              (LEVER_R_HEAD, 0.1170), (LEVER_R_BODY, 0.1090), (LEVER_R_BODY, 0.0480),
              (LEVER_R_BODY + 0.0012, 0.0442), (LEVER_R_BODY + 0.0030, 0.0416),
              (LEVER_R_BODY + 0.0048, 0.0402), (LEVER_R_BODY + 0.0064, 0.0398)]
HINGE_Y = 0.1190

RING_X = 0.0215
RING_CENTRE = (RING_X, PIN_Y, -RING_MAJOR)
EYE_MAJOR, EYE_MINOR = 0.0032, 0.0008
SPOON_TIP = (0.0, LEVER_PATH[-1][1], LEVER_PATH[-1][0])
HAND = (0.0, BODY_TOP / 2, 0.0)
SPOON_PIVOT = (0.0, HINGE_Y, LEVER_R_HEAD - 0.0010)
PIN_PIVOT = (0.0, PIN_Y, 0.0)
LOW_TRIS = (1500, 3000)


def build_fittings(m, detail):
    hi = detail == "high"
    parts = []
    seg_fuze = 64 if hi else 20
    fuze = kc.lathe("fuze", FUZE_PROFILE_HIGH if hi else FUZE_PROFILE, segments=seg_fuze, mat=m["fuze"])
    parts.append(fuze)

    lever = swept_strip("lever", LEVER_PATH, LEVER_THICK, LEVER_HALF_WIDTH, 7, m["steel"])
    parts.append(lever)
    parts.append(kc.cylinder("hinge", 0.0014, 0.0150, centre=(0, HINGE_Y, LEVER_R_HEAD - 0.0010), axis="X",
                             segments=12 if hi else 6, mat=m["steel"]))

    eye_x = RING_X - EYE_MAJOR
    length = eye_x + 0.0012
    for k, dz in enumerate((-0.00085, 0.00085)):
        prong = kc.cylinder("pin_%d" % k, 0.0008, length, centre=(eye_x - length / 2, PIN_Y, dz), axis="X",
                            segments=12 if hi else 5, mat=m["steel"])
        parts.append(prong)
    parts.append(kc.torus("pin_eye", EYE_MAJOR, EYE_MINOR, centre=(RING_X, PIN_Y, 0.0), axis="Y",
                          major_segments=24 if hi else 12, minor_segments=8 if hi else 4, mat=m["steel"]))
    parts.append(kc.torus("ring", RING_MAJOR, RING_MINOR, centre=RING_CENTRE, axis="X",
                          major_segments=40 if hi else 16, minor_segments=10 if hi else 5, mat=m["steel"]))

    base_z = -0.0192
    parts.append(kc.cylinder("pin2", 0.0009, 0.0045, centre=(0, PIN2_Y, -0.0170), axis="Z",
                             segments=12 if hi else 5, mat=m["steel"]))
    apex = (0.0, PIN2_Y, base_z)
    top = (0.0, PIN2_Y + 0.0085, base_z - 0.0105)
    bottom = (0.0, PIN2_Y - 0.0085, base_z - 0.0105)
    for k, (a, b) in enumerate(((apex, top), (top, bottom), (bottom, apex))):
        parts.append(bar("tri_%d" % k, a, b, 0.0010, 10 if hi else 5, m["steel"]))
    return parts


def build_high(m):
    high = []
    body = perforated_body("hi_body", 96, 12, m["paint"], grooves=True)
    kc.bevel(body, 0.0004, segments=2, angle=35)
    high.append(body)

    high.append(kc.cylinder("hi_band", R_BODY + 0.0003, BAND[1] - BAND[0], centre=(0, sum(BAND) / 2, 0),
                            segments=96, mat=m["band"]))
    high.append(wrap_text("hi_text_band", "STUN", 0.0050, math.radians(122), sum(BAND) / 2 + 0.0021,
                          R_BODY + 0.0003, 0.0004, m["ink"]))
    high.append(wrap_text("hi_text_lot", "M84  07-24", 0.0036, math.radians(122), sum(BAND) / 2 - 0.0026,
                          R_BODY + 0.0003, 0.0004, m["ink"]))
    high.append(wrap_text("hi_text_low", "STUN GRENADE", 0.0050, math.radians(128), 0.0150,
                          R_BODY, 0.0004, m["chalk"]))

    tube = fluted_tube("hi_tube", 144, m["tube"])
    kc.smooth_by_angle(tube, 50.0)
    kc.bevel(tube, 0.0003, segments=1, angle=60)
    high.append(tube)

    for part in build_fittings(m, "high"):
        kc.bevel(part, 0.0002, segments=2, angle=35)
        high.append(part)
    return high


def set_attr(obj, name, value):
    attr = obj.data.attributes.new(name=name, type="INT", domain="FACE")
    attr.data.foreach_set("value", [value] * len(obj.data.polygons))


def piece_of(name):
    name = name.split(".")[0]
    if name == "lever":
        return 1
    if name.startswith(("pin", "ring", "tri_")):
        return 2
    return 0


def build_low():
    parts = [perforated_body("lo_body", 64, 6, cavity_segments=32)]
    parts.append(kc.cylinder("lo_tube", R_TUBE, TUBE_TOP - TUBE_BOTTOM, centre=(0, (TUBE_TOP + TUBE_BOTTOM) / 2, 0),
                             segments=20))
    parts += build_fittings({k: None for k in ("fuze", "steel")}, "low")
    for part in parts:
        set_attr(part, "piece", piece_of(part.name))
    low = kc.join(parts, NAME + "_low")
    triangulate(low)
    low.data.materials.clear()
    kc.smooth_by_angle(low, 35.0)
    return low


def moving_parts_mask(low, size, grow):
    import numpy as np
    mesh = low.data
    uv = mesh.uv_layers.active.data
    piece = mesh.attributes["piece"].data
    mask = np.zeros((size, size), dtype=bool)
    for tri in mesh.loop_triangles:
        if piece[tri.polygon_index].value == 0:
            continue
        pts = np.array([[uv[l].uv.x * size, uv[l].uv.y * size] for l in tri.loops])
        x0, y0 = np.floor(pts.min(axis=0)).astype(int)
        x1, y1 = np.ceil(pts.max(axis=0)).astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size - 1), min(y1, size - 1)
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = pts
        det = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(det) < 1e-12:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / det
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / det
        inside = (w0 >= -0.02) & (w1 >= -0.02) & (1 - w0 - w1 >= -0.02)
        mask[y0:y1 + 1, x0:x1 + 1] |= inside
    for _ in range(grow):
        grown = mask.copy()
        grown[1:] |= mask[:-1]
        grown[:-1] |= mask[1:]
        grown[:, 1:] |= mask[:, :-1]
        grown[:, :-1] |= mask[:, 1:]
        mask = grown
    return mask


def bake_in_two_passes(low, high, size, margin=4):
    import numpy as np
    still = [o for o in high if piece_of(o.name) == 0]
    moving = [o for o in high if piece_of(o.name) != 0]
    images = kc.bake_high_to_low(low, still, NAME, size=size, extrusion=0.0015, max_ray_distance=0.003,
                                 margin=margin)
    body_material = low.data.materials[0]
    second = kc.bake_high_to_low(low, moving, NAME + "_moving", size=size, extrusion=0.0015,
                                 max_ray_distance=0.003, margin=margin)
    mask = moving_parts_mask(low, size, margin)
    flat = mask.reshape(-1)
    for key, image in images.items():
        mine = np.empty(size * size * 4, dtype=np.float32)
        theirs = np.empty(size * size * 4, dtype=np.float32)
        image.pixels.foreach_get(mine)
        second[key].pixels.foreach_get(theirs)
        mine = mine.reshape(-1, 4)
        mine[flat] = theirs.reshape(-1, 4)[flat]
        image.pixels.foreach_set(mine.reshape(-1))
        image.update()
        image.pack()
    stray = low.data.materials[0]
    low.data.materials.clear()
    low.data.materials.append(body_material)
    bpy.data.materials.remove(stray)
    for image in second.values():
        bpy.data.images.remove(image)
    print("flashbang: spoon and pin cover %.1f%% of the sheet" % (100.0 * flat.mean()))
    return images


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
    p = kc.game(*pivot)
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


def make_sockets():
    expected = {}
    shifted = lambda p: tuple(c - h for c, h in zip(p, HAND))
    hand, axes = orientation("socket.hand", HAND, (0, 1, 0), (0, 0, 1))
    expected["socket.hand"] = ((0.0, 0.0, 0.0), axes)
    pin, axes = orientation("socket.pin", RING_CENTRE, (1, 0, 0), (0, 0, 1))
    expected["socket.pin"] = (shifted(RING_CENTRE), axes)
    (r0, y0), (r1, y1) = LEVER_PATH[-2], LEVER_PATH[-1]
    length = math.hypot(r1 - r0, y1 - y0)
    tangent = (0.0, (y1 - y0) / length, (r1 - r0) / length)
    normal = (0.0, (r1 - r0) / length, -(y1 - y0) / length)
    spoon, axes = orientation("socket.spoon", SPOON_TIP, tangent, normal)
    expected["socket.spoon"] = (shifted(SPOON_TIP), axes)
    return {"hand": hand, "pin": pin, "spoon": spoon}, expected


def export_glb(body, spoon, pin, sockets):
    hand = sockets["hand"]
    shift = Matrix.Translation(-hand.matrix_world.translation)
    bpy.context.view_layer.update()

    def move(matrix):
        body.data.transform(matrix)
        for obj in (spoon, pin, hand):
            obj.location = (matrix @ Matrix.Translation(obj.location)).translation
        bpy.context.view_layer.update()

    path = os.path.join(kc.KIT_DIR, NAME + ".glb")
    os.makedirs(kc.KIT_DIR, exist_ok=True)
    move(shift)
    try:
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for o in [body, spoon, pin] + list(sockets.values()):
            o.select_set(True)
        bpy.ops.export_scene.gltf(
            filepath=path, export_format="GLB", use_selection=True, export_apply=True,
            export_yup=True, export_image_format="AUTO", export_materials="EXPORT",
            export_extras=True, export_cameras=False, export_lights=False, export_animations=False)
    finally:
        move(shift.inverted())
    print("flashbang: wrote %s (%d bytes, origin on socket.hand)" % (path, os.path.getsize(path)))
    return path


def verify_glb(path, expected):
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
        raise SystemExit("flashbang: GLB check failed: " + "; ".join(problems))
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
    if problems:
        raise SystemExit("flashbang: GLB check failed: " + "; ".join(problems))
    tri_counts = {}
    for name in meshes:
        mesh = doc["meshes"][nodes[by_name[name]]["mesh"]]
        tri_counts[name] = sum(doc["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
        if not tri_counts[name]:
            problems.append("%s has no triangles" % name)
    total = sum(tri_counts.values())
    if not LOW_TRIS[0] <= total <= LOW_TRIS[1]:
        problems.append("%d triangles outside %s" % (total, LOW_TRIS))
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
    materials = {doc["meshes"][nodes[by_name[n]]["mesh"]]["primitives"][0].get("material") for n in meshes}
    if len(materials) != 1 or None in materials:
        problems.append("the meshes do not share one material: %s" % sorted(map(str, materials)))
    if problems:
        raise SystemExit("flashbang: GLB check failed: " + "; ".join(problems))
    print("flashbang: GLB check passed: %s tris, sockets at %s mm (origin on socket.hand)" % (
        tri_counts, {n: tuple(round(c * 1000, 2) for c in world(by_name[n]).translation) for n in expected}))
    print("flashbang: node origins (world, mm, file frame): %s" % {
        n: tuple(round(c * 1000, 2) for c in world(by_name[n]).translation) for n in meshes})


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    args = parser.parse_args(argv)

    kc.reset_scene()
    m = materials()
    high = build_high(m)
    low = build_low()
    sockets, expected = make_sockets()

    print("flashbang: low %d tris, high %d tris, %s mm (x/y/z)" % (kc.tris([low]), kc.tris(high),
                                                                    kc.dimensions_mm([low])))
    kc.render_iteration(NAME, args.tag, high)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low], sockets=True)

    if not args.bake:
        return

    unwrap_low(low, 1024)
    bake_in_two_passes(low, high, 1024)
    body, spoon, pin = split_low(low)
    set_pivot(spoon, SPOON_PIVOT)
    set_pivot(pin, PIN_PIVOT)
    adopt(spoon, body)
    adopt(pin, body)
    adopt(sockets["hand"], body)
    adopt(sockets["pin"], pin)
    adopt(sockets["spoon"], spoon)
    sockets["attach"] = kc.carry_socket(body, spoon, [body, spoon, pin])
    bpy.context.view_layer.update()
    for obj in (body, spoon, pin):
        print("flashbang: %s %d tris" % (obj.name, kc.tris([obj])))

    result = kc.qa([body, spoon, pin])
    print("flashbang: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("flashbang: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("flashbang: QA warning %s" % line)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
    path = export_glb(body, spoon, pin, sockets)
    verify_glb(path, expected)
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [body, spoon, pin])
    print("flashbang: low %d tris, %s mm" % (kc.tris([body, spoon, pin]), kc.dimensions_mm([body, spoon, pin])))
    if not result["pass"]:
        raise SystemExit("flashbang: QA failed")


main()
