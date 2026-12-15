import argparse
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))
import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))

NAME = "binoculars"

CENTRE_Y = 33.0


def gm(x, y, z):
    return kc.game(x / 1000.0, (y + CENTRE_Y) / 1000.0, z / 1000.0)


def metres(v):
    return v / 1000.0


BARREL = [
    (-84.0, 44.0, 0.0, 27.2, 27.0, 2.0),
    (-52.0, 44.0, 0.0, 27.8, 28.8, 2.1),
    (-42.0, 44.0, 0.0, 29.0, 31.0, 2.4),
    (-32.0, 44.0, 0.0, 30.4, 32.6, 2.6),
    (-8.0, 44.0, 0.0, 31.0, 33.0, 2.7),
    (16.0, 44.0, 0.0, 30.5, 33.0, 2.7),
    (36.0, 44.0, 0.0, 28.5, 31.0, 2.5),
    (66.0, 44.0, 0.0, 23.0, 24.0, 2.05),
    (72.0, 44.0, 0.0, 22.0, 22.0, 2.0),
]

HOOD_R, HOOD_Z = 24.5, -84.0
R_BORE, R_GLASS = 21.5, 20.3
LENS_EDGE_Z, LENS_SAG = -78.0, 1.6
STEP_Z = -81.0
HOOD_FRONT = -90.0

EYE_START = 72.0
EYE_REAR = 90.0
EYECUP = [(22.0, 72.0), (21.2, 79.0), (22.8, 87.0), (22.4, 90.0), (19.0, 90.0),
          (18.2, 89.2), (18.0, 79.0)]
EYE_LENS = [(18.0, 79.0), (0.0, 80.1)]

BRIDGE_RAW = [(-80.0, 27.0, 13.0, -13.0), (-60.0, 28.0, 14.0, -17.0), (-20.0, 26.0, 13.0, -19.0),
              (20.0, 25.0, 11.0, -19.0), (50.0, 24.0, 9.5, -16.0), (68.0, 24.5, 9.0, -13.0)]
BRIDGE = [(z, 0.0, (top + bottom) / 2, hw, (top - bottom) / 2, 3.0) for z, hw, top, bottom in BRIDGE_RAW]

EMIT_R, EMIT_BORE, EMIT_REAR = 14.0, 11.2, -74.0
EMIT_LENS_EDGE_Z, EMIT_LENS_SAG = -84.0, 1.2

WHEEL = dict(x=0.0, y=14.0, z=-22.0, r=12.0, width=20.0)
PLATE = dict(x=44.0, z=-27.0, width=24.0, length=42.0, bottom=28.0, top=37.0)
BUTTONS = ((44.0, -37.0, 7.0, 6.2, 42.0), (44.0, -14.0, 5.5, 4.9, 41.5))
LUG_Z = 66.0


def spow(value, exponent):
    return math.copysign(abs(value) ** exponent, value) if value else 0.0


def catmull(p0, p1, p2, p3, t):
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def densify(stations, k):
    if k <= 1:
        return list(stations)
    out, n = [], len(stations)
    for i in range(n - 1):
        p = [stations[max(i - 1, 0)], stations[i], stations[i + 1], stations[min(i + 2, n - 1)]]
        for s in range(k):
            t = s / k
            row = [stations[i][0] + (stations[i + 1][0] - stations[i][0]) * t]
            row += [catmull(*(q[c] for q in p), t) for c in range(1, len(stations[0]))]
            out.append(tuple(row))
    out.append(stations[-1])
    return out


DENSE_BARREL = densify(BARREL, 8)


def section_at(z, stations=None):
    stations = stations or DENSE_BARREL
    for a, b in zip(stations, stations[1:]):
        if a[0] <= z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0]) if b[0] > a[0] else 0.0
            return tuple(a[i] + (b[i] - a[i]) * t for i in range(1, 6))
    end = stations[0] if z < stations[0][0] else stations[-1]
    return end[1:]


