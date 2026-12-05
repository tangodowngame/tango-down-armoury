import argparse
import json
import math
import os
import struct
import sys

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))

NAME = "frag_nato"
MM = 0.001
BALL = 31.75
COLLAR_R = 11.2
NECK_R = 10.0
NECK_Y = (32.0, 50.0)
HOUSING_R = 8.5
CAP_Y = 55.6
LEVER_GAP = 0.45
LEVER_THICK = 1.2
HEAD_Y = CAP_Y + 0.5
LEVER_Z = 11.9
HEAD_HW = 11.7
STRIP_HW = 9.0
EAR_X = (10.5, 11.7)
EAR_Z = 2.0
EAR_TOP = HEAD_Y
PIN_Y = 47.0
EYE_X = 17.5
RING_MAJOR = 14.0
RING_MINOR = 1.4
RING_X = EYE_X + RING_MAJOR
RING_TILT = 40.0
CLIP_Y = (38.0, 43.4)
SPOON_PIVOT = (0.0, HEAD_Y + LEVER_THICK / 2, 0.0)
PIN_PIVOT = (0.0, PIN_Y, 0.0)
TEXT_AZIMUTH = 100.0
LOW_TRIS = (1500, 3000)
CROWN = 60.0


def g(x, y, z):
    return kc.game(x * MM, y * MM, z * MM)


def link(name, bm, mat=None):
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    if mat is not None:
        mesh.materials.append(mat)
    return obj


def set_attr(obj, name, value, kind="INT"):
    attr = obj.data.attributes.new(name=name, type=kind, domain="FACE")
    attr.data.foreach_set("value", [value] * len(obj.data.polygons))


def sweep(name, sections, mat=None):
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in loop] for loop in sections]
    count = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(count):
            j = (i + 1) % count
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring in (rings[0], rings[-1]):
        bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    return link(name, bm, mat)


def chaikin(points, rounds, closed=False):
    for _ in range(rounds):
        cut = [] if closed else [points[0]]
        pairs = list(zip(points, points[1:] + points[:1])) if closed else list(zip(points, points[1:]))
        for a, b in pairs:
            cut += [a * 0.75 + b * 0.25, a * 0.25 + b * 0.75]
        if not closed:
            cut.append(points[-1])
        points = cut
    return points


def normals_of(points):
    out = []
    for i in range(len(points)):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        d = (b - a).normalized()
        out.append(Vector((-d.y, d.x)))
    return out


def circle(centre, axis_u, axis_v, radius, count):
    return [centre + (axis_u * math.cos(2 * math.pi * i / count)
                      + axis_v * math.sin(2 * math.pi * i / count)) * radius for i in range(count)]


def rod(name, a, b, radius, count, mat=None):
    pa, pb = g(*a), g(*b)
    axis = (pb - pa).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    return sweep(name, [circle(pa, u, v, radius * MM, count), circle(pb, u, v, radius * MM, count)], mat)


def ring_torus(name, major, minor, centre, hole, major_segments, minor_segments, mat=None):
    axis = kc.game(*Vector(hole).normalized()).normalized()
    turn = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    place = Matrix.Translation(g(*centre)) @ turn
    bm = bmesh.new()
    verts = []
    for i in range(major_segments):
        a = 2 * math.pi * i / major_segments
        row = []
        for j in range(minor_segments):
            b = 2 * math.pi * j / minor_segments
            r = (major + minor * math.cos(b)) * MM
            row.append(bm.verts.new(place @ Vector((r * math.cos(a), r * math.sin(a), minor * MM * math.sin(b)))))
        verts.append(row)
    for i in range(major_segments):
        for j in range(minor_segments):
            i2, j2 = (i + 1) % major_segments, (j + 1) % minor_segments
            bm.faces.new((verts[i][j], verts[i2][j], verts[i2][j2], verts[i][j2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return link(name, bm, mat)


def smooth(obj):
    obj.data.shade_smooth()
    return obj


def _noise_mask(nt, scale, threshold, seed, softness=14.0):
    coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.noise_dimensions = "4D"
    noise.inputs["Scale"].default_value = 1.0 / scale
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["W"].default_value = seed
    nt.links.new(coord.outputs["Object"], noise.inputs["Vector"])
    over = kc._math(nt, "SUBTRACT", noise.outputs["Fac"], threshold)
    return kc._math(nt, "MULTIPLY", over, softness, clamp=True)


def chips(mat, colour, metallic, roughness, scale=0.005, threshold=0.66, seed=3.0):
    nt, shader = mat.node_tree, kc._principled(mat)
    mask = _noise_mask(nt, scale, threshold, seed)
    _, base = kc._mix(nt, "RGBA", mask, kc._current(shader, "Base Color"), tuple(colour) + (1.0,))
    nt.links.new(base, shader.inputs["Base Color"])
    _, metal = kc._mix(nt, "FLOAT", mask, kc._current(shader, "Metallic"), metallic)
    nt.links.new(metal, shader.inputs["Metallic"])
    _, rough = kc._mix(nt, "FLOAT", mask, kc._current(shader, "Roughness"), roughness)
    nt.links.new(rough, shader.inputs["Roughness"])


def band(mat, colour, low_y, high_y):
    nt, shader = mat.node_tree, kc._principled(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
    height = sep.outputs["Z"]
    mask = kc._math(nt, "MULTIPLY", kc._math(nt, "GREATER_THAN", height, low_y),
                    kc._math(nt, "LESS_THAN", height, high_y))
    _, out = kc._mix(nt, "RGBA", mask, kc._current(shader, "Base Color"), tuple(colour) + (1.0,))
    nt.links.new(out, shader.inputs["Base Color"])


def materials():
    od = kc.hex_colour("#4a5230")
    yellow = kc.hex_colour("#d2a800")
    body = kc.pbr("od_paint", od, 0.0, 0.55)
    band(body, yellow, 0.0200, 0.0240)
    kc.variation(body, scale=0.014, colour=0.22, roughness=0.12, seed=1.3)
    chips(body, (0.30, 0.30, 0.29), 0.9, 0.5)
    kc.bump(body, "noise", pitch=0.0012, depth=0.00007)

    lettering = kc.pbr("stencil_yellow", kc.hex_colour("#cfa92a"), 0.0, 0.6)
    kc.variation(lettering, scale=0.004, colour=0.3, roughness=0.1, seed=7.0)

    dark = kc.pbr("fuze_parkerised", kc.hex_colour("#2c2f29"), 0.6, 0.6)
    kc.variation(dark, scale=0.01, colour=0.3, roughness=0.12, seed=4.0)
    kc.bump(dark, "noise", pitch=0.0005, depth=0.00012)
    kc.edge_wear(dark, colour=(0.45, 0.45, 0.44), width=0.0005, roughness=0.4)

    steel = kc.pbr("zinc_steel", kc.hex_colour("#a9acaa"), 1.0, 0.32)
    kc.variation(steel, scale=0.006, colour=0.2, roughness=0.1, seed=9.0)
    kc.edge_wear(steel, colour=(0.8, 0.8, 0.8), width=0.0004, roughness=0.25)
    return dict(body=body, text=lettering, dark=dark, steel=steel)


def fuze_high(name, mat=None):
    segments = 72
    root, crest, pitch, y0, y1 = 9.4, NECK_R, 1.8, NECK_Y[0], 38.0
    rows = [(29.0, lambda th: COLLAR_R), (y0, lambda th: COLLAR_R)]
    steps = int(round((y1 - y0) / pitch * 10))
    for k in range(steps + 1):
        y = y0 + (y1 - y0) * k / steps

        def helix(th, y=y):
            f = ((y - y0) / pitch - th / (2 * math.pi)) % 1.0
            return root + (crest - root) * (1 - abs(2 * f - 1))
        rows.append((y, helix))
    rows += [
        (y1, lambda th: NECK_R), (NECK_Y[1], lambda th: NECK_R),
        (NECK_Y[1], lambda th: HOUSING_R), (CAP_Y, lambda th: HOUSING_R),
    ]
    bm = bmesh.new()
    bottom = bm.verts.new(g(0, rows[0][0], 0))
    rings = []
    for y, fn in rows:
        rings.append([bm.verts.new(g(fn(2 * math.pi * i / segments) * math.cos(2 * math.pi * i / segments), y,
                                     fn(2 * math.pi * i / segments) * math.sin(2 * math.pi * i / segments)))
                      for i in range(segments)])
    top = bm.verts.new(g(0, CAP_Y, 0))
    for i in range(segments):
        j = (i + 1) % segments
        bm.faces.new((bottom, rings[0][j], rings[0][i]))
        bm.faces.new((top, rings[-1][i], rings[-1][j]))
    for a, b in zip(rings, rings[1:]):
        for i in range(segments):
            j = (i + 1) % segments
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    degenerate = [f for f in bm.faces if f.calc_area() < 1e-14]
    if degenerate:
        bmesh.ops.delete(bm, geom=degenerate, context="FACES")
    return link(name, bm, mat)


def zipper(bm, ring_a, ring_b, tag=None):
    na, nb = len(ring_a), len(ring_b)
    made = []
    if na == nb:
        for i in range(na):
            j = (i + 1) % na
            made.append(bm.faces.new((ring_a[i], ring_a[j], ring_b[j], ring_b[i])))
    else:
        i = j = 0
        while i < na or j < nb:
            if i < na and (j >= nb or (i + 1) / na <= (j + 1) / nb + 1e-9):
                made.append(bm.faces.new((ring_a[i], ring_a[(i + 1) % na], ring_b[j % nb])))
                i += 1
            else:
                made.append(bm.faces.new((ring_a[i % na], ring_b[(j + 1) % nb], ring_b[j])))
                j += 1
    if tag:
        for f in made:
            tag(f, False)
    return made


def body_low():
    bm = bmesh.new()
    ball_layer = bm.faces.layers.int.new("ball")

    def tag(face, is_ball):
        face[ball_layer] = 1 if is_ball else 0

    sides, fuze_sides, bands = 44, 22, 20
    phi0 = math.asin(COLLAR_R / BALL)

    def ring(count, radius, y):
        return [bm.verts.new(g(radius * math.cos(2 * math.pi * i / count), y,
                               radius * math.sin(2 * math.pi * i / count))) for i in range(count)]

    phis = [phi0 + (math.pi - phi0) * k / (bands + 1) for k in range(bands + 1)]
    rings = [ring(sides, BALL * math.sin(p), BALL * math.cos(p)) for p in phis]
    pole = bm.verts.new(g(0, -BALL, 0))
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            tag(bm.faces.new((a[i], a[j], b[j], b[i])), True)
    for i in range(sides):
        tag(bm.faces.new((rings[-1][i], rings[-1][(i + 1) % sides], pole)), True)

    collar_top = ring(fuze_sides, COLLAR_R, NECK_Y[0])
    zipper(bm, rings[0], collar_top, tag)
    neck_bottom = ring(fuze_sides, NECK_R, NECK_Y[0])
    zipper(bm, collar_top, neck_bottom, tag)
    neck_top = ring(fuze_sides, NECK_R, NECK_Y[1])
    zipper(bm, neck_bottom, neck_top, tag)
    housing_bottom = ring(fuze_sides, HOUSING_R, NECK_Y[1])
    zipper(bm, neck_top, housing_bottom, tag)
    housing_top = ring(fuze_sides, HOUSING_R, CAP_Y)
    zipper(bm, housing_bottom, housing_top, tag)
    centre = bm.verts.new(g(0, CAP_Y, 0))
    for i in range(fuze_sides):
        tag(bm.faces.new((housing_top[i], housing_top[(i + 1) % fuze_sides], centre)), False)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    obj = link("body_lo", bm)
    set_attr(obj, "dens", 1.3, "FLOAT")
    return obj


def bezier(p0, p1, p2, p3, t):
    u = 1 - t
    return p0 * (u ** 3) + p1 * (3 * u * u * t) + p2 * (3 * u * t * t) + p3 * (t ** 3)


def lever_path(hi):
    inner = BALL + LEVER_GAP
    bend, vertical_end = 3.5, 40.0
    n_bend = 8 if hi else 2
    n_bez = 8 if hi else 3
    pts = [Vector((-6.0, HEAD_Y)), Vector((LEVER_Z - bend, HEAD_Y))]
    for i in range(1, n_bend + 1):
        t = (math.pi / 2) * i / n_bend
        pts.append(Vector((LEVER_Z - bend + bend * math.sin(t), HEAD_Y - bend + bend * math.cos(t))))
    pts.append(Vector((LEVER_Z, vertical_end)))
    a0 = math.radians(40)
    start, end = pts[-1], Vector((inner * math.sin(a0), inner * math.cos(a0)))
    tangent = Vector((math.cos(a0), -math.sin(a0)))
    c1, c2 = Vector((LEVER_Z, vertical_end - 6.5)), end - tangent * 5.5
    for i in range(1, n_bez):
        pts.append(bezier(start, c1, c2, end, i / n_bez))
    arc = [40, 49, 58, 67, 76, 85, 91.5, 95, 98]
    if hi:
        arc = [40 + 1.5 * k for k in range(0, 38)] + [95, 98]
        arc = sorted(set(a for a in arc if a <= 98))
    for deg in arc:
        a = math.radians(deg)
        pts.append(Vector((inner * math.sin(a), inner * math.cos(a))))
    return pts


def lever_widths(points):
    lengths = [0.0]
    for a, b in zip(points, points[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    total = lengths[-1]
    widths, crowns = [], []
    for s in lengths:
        hw = HEAD_HW - (HEAD_HW - STRIP_HW) * min(1.0, max(0.0, (s - 10.0) / 12.0))
        remaining = total - s
        if remaining < 5.0:
            hw = min(hw, max(4.0, STRIP_HW * math.sqrt(max(0.0, 1 - ((5.0 - remaining) / 5.0) ** 2))))
        widths.append(hw)
        crowns.append(min(1.0, max(0.0, (s - 12.0) / 10.0)))
    return widths, crowns


def lever(name, hi, mat=None):
    points = lever_path(hi)
    widths, crowns = lever_widths(points)
    norms = normals_of(points)
    across = 9 if hi else 3
    crown = CROWN
    sections = []
    for p, n, hw, k in zip(points, norms, widths, crowns):
        outer, inner = [], []
        for i in range(across):
            s = -hw + 2 * hw * i / (across - 1)
            drop = k * (crown - math.sqrt(crown * crown - s * s))
            for row, off in ((outer, LEVER_THICK - drop), (inner, -drop)):
                row.append(g(s, p.y + n.y * off, p.x + n.x * off))
        sections.append(outer + inner[::-1])
    return sweep(name, sections, mat), points, norms


def ear(name, sign, hi, mat=None):
    outline = [Vector(p) for p in ((-EAR_Z, EAR_TOP), (EAR_Z, EAR_TOP), (EAR_Z, 46.4), (1.2, 44.4),
                                   (-1.2, 44.4), (-EAR_Z, 46.4))]
    if hi:
        outline = chaikin(outline, 2, closed=True)
    x0, x1 = (EAR_X[0] * sign, EAR_X[1] * sign)
    obj = sweep(name, [[g(x, p.y, p.x) for p in outline] for x in (x0, x1)], mat)
    if hi:
        cutter = kc.cylinder(name + "_cut", 1.25 * MM, 8.0 * MM, (sign * 11.1 * MM, PIN_Y * MM, 0.0),
                             axis="X", segments=20)
        mod = obj.modifiers.new("Hole", "BOOLEAN")
        mod.operation, mod.object, mod.solver = "DIFFERENCE", cutter, "EXACT"
        kc.apply_modifiers(obj)
        bpy.data.objects.remove(cutter)
    else:
        bm = bmesh.new()
        bm.from_mesh(obj.data)
        top = [f for f in bm.faces
               if f.normal.z > 0.9 and f.calc_center_median().z > EAR_TOP * MM - 1e-7]
        bmesh.ops.delete(bm, geom=top, context="FACES")
        bm.to_mesh(obj.data)
        bm.free()
    return obj


def clip(name, hi, mat=None):
    rc = 10.75
    crown = CROWN

    def on_neck(deg):
        a = math.radians(deg)
        return Vector((-rc * math.sin(a), rc * math.cos(a)))

    def over(x):
        drop = crown - math.sqrt(crown * crown - x * x)
        return LEVER_Z + LEVER_THICK - drop + 0.5 + 0.55

    left = [on_neck(112), on_neck(78), Vector((-9.95, 11.0)), Vector((-9.55, over(9.55)))]
    mirror = lambda p: Vector((-p.x, p.y))
    top = [Vector((-5.0, over(5.0))), Vector((0.0, over(0.0))), Vector((5.0, over(5.0)))]
    centre = left + top + [mirror(p) for p in reversed(left)]
    path = chaikin(centre, 2) if hi else centre
    norms = normals_of(path)
    sections = []
    for p, n in zip(path, norms):
        loop = []
        for off, y in ((0.55, CLIP_Y[0]), (0.55, CLIP_Y[1]), (-0.55, CLIP_Y[1]), (-0.55, CLIP_Y[0])):
            loop.append(g(p.x + n.x * off, y, p.y + n.y * off))
        sections.append(loop)
    return sweep(name, sections, mat)


def ring_axes():
    tilt = math.radians(RING_TILT)
    return (0.0, math.cos(tilt), -math.sin(tilt)), (0.0, math.sin(tilt), math.cos(tilt))


def pin_parts(hi, mat):
    along, across = ring_axes()
    pin = rod("pin", (-13.5, PIN_Y, 0), (EYE_X - 2.1, PIN_Y, 0), 1.1, 12 if hi else 8, mat)
    eye = ring_torus("pin_eye", 2.3, 0.6, (EYE_X, PIN_Y, 0), along, 32 if hi else 8, 10 if hi else 4, mat)
    ring = ring_torus("pull_ring", RING_MAJOR, RING_MINOR, (RING_X, PIN_Y, 0), across,
                      64 if hi else 28, 14 if hi else 6, mat)
    return [pin, eye, ring]


def lettering(mats):
    made = []
    lines = (("GRENADE HAND", 27.0), ("FRAG  HE  M67", 14.0), ("LOT 07-0412", -12.0))
    extrude = 0.0001
    azimuth = math.radians(TEXT_AZIMUTH)
    for index, (text, lat_deg) in enumerate(lines):
        curve = bpy.data.curves.new("text%d" % index, "FONT")
        curve.body = text
        curve.size = 0.0052
        curve.align_x = "CENTER"
        curve.align_y = "CENTER"
        curve.extrude = extrude
        curve.resolution_u = 4
        holder = bpy.data.objects.new("text%d" % index, curve)
        bpy.context.scene.collection.objects.link(holder)
        bpy.context.view_layer.update()
        mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(holder)
        bpy.data.curves.remove(curve)
        radius = BALL * MM
        lat0 = math.radians(lat_deg)
        for v in mesh.vertices:
            x, y, z = v.co
            phi = x / radius + azimuth
            lat = lat0 + y / radius
            r = radius + z + extrude * 0.35
            direction = (-math.sin(phi) * math.cos(lat), math.sin(lat), -math.cos(phi) * math.cos(lat))
            v.co = kc.game(direction[0] * r, direction[1] * r, direction[2] * r)
        mesh.update()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(mats["text"])
        obj = bpy.data.objects.new("stencil%d" % index, mesh)
        bpy.context.scene.collection.objects.link(obj)
        made.append(obj)
    return made


def build_high(mats):
    body = smooth(kc.sphere("body_hi", BALL * MM, (0, 0, 0), segments=96, rings=48, mat=mats["body"]))
    seam = smooth(kc.torus("seam_hi", (BALL - 0.1) * MM, 0.32 * MM, (0, 0, 0), axis="Y",
                           major_segments=96, minor_segments=8, mat=mats["body"]))
    neck = fuze_high("fuze_hi", mats["dark"])
    kc.smooth_by_angle(neck, 40)
    kc.bevel(neck, 0.0003, 2)
    lev, _, _ = lever("lever_hi", True, mats["dark"])
    kc.smooth_by_angle(lev, 40)
    kc.bevel(lev, 0.0003, 2)
    ears = [ear("ear_hi%d" % i, s, True, mats["dark"]) for i, s in enumerate((1, -1))]
    for e in ears:
        kc.smooth_by_angle(e, 40)
        kc.bevel(e, 0.0002, 2)
    strap = clip("clip_hi", True, mats["steel"])
    kc.smooth_by_angle(strap, 40)
    kc.bevel(strap, 0.00025, 2)
    wire = pin_parts(True, mats["steel"])
    for w in wire:
        kc.smooth_by_angle(w, 50)
    return [body, seam, neck, lev, strap] + ears + wire + lettering(mats)


def build_low():
    body = body_low()
    lev, points, norms = lever("lever_lo", False)
    parts = [(lev, 0.9), (ear("ear_lo0", 1, False), 1.4), (ear("ear_lo1", -1, False), 1.4),
             (clip("clip_lo", False), 1.8)]
    for obj, dens in parts:
        set_attr(obj, "dens", dens, "FLOAT")
    spoon = kc.join([o for o, _ in parts], "spoon_lo")
    wire = pin_parts(False, None)
    for obj, dens in zip(wire, (1.8, 1.6, 1.4)):
        set_attr(obj, "dens", dens, "FLOAT")
    pin = kc.join(wire, "pin_lo")
    for obj, piece in ((body, 0), (spoon, 1), (pin, 2)):
        set_attr(obj, "piece", piece)
    return body, spoon, pin, points


def lat_long_uv(body):
    mesh = body.data
    layer = mesh.uv_layers.new(name="UVMap")
    ball = [d.value for d in mesh.attributes["ball"].data]
    game_pts = [(v.co.x, v.co.z, -v.co.y) for v in mesh.vertices]

    def azimuth(p):
        return math.atan2(-p[0], -p[2])

    rim = [p for p in game_pts if abs(p[0]) + abs(p[2]) > 1e-6 and p[1] < BALL * MM * 0.6]
    seam = azimuth(max(rim, key=lambda p: p[2]))
    for index, poly in enumerate(mesh.polygons):
        if not ball[index]:
            continue
        corners = []
        for li in poly.loop_indices:
            p = game_pts[mesh.loops[li].vertex_index]
            radius = math.sqrt(sum(c * c for c in p))
            lat = math.asin(max(-1.0, min(1.0, p[1] / radius)))
            v = 0.5 + 0.5 * (lat + math.pi / 2) / math.pi
            pole = abs(p[0]) + abs(p[2]) < 1e-6
            u = None if pole else ((azimuth(p) - seam) / (2 * math.pi)) % 1.0
            corners.append([li, u, v, pole])
        real = [c for c in corners if not c[3]]
        interior = [c[1] for c in real if 1e-4 < c[1] < 1 - 1e-4]
        side = sum(interior) / len(interior) if interior else 0.5
        for c in real:
            if c[1] <= 1e-4 or c[1] >= 1 - 1e-4:
                c[1] = 0.0 if side < 0.5 else 1.0
        mean = sum(c[1] for c in real) / len(real)
        for c in corners:
            layer.data[c[0]].uv = (mean if c[3] else c[1], c[2])


def smart_project(obj, wanted):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_mode(type="FACE")
    bpy.ops.mesh.select_all(action="DESELECT")
    bm = bmesh.from_edit_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    for face in bm.faces:
        if wanted(face.index):
            face.select_set(True)
    bmesh.update_edit_mesh(obj.data)
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")


def uv_islands(mesh, polys):
    uv = mesh.uv_layers.active.data
    parent = {p: p for p in polys}

    def find(p):
        while parent[p] != p:
            parent[p] = parent[parent[p]]
            p = parent[p]
        return p

    edges = {}
    for p in polys:
        loops = list(mesh.polygons[p].loop_indices)
        for k, l0 in enumerate(loops):
            l1 = loops[(k + 1) % len(loops)]
            v0, v1 = mesh.loops[l0].vertex_index, mesh.loops[l1].vertex_index
            u0, u1 = uv[l0].uv.copy(), uv[l1].uv.copy()
            if v0 > v1:
                v0, v1, u0, u1 = v1, v0, u1, u0
            edges.setdefault((v0, v1), []).append((p, u0, u1))
    for entries in edges.values():
        for i, (pa, a0, a1) in enumerate(entries):
            for pb, b0, b1 in entries[i + 1:]:
                if (a0 - b0).length < 1e-5 and (a1 - b1).length < 1e-5:
                    parent[find(pa)] = find(pb)
    groups = {}
    for p in polys:
        groups.setdefault(find(p), []).append(p)
    return list(groups.values())


def shelf_pack(sizes, width, height, gutter):
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i][1])
    spots = [None] * len(sizes)
    x = y = row = 0.0
    for i in order:
        w, h = sizes[i]
        if x + w > width:
            x, y, row = 0.0, y + row + gutter, 0.0
        if w > width or y + h > height:
            return None
        spots[i] = (x, y)
        x += w + gutter
        row = max(row, h)
    return spots


def layout_parts(objects, size=1024, pad=4, gutter=7):
    entries = []
    for obj in objects:
        mesh = obj.data
        if not mesh.uv_layers:
            mesh.uv_layers.new(name="UVMap")
        ball = [d.value for d in mesh.attributes["ball"].data] if "ball" in mesh.attributes else None
        wanted = [not (ball and ball[i]) for i in range(len(mesh.polygons))]
        smart_project(obj, lambda i, wanted=wanted: wanted[i])
        dens = [d.value for d in mesh.attributes["dens"].data]
        uv = mesh.uv_layers.active.data
        for polys in uv_islands(mesh, [i for i, w in enumerate(wanted) if w]):
            loops = [l for p in polys for l in mesh.polygons[p].loop_indices]
            us = [uv[l].uv.x * size for l in loops]
            vs = [uv[l].uv.y * size for l in loops]
            area_uv = 0.0
            for p in polys:
                pts = [uv[l].uv * size for l in mesh.polygons[p].loop_indices]
                area_uv += abs(sum(a.x * b.y - b.x * a.y for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
            area_mm = sum(mesh.polygons[p].area for p in polys) * 1e6
            current = math.sqrt(area_uv / max(area_mm, 1e-9))
            weight = sum(dens[p] for p in polys) / len(polys)
            entries.append((obj, polys, weight, current, (min(us), min(vs)), (max(us) - min(us), max(vs) - min(vs))))
    width, height = size - 2 * pad, size / 2 - 2 * pad

    def sizes_at(density):
        return [(e[5][0] * density * e[2] / e[3], e[5][1] * density * e[2] / e[3]) for e in entries]

    lo, hi = 0.5, 12.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if shelf_pack(sizes_at(mid), width, height, gutter) is None:
            hi = mid
        else:
            lo = mid
    density = lo
    spots = shelf_pack(sizes_at(density), width, height, gutter)
    for (obj, polys, weight, current, origin, extent), (sx, sy) in zip(entries, spots):
        factor = density * weight / current
        uv = obj.data.uv_layers.active.data
        for p in polys:
            for l in obj.data.polygons[p].loop_indices:
                px = (uv[l].uv.x * size - origin[0]) * factor + pad + sx
                py = (uv[l].uv.y * size - origin[1]) * factor + pad + sy
                uv[l].uv = (px / size, py / size)
    print("kit: parts packed at %.2f px/mm (times weight) in %d islands" % (density, len(entries)))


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


def set_pivot(obj, pivot_mm):
    p = g(*pivot_mm)
    obj.data.transform(Matrix.Translation(-p))
    obj.location = p


def orientation(name, location_mm, y_axis, z_axis):
    y = Vector(y_axis).normalized()
    z = Vector(z_axis).normalized()
    x = y.cross(z)
    basis = Matrix((kc.game(*x).normalized(), kc.game(*(-z)).normalized(), kc.game(*y).normalized())).transposed()
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.01
    bpy.context.scene.collection.objects.link(empty)
    empty.matrix_world = Matrix.Translation(g(*location_mm)) @ basis.to_4x4()
    return empty, (x, y, z)


def spoon_tip():
    a = math.radians(98)
    inner = BALL + LEVER_GAP + LEVER_THICK / 2
    location = (0.0, inner * math.cos(a), inner * math.sin(a))
    tangent = (0.0, -math.sin(a), math.cos(a))
    normal = (0.0, math.cos(a), math.sin(a))
    return location, tangent, normal


def make_sockets():
    expected = {}
    hand, axes = orientation("socket.hand", (0, 0, 0), (0, 1, 0), (0, 0, 1))
    expected["socket.hand"] = ((0, 0, 0), axes)
    along, across = ring_axes()
    pin, axes = orientation("socket.pin", (RING_X, PIN_Y, 0), (1, 0, 0), across)
    expected["socket.pin"] = ((RING_X * MM, PIN_Y * MM, 0.0), axes)
    location, tangent, normal = spoon_tip()
    spoon, axes = orientation("socket.spoon", location, tangent, normal)
    expected["socket.spoon"] = (tuple(c * MM for c in location), axes)
    return {"hand": hand, "pin": pin, "spoon": spoon}, expected


def adopt(child, parent):
    bpy.context.view_layer.update()
    world = child.matrix_world.copy()
    child.parent = parent
    child.matrix_parent_inverse = Matrix.Identity(4)
    child.matrix_world = world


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
    problems = []
    for name in (NAME, NAME + ".spoon", NAME + ".pin", "socket.hand", "socket.pin", "socket.spoon"):
        if name not in by_name:
            problems.append("node %s is missing" % name)
    if problems:
        raise SystemExit("kit: GLB check failed: " + "; ".join(problems))
    for name in (NAME + ".spoon", NAME + ".pin"):
        if parent.get(by_name[name]) != by_name[NAME]:
            problems.append("%s is not a child of %s" % (name, NAME))
    for name in (NAME, NAME + ".spoon", NAME + ".pin"):
        if "mesh" not in nodes[by_name[name]]:
            problems.append("%s has no mesh" % name)
    tri_counts = {}
    for name in (NAME, NAME + ".spoon", NAME + ".pin"):
        mesh = doc["meshes"][nodes[by_name[name]]["mesh"]]
        tri_counts[name] = sum(doc["accessors"][p["indices"]]["count"] // 3 for p in mesh["primitives"])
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
    if problems:
        raise SystemExit("kit: GLB check failed: " + "; ".join(problems))
    print("kit: GLB check passed: %s tris, sockets at %s" % (
        tri_counts, {n: tuple(round(c * 1000, 2) for c in world(by_name[n]).translation) for n in expected}))


def report(result):
    print("kit: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("kit: QA error: %s" % line)
    for line in result["warnings"]:
        print("kit: QA warning: %s" % line)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the low meshes, unbaked")
    parser.add_argument("--tag", default="v6")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

    kc.reset_scene()
    kc.VIEWS["lever"] = ((0.55, -0.35, -0.75), (0, 1, 0))
    kc.VIEWS["text"] = ((0.95, -0.3, -0.2), (0, 1, 0))

    mats = materials()
    high = build_high(mats)
    body, spoon, pin, lever_points = build_low()
    lat_long_uv(body)
    layout_parts([body, spoon, pin])
    sockets, expected = make_sockets()

    for obj in (body, spoon, pin):
        print("kit: %s %d tris" % (obj.name, kc.tris([obj])))
    low_total = kc.tris([body, spoon, pin])
    print("kit: %s low %d tris, %s mm" % (NAME, low_total, kc.dimensions_mm([body, spoon, pin])))
    if not LOW_TRIS[0] <= low_total <= LOW_TRIS[1] - 100:
        raise SystemExit("kit: %d tris leaves less than 100 under the budget" % low_total)
    kc.render_iteration(NAME, args.tag, high)
    if args.low and not args.bake:
        kc.render_iteration(NAME, args.tag + "-low", [body, spoon, pin], sockets=True)
    if not args.bake:
        return

    low = kc.join([body, spoon, pin], NAME + "_bake")
    kc.smooth_by_angle(low, 62.0)
    kc.bake_high_to_low(low, high, NAME, extrusion=0.00028, max_ray_distance=0.0013, margin=3)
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

    result = kc.qa([body, spoon, pin])
    report(result)
    path = export_glb([body, spoon, pin])
    verify_glb(path, expected)
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [body, spoon, pin])
    if not result["pass"]:
        raise SystemExit("kit: QA failed")


main()