def top_y(side, x, z):
    cx, cy, rx, ry, n = section_at(z)
    u = min(abs(abs(x) - cx) / rx, 1.0)
    return cy + ry * (1.0 - u ** n) ** (1.0 / n)


def ring(bm, side, station, segments, start=0.0, end=None):
    z, cx, cy, rx, ry, n = station
    out = []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        x = cx + rx * spow(math.cos(a), 2.0 / n)
        y = cy + ry * spow(math.sin(a), 2.0 / n)
        out.append(bm.verts.new(gm(side * x, y, z)))
    return out


def connect(bm, a, b):
    if len(a) == 1 and len(b) == 1:
        return []
    count = max(len(a), len(b))
    faces = []
    for i in range(count):
        j = (i + 1) % count
        pick = lambda r, k: r[k if len(r) > 1 else 0]
        face = list(dict.fromkeys([pick(a, i), pick(a, j), pick(b, j), pick(b, i)]))
        if len(face) >= 3:
            faces.append(bm.faces.new(face))
    return faces


def loft(bm, side, stations, segments):
    rings = [ring(bm, side, st, segments) for st in stations]
    for a, b in zip(rings, rings[1:]):
        connect(bm, a, b)
    return rings


def revolve(bm, side, profile, cx, cy, segments, first=None, last=None, closed=False):
    rings = []
    for k, (r, z) in enumerate(profile):
        if k == 0 and first is not None:
            rings.append(first)
        elif k == len(profile) - 1 and last is not None:
            rings.append(last)
        elif r <= 0:
            rings.append([bm.verts.new(gm(side * cx, cy, z))])
        else:
            rings.append([bm.verts.new(gm(side * (cx + r * math.cos(2 * math.pi * i / segments)),
                                          cy + r * math.sin(2 * math.pi * i / segments), z))
                          for i in range(segments)])
    pairs = list(zip(rings, rings[1:]))
    if closed:
        pairs.append((rings[-1], rings[0]))
    for a, b in pairs:
        connect(bm, a, b)
    return rings


def lens_points(radius, z_edge, sag, steps):
    return [(radius * k / steps, z_edge - sag * (1.0 - (k / steps) ** 2)) for k in range(steps + 1)]


def finish(name, bm, side=1, mat=None):
    if side < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def volume(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    total = 0.0
    for f in bm.faces:
        a, b, c = (v.co for v in f.verts)
        total += a.dot(b.cross(c)) / 6.0
    bm.free()
    return total * 1e9


def cyl(name, r, depth, c, axis, segs, mat=None, r2=None):
    return kc.cylinder(name, metres(r), metres(depth), centre=(metres(c[0]), metres(c[1] + CENTRE_Y), metres(c[2])),
                       axis=axis, segments=segs, mat=mat, radius2=None if r2 is None else metres(r2))


def block(name, size, c, mat=None):
    return kc.box(name, tuple(metres(v) for v in size),
                  centre=(metres(c[0]), metres(c[1] + CENTRE_Y), metres(c[2])), mat=mat)


def torus(name, major, minor, c, axis, major_segs, minor_segs, mat=None):
    return kc.torus(name, metres(major), metres(minor),
                    centre=(metres(c[0]), metres(c[1] + CENTRE_Y), metres(c[2])), axis=axis,
                    major_segments=major_segs, minor_segments=minor_segs, mat=mat)


def triangulate(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-7)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(obj.data)
    bm.free()
    return obj


def cap(bm, ring_verts, towards_rear):
    bm.faces.new(ring_verts if towards_rear else ring_verts[::-1])


H = kc.hex_colour


def lens_material(name, centre, radius, tint_a, tint_b, dark="#050808", metallic=0.6, roughness=0.05,
                  strength=0.85):
    mat = kc.pbr(name, H(dark), metallic, roughness)
    nt = mat.node_tree
    shader = kc._principled(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    shifted = nt.nodes.new("ShaderNodeVectorMath")
    shifted.operation = "SUBTRACT"
    shifted.inputs[1].default_value = gm(*centre)
    nt.links.new(coord.outputs["Object"], shifted.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(shifted.outputs["Vector"], sep.inputs["Vector"])
    x, up = sep.outputs["X"], sep.outputs["Z"]
    r_m = metres(radius)
    t = kc._math(nt, "ADD", kc._math(nt, "MULTIPLY", x, -0.6 / r_m), kc._math(nt, "MULTIPLY", up, 0.8 / r_m))
    crescent = kc._math(nt, "MULTIPLY", kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "SUBTRACT", t, 0.05), 1.0 / 0.7, 0.0,
                                                  clamp=True), strength)
    dist = kc._math(nt, "DIVIDE", kc._math(nt, "SQRT", kc._math(nt, "ADD", kc._math(nt, "MULTIPLY", x, x),
                                                                  kc._math(nt, "MULTIPLY", up, up))), r_m)
    rim = kc._math(nt, "MULTIPLY", kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "SUBTRACT", dist, 0.78), 1.0 / 0.22, 0.0,
                                             clamp=True), 0.8)
    _, base = kc._mix(nt, "RGBA", crescent, shader.inputs["Base Color"].default_value, tuple(tint_a) + (1.0,))
    _, base = kc._mix(nt, "RGBA", rim, base, tuple(tint_b) + (1.0,))
    nt.links.new(base, shader.inputs["Base Color"])
    return mat


def stipple(mat, pitch, depth):
    nt, shader = mat.node_tree, kc._principled(mat)
    coord = nt.nodes.new("ShaderNodeTexCoord")
    cells = nt.nodes.new("ShaderNodeTexVoronoi")
    cells.feature = "F1"
    cells.distance = "EUCLIDEAN"
    cells.inputs["Scale"].default_value = 1.0 / pitch
    cells.inputs["Randomness"].default_value = 0.6
    nt.links.new(coord.outputs["Object"], cells.inputs["Vector"])
    t = nt.nodes.new("ShaderNodeMapRange")
    t.clamp = True
    t.inputs["From Min"].default_value = 0.0
    t.inputs["From Max"].default_value = 0.45
    nt.links.new(cells.outputs["Distance"], t.inputs["Value"])
    dome = kc._math(nt, "SQRT", kc._math(nt, "SUBTRACT", 1.0, kc._math(nt, "MULTIPLY", t.outputs["Result"],
                                                                      t.outputs["Result"]), clamp=True))
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = depth
    nt.links.new(dome, node.inputs["Height"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def materials():
    m = {}
    armour = kc.pbr("bino_armour", H("#4a5234"), 0.0, 0.85)
    kc.variation(armour, scale=0.05, colour=0.22, roughness=0.1, seed=2.0)
    kc.bump(armour, "noise", pitch=0.0014, depth=0.00035)
    kc.edge_wear(armour, colour=H("#858a69"), width=0.0007, metallic=0.0, roughness=0.75)
    m["armour"] = armour

    grip = kc.pbr("bino_grip", H("#444c31"), 0.0, 0.88)
    kc.variation(grip, scale=0.03, colour=0.2, roughness=0.08, seed=4.0)
    stipple(grip, pitch=0.0015, depth=0.0004)
    m["grip"] = grip

    for side, label in ((1, "r"), (-1, "l")):
        cup = kc.pbr("bino_eyecup_" + label, H("#1b1c19"), 0.0, 0.8)
        kc.variation(cup, scale=0.02, colour=0.2, roughness=0.08, seed=6.0 + side)
        kc.bump(cup, "serration", pitch=0.0026, depth=0.0007, axis="Y", radius=0.0225,
                origin=(side * metres(BARREL[0][1]), metres(CENTRE_Y), 0.0))
        m["eyecup_" + label] = cup

    hinge = kc.pbr("bino_metal", H("#2f3231"), 0.85, 0.42)
    kc.variation(hinge, scale=0.01, colour=0.25, roughness=0.1, seed=8.0)
    kc.edge_wear(hinge, colour=H("#a2a49f"), width=0.0005)
    m["metal"] = hinge

    ring_mat = kc.pbr("bino_ring", H("#1c1e1e"), 0.9, 0.35)
    kc.edge_wear(ring_mat, colour=H("#8c8e8a"), width=0.0004)
    m["ring"] = ring_mat

    wheel = kc.pbr("bino_wheel", H("#1f201d"), 0.0, 0.7)
    kc.variation(wheel, scale=0.015, colour=0.2, roughness=0.08, seed=10.0)
    kc.bump(wheel, "knurl", pitch=0.0017, depth=0.0006, axis="Y", radius=metres(WHEEL["r"]),
            origin=(metres(WHEEL["x"]), metres(WHEEL["y"] + CENTRE_Y), metres(WHEEL["z"])))
    nt = wheel.node_tree
    geometry = nt.nodes.new("ShaderNodeNewGeometry")
    parts = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geometry.outputs["Normal"], parts.inputs["Vector"])
    end_on = kc._math(nt, "ABSOLUTE", parts.outputs["Y"])
    rim_only = kc._math(nt, "MULTIPLY_ADD", end_on, -3.0, 1.6, clamp=True)
    bump_node = next(n for n in nt.nodes if n.type == "BUMP")
    nt.links.new(rim_only, bump_node.inputs["Strength"])
    m["wheel"] = wheel

    button = kc.pbr("bino_button", H("#17181a"), 0.0, 0.5)
    kc.variation(button, scale=0.01, colour=0.2, roughness=0.08, seed=12.0)
    m["button"] = button
    button2 = kc.pbr("bino_button2", H("#2b2d2e"), 0.0, 0.5)
    kc.variation(button2, scale=0.01, colour=0.2, roughness=0.08, seed=13.0)
    m["button2"] = button2

    ink = kc.pbr("bino_stencil", H("#8d9270"), 0.0, 0.8)
    m["ink"] = ink

    for side, label in ((1, "r"), (-1, "l")):
        m["objective_" + label] = lens_material("bino_objective_" + label,
                                                (side * BARREL[0][1], 0.0, LENS_EDGE_Z), R_GLASS,
                                                (0.07, 0.30, 0.10), (0.45, 0.30, 0.05))
        m["eyepiece_" + label] = lens_material("bino_eyepiece_" + label,
                                               (side * BARREL[0][1], 0.0, 79.5), 18.0,
                                               (0.12, 0.05, 0.28), (0.05, 0.20, 0.25), strength=0.6)
    m["emitter"] = lens_material("bino_emitter", (0.0, 0.0, EMIT_LENS_EDGE_Z), EMIT_BORE,
                                 (0.38, 0.03, 0.04), (0.35, 0.10, 0.03), dark="#080404")
    return m


def objective_profile(steps):
    return (lens_points(R_GLASS, LENS_EDGE_Z, LENS_SAG, steps)
            + [(R_GLASS, STEP_Z), (R_BORE, STEP_Z), (R_BORE, HOOD_FRONT + 0.5), (R_BORE + 0.5, HOOD_FRONT),
               (HOOD_R - 0.5, HOOD_FRONT), (HOOD_R, HOOD_FRONT + 0.5), (HOOD_R, HOOD_Z)])


def barrel_low(side, segments=32, lens_steps=2):
    bm = bmesh.new()
    rings = loft(bm, side, BARREL, segments)
    cx = BARREL[0][1]
    inner = ring(bm, side, (HOOD_Z, cx, 0.0, HOOD_R, HOOD_R, 2.0), segments)
    connect(bm, inner, rings[0])
    revolve(bm, side, objective_profile(lens_steps), cx, 0.0, segments, last=inner)
    revolve(bm, side, EYECUP + EYE_LENS[1:], BARREL[0][1], 0.0, segments, first=rings[-1])
    return finish("lo_barrel_" + ("r" if side > 0 else "l"), bm, side)


def barrel_high(side, m, segments=128, density=4):
    label = "r" if side > 0 else "l"
    bm = bmesh.new()
    stations = densify(BARREL, density)
    rings = loft(bm, side, stations, segments)
    cx = BARREL[0][1]
    inner = ring(bm, side, (HOOD_Z, cx, 0.0, HOOD_R, HOOD_R, 2.0), segments)
    connect(bm, inner, rings[0])
    profile = [(0.0, LENS_EDGE_Z), (R_GLASS, LENS_EDGE_Z), (R_GLASS, STEP_Z), (R_BORE, STEP_Z),
               (R_BORE, HOOD_FRONT + 0.5), (R_BORE + 0.5, HOOD_FRONT), (HOOD_R - 0.5, HOOD_FRONT),
               (HOOD_R, HOOD_FRONT + 0.5), (HOOD_R, HOOD_Z)]
    revolve(bm, side, profile, cx, 0.0, segments, last=inner)
    barrel = finish("hi_barrel_" + label, bm, side, m["armour"])

    out = [barrel]
    lens = bmesh.new()
    revolve(lens, side, lens_points(R_GLASS, LENS_EDGE_Z, LENS_SAG, 10) + [(R_GLASS, LENS_EDGE_Z + 1.0),
                                                                          (0.0, LENS_EDGE_Z + 1.0)],
            cx, 0.0, segments)
    out.append(finish("hi_objective_" + label, lens, side, m["objective_" + label]))

    seat = bmesh.new()
    revolve(seat, side, [(R_GLASS, STEP_Z - 0.2), (R_BORE, STEP_Z - 0.2), (R_BORE, LENS_EDGE_Z - 0.2),
                         (R_GLASS, LENS_EDGE_Z - 0.2)], cx, 0.0, segments, closed=True)
    out.append(finish("hi_seat_" + label, seat, side, m["ring"]))

    cx_eye = BARREL[0][1]
    cup = bmesh.new()
    revolve(cup, side, [(0.0, EYE_START)] + EYECUP + [(0.0, EYE_LENS[0][1])], cx_eye, 0.0, segments)
    out.append(finish("hi_eyecup_" + label, cup, side, m["eyecup_" + label]))

    eye = bmesh.new()
    revolve(eye, side, EYE_LENS + [(0.0, EYE_LENS[0][1] - 1.0), (EYE_LENS[0][0], EYE_LENS[0][1] - 1.0)],
            cx_eye, 0.0, segments, closed=True)
    out.append(finish("hi_eyepiece_" + label, eye, side, m["eyepiece_" + label]))
    return out


def pad_point(z, angle, offset=0.0):
    cx, cy, rx, ry, n = section_at(z)
    return (cx + (rx + offset) * spow(math.cos(angle), 2.0 / n),
            cy + (ry + offset) * spow(math.sin(angle), 2.0 / n))


def grip_pad(side, m, a0=-62.0, a1=12.0, z0=-34.0, z1=30.0, offset=0.35, steps_z=24, steps_a=20):
    bm = bmesh.new()
    rows = []
    for k in range(steps_z + 1):
        t = -0.99 + 1.98 * k / steps_z
        z = (z0 + z1) / 2 + (z1 - z0) / 2 * t
        reach = (1.0 - abs(t) ** 2.5) ** 0.4
        row = []
        for i in range(steps_a + 1):
            u = -1.0 + 2.0 * i / steps_a
            a = math.radians((a0 + a1) / 2 + (a1 - a0) / 2 * u * reach)
            x, y = pad_point(z, a, offset)
            row.append(bm.verts.new(gm(side * x, y, z)))
        rows.append(row)
    for k in range(steps_z):
        for i in range(steps_a):
            bm.faces.new((rows[k][i], rows[k][i + 1], rows[k + 1][i + 1], rows[k + 1][i]))
    return finish("hi_pad_" + ("r" if side > 0 else "l"), bm, side, m["grip"])


def bridge(segments, density, mat=None, name="bridge"):
    bm = bmesh.new()
    rings = loft(bm, 1, densify(BRIDGE, density), segments)
    cap(bm, rings[0], False)
    cap(bm, rings[-1], True)
    return finish(name, bm, 1, mat)


def emitter_low(segments=20, lens_steps=2):
    bm = bmesh.new()
    profile = (lens_points(EMIT_BORE, EMIT_LENS_EDGE_Z, EMIT_LENS_SAG, lens_steps)
               + [(EMIT_BORE, -87.4), (EMIT_R - 0.8, -87.4), (EMIT_R, -86.6), (EMIT_R, EMIT_REAR), (0.0, EMIT_REAR)])
    revolve(bm, 1, profile, 0.0, 0.0, segments)
    return finish("lo_emitter", bm)


def emitter_high(m, segments=96):
    body = bmesh.new()
    revolve(body, 1, [(0.0, EMIT_LENS_EDGE_Z), (EMIT_BORE, EMIT_LENS_EDGE_Z), (EMIT_BORE, -87.4),
                      (EMIT_R - 0.8, -87.4), (EMIT_R, -86.6), (EMIT_R, EMIT_REAR), (0.0, EMIT_REAR)],
            0.0, 0.0, segments)
    lens = bmesh.new()
    revolve(lens, 1, lens_points(EMIT_BORE, EMIT_LENS_EDGE_Z, EMIT_LENS_SAG, 8)
            + [(EMIT_BORE, EMIT_LENS_EDGE_Z + 1.0), (0.0, EMIT_LENS_EDGE_Z + 1.0)], 0.0, 0.0, segments)
    return [finish("hi_emitter", body, 1, m["metal"]), finish("hi_emitter_lens", lens, 1, m["emitter"])]


def hinge(segs, mat=None):
    bm = bmesh.new()
    revolve(bm, 1, [(0.0, 36.0), (8.5, 36.0), (8.5, 65.0), (9.5, 65.0), (9.5, 73.0), (0.0, 73.0)],
            0.0, -2.0, segs)
    return [finish("hinge", bm, 1, mat)]


def lugs(segs_ring, segs_tube, mats, bevel=False):
    parts = []
    major, minor = 2.3, 0.9
    for side in (1, -1):
        cx, rx = section_at(LUG_Z)[0], section_at(LUG_Z)[2]
        outer = cx + rx
        parts.append(cyl("lug_base_%d" % side, 3.0, 3.0, (side * (outer + 0.4), -2.0, LUG_Z), "X", segs_ring,
                         mats["armour"]))
        parts.append(torus("lug_ring_%d" % side, major, minor, (side * (outer + 1.4 + minor + major), -2.0, LUG_Z),
                           "Y", segs_ring, segs_tube, mats["metal"]))
    return parts


def plate_and_buttons(mats, segs):
    parts = [block("plate", (PLATE["width"], PLATE["top"] - PLATE["bottom"], PLATE["length"]),
                   (PLATE["x"], (PLATE["top"] + PLATE["bottom"]) / 2, PLATE["z"]), mats["armour"])]
    for k, (x, z, r, r_top, top) in enumerate(BUTTONS):
        depth = top - 30.0
        parts.append(cyl("button_%d" % k, r, depth, (x, 30.0 + depth / 2, z), "Y", segs,
                         mats["button" if k == 0 else "button2"], r2=r_top))
        parts.append(cyl("bezel_%d" % k, r + 1.8, 2.8, (x, PLATE["top"], z), "Y", segs, mats["ring"]))
    return parts


def wheel(segs, mat=None):
    return cyl("wheel", WHEEL["r"], WHEEL["width"], (WHEEL["x"], WHEEL["y"], WHEEL["z"]), "Z", segs, mat)


def stencil(name, text, size, x, z, side, mat):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = text
    curve.size = metres(size)
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.extrude = 0.0002
    curve.offset = 0.00025
    curve.resolution_u = 3
    holder = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(holder)
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(deps))
    bpy.data.objects.remove(holder)
    bpy.data.curves.remove(curve)
    for v in mesh.vertices:
        gx, gz = x + v.co.x * 1000.0, z - v.co.y * 1000.0
        v.co = gm(gx, top_y(side, gx, gz) + 0.1 + v.co.z * 1000.0, gz)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def smooth(obj, degrees=40.0):
    kc.smooth_by_angle(obj, degrees)
    return obj


def build_high(m):
    high = []
    for side in (1, -1):
        high += barrel_high(side, m)
        high.append(grip_pad(side, m))
    high.append(bridge(48, 3, m["armour"], "hi_bridge"))
    high += emitter_high(m)
    high += hinge(48, m["metal"])
    high.append(wheel(64, m["wheel"]))
    high += plate_and_buttons(m, 48)
    high += lugs(32, 10, m)
    cx = section_at(-15.0)[0]
    high.append(stencil("hi_stencil", "LRF 7X40", 6.5, -cx, -15.0, -1, m["ink"]))

    for obj in high:
        smooth(obj)
        if obj.name == "plate":
            kc.bevel(obj, 0.0016, segments=3, angle=35)
        elif not obj.name.startswith(("hi_pad", "hi_stencil")):
            kc.bevel(obj, 0.0004, segments=2, angle=35)
    return high


def build_low(m):
    parts = [barrel_low(1), barrel_low(-1), bridge(20, 1, None, "lo_bridge"), emitter_low()]
    parts += hinge(16)
    parts.append(wheel(24))
    plate, *buttons = plate_and_buttons(m, 16)
    parts += [plate] + buttons
    parts += lugs(12, 5, m)
    for obj in parts:
        obj.data.materials.clear()
        if obj.name in ("plate", "wheel") or obj.name.startswith(("lug_base", "button", "bezel")):
            kc.bevel(obj, 0.0008, segments=1, angle=35)
            kc.apply_modifiers(obj)
    print("binoculars: low parts (tris, before triangulating): " + ", ".join(
        "%s %d" % (o.name, sum(max(len(p.vertices) - 2, 1) for p in o.data.polygons)) for o in parts))
    low = kc.join(parts, NAME + "_low")
    triangulate(low)
    low.data.materials.clear()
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
    parser.add_argument("--qa", action="store_true", help="run the QA on the unbaked low mesh and stop "
                                                          "(a quick check; its UV and material findings are expected)")
    args = parser.parse_args(argv)

    add_rear_views()
    kc.reset_scene()
    m = materials()
    high = build_high(m)
    low = build_low(m)

    pad_z = -2.0
    pad_angle = math.radians(-25.0)
    px, py = pad_point(pad_z, pad_angle)
    kc.socket("socket.hand", (metres(px), metres(py + CENTRE_Y), metres(pad_z)), low)
    kc.socket("socket.eye", (0.0, metres(CENTRE_Y), metres(EYE_REAR + 0.5)), low)

    print("binoculars: low %d tris, high %d tris, %s mm (x/y/z), low volume %.0f mm3" % (
        kc.tris([low]), kc.tris(high), kc.dimensions_mm([low]), volume(low)))
    for obj in high:
        if obj.name.startswith("hi_stencil") or obj.name.startswith("hi_pad"):
            continue
        if volume(obj) < 0:
            print("binoculars: WARNING %s has inward-facing normals" % obj.name)
    if args.qa:
        result = kc.qa([low])
        for line in result["errors"] + result["warnings"]:
            print("binoculars: QA %s" % line)
        return
    kc.render_iteration(NAME, args.tag, high)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low])

    if not args.bake:
        return

    kc.bake_high_to_low(low, high, NAME, size=1024, extrusion=0.002, max_ray_distance=0.005)
    result = kc.qa([low])
    print("binoculars: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("binoculars: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("binoculars: QA warning %s" % line)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
    kc.export_glb(NAME, [low])
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [low])
    print("binoculars: low %d tris, %s mm" % (kc.tris([low]), kc.dimensions_mm([low])))


main()
