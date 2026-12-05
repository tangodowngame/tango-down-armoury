import argparse
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))
import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))

NAME = "heartbeat_sensor"
MM = 0.001


Y0, Y1 = 10.0, 158.0
HW_TOP, HW_GRIP = 41.0, 37.0
WAIST = (68.0, 90.0)
R_BOTTOM, R_TOP = 9.0, 11.0
HZ = 15.5
HZ_BUMPER = 17.5
BACK_GRIP = -16.0
BACK_TOP = -8.5
RAMP = (75.5, 100.0)

SCREEN_C = (0.0, 122.0)
SCREEN_W, SCREEN_H, SCREEN_R = 66.0, 52.0, 4.0
POCKET = 2.0
GLASS_Z = HZ - POCKET

BUTTON_Y = 84.0
BUTTON_X = (-27.0, -9.0, 9.0, 27.0)
BUTTON_W, BUTTON_H = 14.0, 8.0
LEGEND = 3.8
SCAN = (0.0, 56.0, 7.0)

ANT_X = 19.0
NOSE_X, NOSE_W, NOSE_D, NOSE_TOP = -8.0, 32.0, 20.0, 163.0

PAD_BACK = (0.0, 44.0, 62.0, 58.0)
PAD_FRONT = (0.0, 27.0, 40.0, 12.0)
SENSOR_BACK = (0.0, 125.0, 56.0, 44.0)
RIBS_Y = [40.0 + 6.5 * k for k in range(5)]

EYE = (0.0, 6.0, 22.0, 11.0)
EYE_SLOT = (14.0, 5.0)
CORD_R, CORD_MAJOR = 1.5, 10.0
CORD_YAW = 30.0


def P(x, y, z):
    return kc.game(x * MM, y * MM, z * MM)


def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def half_width(y):
    return HW_GRIP + (HW_TOP - HW_GRIP) * smoothstep((y - WAIST[0]) / (WAIST[1] - WAIST[0]))


def body_outline(n_arc, waist_step):
    ys = [Y0 + R_BOTTOM] + [WAIST[0] + k * waist_step for k in range(
        0, int((WAIST[1] - WAIST[0]) / waist_step) + 1)] + [Y1 - R_TOP]
    ys = sorted(set(round(y, 4) for y in ys))
    pts = [(half_width(y), y) for y in ys]
    cx, cy = HW_TOP - R_TOP, Y1 - R_TOP
    pts += [(cx + R_TOP * math.cos(a), cy + R_TOP * math.sin(a))
            for a in (math.pi / 2 * k / n_arc for k in range(1, n_arc + 1))]
    cx = -(HW_TOP - R_TOP)
    pts += [(cx + R_TOP * math.cos(a), cy + R_TOP * math.sin(a))
            for a in (math.pi / 2 + math.pi / 2 * k / n_arc for k in range(0, n_arc + 1))]
    pts += [(-half_width(y), y) for y in reversed(ys)][1:]
    cx, cy = -(HW_GRIP - R_BOTTOM), Y0 + R_BOTTOM
    pts += [(cx + R_BOTTOM * math.cos(a), cy + R_BOTTOM * math.sin(a))
            for a in (math.pi + math.pi / 2 * k / n_arc for k in range(1, n_arc + 1))]
    cx = HW_GRIP - R_BOTTOM
    pts += [(cx + R_BOTTOM * math.cos(a), cy + R_BOTTOM * math.sin(a))
            for a in (1.5 * math.pi + math.pi / 2 * k / n_arc for k in range(0, n_arc))]
    return pts


def rrect(cx, cy, w, h, r, n):
    pts = []
    for (sx, sy), start in (((1, 1), 0.0), ((-1, 1), 0.5), ((-1, -1), 1.0), ((1, -1), 1.5)):
        ox, oy = cx + sx * (w / 2 - r), cy + sy * (h / 2 - r)
        for k in range(n + 1):
            a = math.pi * (start + 0.5 * k / n)
            pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def circle(cx, cy, r, n):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n))
            for k in range(n)]


def prism(name, pts, z0, z1, mat=None, rim=0.0, rim_segments=1, uv_rect=None):
    bm = bmesh.new()
    lo = [bm.verts.new(P(x, y, z0)) for x, y in pts]
    hi = [bm.verts.new(P(x, y, z1)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    top, bottom = bm.faces.new(hi), bm.faces.new(lo[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if rim:
        edges = list({e for f in (top, bottom) for e in f.edges})
        bmesh.ops.bevel(bm, geom=edges, offset=rim * MM, offset_type="OFFSET",
                        segments=rim_segments, profile=0.5, affect="EDGES")
    if uv_rect:
        x0, y0, x1, y1 = uv_rect
        layer = bm.loops.layers.uv.new("UVMap")
        for face in bm.faces:
            for loop in face.loops:
                gx, gy = loop.vert.co.x / MM, loop.vert.co.z / MM
                loop[layer].uv = ((gx - x0) / (x1 - x0), (gy - y0) / (y1 - y0))
    return kc._link(name, bm, mat)


def ring_prism(name, outer, inner, z0, z1, mat=None):
    bm = bmesh.new()
    n = len(outer)
    rings = {(which, z): [bm.verts.new(P(x, y, z)) for x, y in pts]
             for which, pts in (("o", outer), ("i", inner)) for z in (z0, z1)}
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((rings["o", z0][i], rings["o", z0][j], rings["o", z1][j], rings["o", z1][i]))
        bm.faces.new((rings["i", z0][i], rings["i", z0][j], rings["i", z1][j], rings["i", z1][i]))
        for z in (z0, z1):
            bm.faces.new((rings["o", z][i], rings["o", z][j], rings["i", z][j], rings["i", z][i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm, mat)


def block(name, size, centre, rim, segments, mat=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=False,
                          matrix=Matrix.Diagonal(
                              (size[0] * MM, size[2] * MM, size[1] * MM, 1.0)))
    bmesh.ops.translate(bm, verts=bm.verts, vec=P(*centre))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=rim * MM, offset_type="OFFSET",
                    segments=segments, profile=0.5, affect="EDGES")
    return kc._link(name, bm, mat)


def offset_path(path, outward, inward):
    normals = []
    for i, (x, y) in enumerate(path):
        a = path[max(i - 1, 0)]
        b = path[min(i + 1, len(path) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = math.hypot(dx, dy)
        normals.append((dy / length, -dx / length))
    out = [(x + nx * outward, y + ny * outward) for (x, y), (nx, ny) in zip(path, normals)]
    inn = [(x - nx * inward, y - ny * inward) for (x, y), (nx, ny) in zip(path, normals)]
    return out + inn[::-1]


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def bumper_paths(n_arc, run, run_top):
    paths = {}
    cx, cy = HW_TOP - R_TOP, Y1 - R_TOP
    paths["tr"] = [(HW_TOP, cy - run)] + arc(cx, cy, R_TOP, 0, 90, n_arc) + [(cx - run_top, Y1)]
    paths["tl"] = [(-(cx - run_top), Y1)] + arc(-cx, cy, R_TOP, 90, 180, n_arc) + [(-HW_TOP, cy - run)]
    cx, cy = HW_GRIP - R_BOTTOM, Y0 + R_BOTTOM
    paths["bl"] = [(-HW_GRIP, cy + run)] + arc(-cx, cy, R_BOTTOM, 180, 270, n_arc) + [(-(cx - run), Y0)]
    paths["br"] = [(cx - run, Y0)] + arc(cx, cy, R_BOTTOM, 270, 360, n_arc) + [(HW_GRIP, cy + run)]
    return paths


def back_profile(name, steps):
    ramp = [(RAMP[0] + (RAMP[1] - RAMP[0]) * k / steps,
             BACK_GRIP + (BACK_TOP - BACK_GRIP) * smoothstep(k / steps)) for k in range(steps + 1)]
    outline = [(-5.0, BACK_GRIP - 1.0), (RAMP[0] - 3.0, BACK_GRIP - 1.0)] + ramp + \
              [(Y1 + 25.0, BACK_TOP), (Y1 + 25.0, HZ + 10.0), (-5.0, HZ + 10.0)]
    bm = bmesh.new()
    left = [bm.verts.new(P(-60.0, y, z)) for y, z in outline]
    right = [bm.verts.new(P(60.0, y, z)) for y, z in outline]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((left[i], left[j], right[j], right[i]))
    bm.faces.new(left[::-1])
    bm.faces.new(right)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link(name, bm)


def back_z(y):
    return BACK_GRIP + (BACK_TOP - BACK_GRIP) * smoothstep((y - RAMP[0]) / (RAMP[1] - RAMP[0]))


def lathe_mm(name, profile, segments, centre, mat=None):
    return kc.lathe(name, [(r * MM, y * MM) for r, y in profile], segments=segments,
                    centre=tuple(c * MM for c in centre), mat=mat)


def legend(name, text, cx, cy, size, mat, z=HZ - 0.05, back=False):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = text
    curve.size = size * MM
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.extrude = 0.00012
    holder = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(holder)
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(deps))
    bpy.data.objects.remove(holder)
    bpy.data.curves.remove(curve)
    for v in mesh.vertices:
        x, y, depth = v.co
        if back:
            v.co = kc.game(cx * MM - x, cy * MM + y, z * MM - depth - 0.00012)
        else:
            v.co = kc.game(cx * MM + x, cy * MM + y, z * MM + depth + 0.00012)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    mesh.materials.append(mat)
    return obj


def draw_screen(width=512, height=416):
    h, w = height, width
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.zeros((h, w, 3), np.float32)
    dark = np.array([0.020, 0.105, 0.050], np.float32)
    mid = np.array([0.10, 0.52, 0.24], np.float32)
    bright = np.array([0.45, 1.00, 0.55], np.float32)
    vignette = 1.0 - 0.45 * np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2)) ** 2
    img[:] = dark * vignette[..., None]

    def line(dist, width_px):
        return np.clip(1.0 - (np.abs(dist) - width_px / 2.0), 0.0, 1.0)

    def add(mask, colour, gain=1.0):
        img[...] += mask[..., None] * colour * gain

    def rect(x0, y0, x1, y1):
        return np.clip(np.minimum(np.minimum(xx - x0, x1 - xx), np.minimum(yy - y0, y1 - yy)) + 0.5, 0, 1)

    cx, cy, radius = 190.0, 244.0, 158.0
    dist = np.hypot(xx - cx, yy - cy)
    angle = np.arctan2(yy - cy, xx - cx)
    inside = np.clip(radius + 1.0 - dist, 0.0, 1.0)
    add(inside, dark, 0.7)
    for ring in (radius / 3, 2 * radius / 3, radius):
        add(line(dist - ring, 2.6) * inside, mid, 0.9 if ring == radius else 0.55)
    for k in range(6):
        add(line(dist * np.sin(angle - k * math.pi / 6), 1.6) * inside, mid, 0.30)
    sweep = 0.95
    behind = np.mod(sweep - angle, 2 * math.pi)
    wedge = np.clip(1.0 - behind / 1.4, 0.0, 1.0) ** 2 * inside
    add(wedge, mid, 0.85)
    lead = line(dist * np.sin(angle - sweep), 3.2) * (np.cos(angle - sweep) > 0) * inside
    add(lead, bright, 0.9)
    for r, a, strength, size in ((82.0, 0.62, 1.0, 11.0), (118.0, 2.3, 0.8, 10.0),
                                 (48.0, 3.9, 0.7, 9.0), (128.0, 5.2, 0.6, 9.0)):
        bx_, by_ = cx + r * math.cos(a), cy + r * math.sin(a)
        d2 = (xx - bx_) ** 2 + (yy - by_) ** 2
        add(np.exp(-d2 / (2 * size * size)), bright, 0.9 * strength)
        add(np.exp(-d2 / (2 * (size * 0.35) ** 2)), np.array([1.0, 1.0, 0.9], np.float32), 0.7 * strength)

    for i, length in enumerate((96, 58, 112, 40, 84, 70)):
        y = 292 - i * 31
        add(rect(366, y, 496, y + 11), mid, 0.22)
        add(rect(366, y, 366 + length, y + 11), mid, 0.95)

    segments = {0: "abcdef", 1: "bc", 2: "abdeg", 3: "abcdg", 4: "bcfg", 5: "acdfg", 6: "acdefg",
                7: "abc", 8: "abcdefg", 9: "abcdfg"}

    def digit(x, y, value, size=44.0, thick=7.0):
        a = size * 0.5
        boxes = {"a": (x, y + 2 * a - thick, x + a, y + 2 * a), "d": (x, y, x + a, y + thick),
                 "g": (x, y + a - thick / 2, x + a, y + a + thick / 2),
                 "f": (x, y + a, x + thick, y + 2 * a), "b": (x + a - thick, y + a, x + a, y + 2 * a),
                 "e": (x, y, x + thick, y + a), "c": (x + a - thick, y, x + a, y + a)}
        for s in segments[value]:
            add(rect(*boxes[s]), bright, 0.95)
    digit(374, 330, 7)
    digit(430, 330, 2)

    add(line(yy - 78, 2.0) * rect(14, 0, w - 14, h), mid, 0.5)
    trace = np.zeros((h, w), np.float32)

    def bump(t, centre, spread):
        return math.exp(-((t - centre) ** 2) / (2 * spread * spread))
    for px in np.arange(16.0, w - 16.0, 0.25):
        t = (px % 136.0) / 136.0
        py = (40.0 + 7.0 * bump(t, 0.18, 0.028) - 8.0 * bump(t, 0.33, 0.009)
              + 31.0 * bump(t, 0.375, 0.008) - 13.0 * bump(t, 0.425, 0.010) + 10.0 * bump(t, 0.66, 0.042))
        fade = 0.30 + 0.70 * (px - 16.0) / (w - 32.0)
        if px > w - 70.0:
            fade *= max(0.0, 1.0 - (px - (w - 70.0)) / 30.0) if px > w - 40.0 else 1.0
        x0, x1, y0, y1 = int(px) - 5, int(px) + 6, int(py) - 5, int(py) + 6
        patch = np.exp(-((xx[y0:y1, x0:x1] - px) ** 2 + (yy[y0:y1, x0:x1] - py) ** 2) / (2 * 1.5 ** 2))
        trace[y0:y1, x0:x1] = np.maximum(trace[y0:y1, x0:x1], patch * fade)
    add(trace, bright, 1.0)

    border = 1.0 - rect(9, 9, w - 9, h - 9)
    img *= (1.0 - 0.92 * border)[..., None]
    add(line(np.minimum(np.minimum(xx - 13, w - 13 - xx), np.minimum(yy - 13, h - 13 - yy)), 1.8)
        * rect(13, 13, w - 13, h - 13), mid, 0.5)
    img *= (0.90 + 0.10 * ((yy % 3) < 1.5))[..., None]
    img += np.random.default_rng(3).normal(0.0, 0.005, img.shape).astype(np.float32)
    img = np.clip(img, 0.0, 1.0)

    image = bpy.data.images.new("heartbeat_screen", w, h, alpha=False)
    pixels = np.concatenate([img, np.ones((h, w, 1), np.float32)], axis=2).ravel()
    image.pixels.foreach_set(pixels)
    image.update()
    image.pack()
    return image


def materials():
    hexc = kc.hex_colour
    polymer = kc.pbr("hs_polymer", hexc("#454c35"), 0.0, 0.55)
    kc.variation(polymer, scale=0.03, colour=0.18, roughness=0.12, seed=2.0)
    kc.bump(polymer, "noise", pitch=0.0012, depth=0.00012)
    kc.edge_wear(polymer, colour=hexc("#868b70"), width=0.0006, metallic=0.0, roughness=0.6)

    rubber = kc.pbr("hs_rubber", hexc("#202220"), 0.0, 0.85)
    kc.variation(rubber, scale=0.02, colour=0.25, roughness=0.08, seed=5.0)
    kc.bump(rubber, "noise", pitch=0.0007, depth=0.00018)
    kc.edge_wear(rubber, colour=hexc("#4a4c48"), width=0.0006, metallic=0.0, roughness=0.8)

    grip = kc.pbr("hs_grip", hexc("#1c1e1c"), 0.0, 0.9)
    kc.variation(grip, scale=0.02, colour=0.2, roughness=0.06, seed=7.0)
    kc.bump(grip, "knurl", pitch=0.0018, depth=0.00045, axis="Y",
            origin=(PAD_BACK[0] * MM, PAD_BACK[1] * MM, BACK_GRIP * MM))

    sensor = kc.pbr("hs_sensor", hexc("#2a2f31"), 0.0, 0.38)
    kc.variation(sensor, scale=0.025, colour=0.15, roughness=0.1, seed=9.0)

    pad = kc.pbr("hs_pad", hexc("#6b7175"), 0.0, 0.5)
    kc.variation(pad, scale=0.02, colour=0.12, roughness=0.08, seed=11.0)

    steel = kc.pbr("hs_steel", hexc("#8d8f8c"), 1.0, 0.4)
    paint = kc.pbr("hs_paint", hexc("#cfcdb8"), 0.0, 0.7)
    leds = {key: kc.pbr("hs_led_" + key, hexc(value), 0.0, 0.3)
            for key, value in (("green", "#35e060"), ("amber", "#f2a51c"), ("red", "#e03a30"))}

    screen = kc.pbr("hs_screen", (0, 0, 0), 0.0, 0.22)
    nt = screen.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = draw_screen()
    tex.interpolation = "Linear"
    shader = kc._principled(screen)
    nt.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    return dict(polymer=polymer, rubber=rubber, steel=steel, grip=grip, sensor=sensor, pad=pad, paint=paint,
                screen=screen, **{"led_" + k: v for k, v in leds.items()})


def detail(high):
    if high:
        return dict(n_arc=10, waist_step=2.0, pill_n=5, round_n=32, rim=0.8, rim_seg=3,
                    antenna_seg=32, eye_n=6, bumper_rim=1.0, body_rim=1.2, cord_major=48, cord_minor=10,
                    ramp=8, block_rim=1.5, block_seg=3)
    return dict(n_arc=4, waist_step=4.4, pill_n=3, round_n=16, rim=0.8, rim_seg=1,
                antenna_seg=20, eye_n=3, bumper_rim=1.0, body_rim=1.4, cord_major=24, cord_minor=6,
                ramp=4, block_rim=1.5, block_seg=2)


def build_parts(m, high):
    d = detail(high)
    tag = "hs_high_" if high else "hs_low_"
    parts = []

    def add(obj):
        parts.append(obj)
        return obj

    body = add(prism(tag + "body", body_outline(d["n_arc"], d["waist_step"]), BACK_GRIP, HZ, m["polymer"],
                     rim=0.0 if high else d["body_rim"], rim_segments=1))
    depth = POCKET + (1.0 if high else 0.0)
    cutter = prism(tag + "cutter", rrect(*SCREEN_C, SCREEN_W, SCREEN_H, SCREEN_R, 3 if not high else 6),
                   HZ - depth, HZ + 2.0)
    boolean = body.modifiers.new("Pocket", "BOOLEAN")
    boolean.operation, boolean.solver, boolean.object = "DIFFERENCE", "EXACT", cutter
    kc.apply_modifiers(body)
    bpy.data.objects.remove(cutter)
    swell = back_profile(tag + "swell", d["ramp"])
    intersect = body.modifiers.new("Swell", "BOOLEAN")
    intersect.operation, intersect.solver, intersect.object = "INTERSECT", "EXACT", swell
    kc.apply_modifiers(body)
    bpy.data.objects.remove(swell)
    if high:
        bevel = body.modifiers.new("Bevel", "BEVEL")
        bevel.width, bevel.segments, bevel.limit_method = d["body_rim"] * MM, 4, "ANGLE"
        bevel.angle_limit = math.radians(40)
        bevel.harden_normals = False
        kc.apply_modifiers(body)

    for key, path in bumper_paths(d["n_arc"], 20.0, 4.0).items():
        back = BACK_GRIP - 1.5 if key in ("bl", "br") else BACK_TOP - 1.5
        add(prism(tag + "bumper_" + key, offset_path(path, 1.5, 3.0), back, HZ_BUMPER,
                  m["rubber"], rim=d["bumper_rim"], rim_segments=d["rim_seg"]))

    for i, x in enumerate(BUTTON_X):
        add(prism("%sbutton_%d" % (tag, i), rrect(x, BUTTON_Y, BUTTON_W, BUTTON_H, 3.4, d["pill_n"]),
                  HZ - 0.6, HZ_BUMPER - 0.1, m["rubber"], rim=d["rim"], rim_segments=d["rim_seg"]))
    add(prism(tag + "scan", circle(SCAN[0], SCAN[1], SCAN[2], d["round_n"]), HZ - 0.6,
              HZ_BUMPER - 0.1, m["rubber"], rim=1.0, rim_segments=d["rim_seg"]))

    px, py, pw, ph = PAD_BACK
    add(prism(tag + "grip_back", rrect(px, py, pw, ph, 6.0, d["pill_n"]), BACK_GRIP - 1.3, BACK_GRIP + 0.6,
              m["grip"], rim=0.5, rim_segments=d["rim_seg"]))
    fx, fy, fw, fh = PAD_FRONT
    add(prism(tag + "grip_front", rrect(fx, fy, fw, fh, 3.0, d["pill_n"]), HZ - 0.6, HZ + 1.0,
              m["grip"], rim=0.4, rim_segments=d["rim_seg"]))
    for k, y in enumerate(RIBS_Y):
        for side in (1, -1):
            add(block("%sgrip_rib_%d_%d" % (tag, k, side), (2.2, 3.4, 22.0),
                      (side * (HW_GRIP + 0.3), y, 0.0), 0.5, d["rim_seg"], m["rubber"]))

    nose_h = NOSE_TOP - (Y1 - 1.0)
    add(block(tag + "sensor_block", (NOSE_W, nose_h, NOSE_D), (NOSE_X, Y1 - 1.0 + nose_h / 2, 0.0),
              d["block_rim"], d["block_seg"], m["sensor"]))
    add(lathe_mm(tag + "antenna_collar", [(6.0, 0.0), (6.0, 2.6), (5.2, 3.4)], d["antenna_seg"],
                 (ANT_X, Y1 - 1.0, 0.0), m["polymer"]))
    add(lathe_mm(tag + "antenna", [(4.4, 0.0), (4.4, 1.0), (4.0, 9.0), (3.5, 10.2), (2.2, 11.1),
                                   (0.0, 11.6)], d["antenna_seg"], (ANT_X, Y1 + 0.4, 0.0), m["rubber"]))

    sx, sy, sw, sh = SENSOR_BACK
    add(prism(tag + "sensor_plate", rrect(sx, sy, sw, sh, 5.0, d["pill_n"]), BACK_TOP - 1.3, BACK_TOP + 0.6,
              m["sensor"], rim=0.5, rim_segments=d["rim_seg"]))

    ex, ey, ew, eh = EYE
    sw_, sh_ = EYE_SLOT
    n = d["eye_n"]
    add(ring_prism(tag + "lanyard_eye", rrect(ex, ey, ew, eh, 4.0, n),
                   rrect(ex, ey, sw_, sh_, 1.8, n), -3.0, 3.0, m["polymer"]))
    top = ey + sh_ / 2 - CORD_R + 0.3
    cord = add(kc.torus(tag + "lanyard_cord", CORD_MAJOR * MM, CORD_R * MM, (0.0, (top - CORD_MAJOR) * MM, 0.0),
                        axis="X", major_segments=d["cord_major"], minor_segments=d["cord_minor"], mat=m["sensor"]))
    cord.data.transform(Matrix.Rotation(math.radians(CORD_YAW), 4, "Z"))
    return parts


def build_high_extras(m):
    extras = []
    glass = prism("hs_high_glass", rrect(*SCREEN_C, SCREEN_W - 0.3, SCREEN_H - 0.3, SCREEN_R - 0.15, 6),
                  GLASS_Z - 1.2, GLASS_Z, m["screen"],
                  uv_rect=(SCREEN_C[0] - SCREEN_W / 2, SCREEN_C[1] - SCREEN_H / 2,
                           SCREEN_C[0] + SCREEN_W / 2, SCREEN_C[1] + SCREEN_H / 2))
    extras.append(glass)
    for key, x in (("green", -30.0), ("amber", -23.0), ("red", -16.0)):
        extras.append(prism("hs_high_led_" + key, circle(x, 153.0, 1.5, 16), HZ - 0.2, HZ + 0.35,
                            m["led_" + key], rim=0.2, rim_segments=2))
    for text, x in zip(("PWR", "MODE", "GAIN", "HOLD"), BUTTON_X):
        extras.append(legend("hs_high_legend_" + text, text, x, BUTTON_Y - 9.0, LEGEND, m["paint"]))
    extras.append(legend("hs_high_legend_scan", "SCAN", SCAN[0], SCAN[1] - 14.0, LEGEND, m["paint"]))
    extras.append(legend("hs_high_legend_unit", "LIFE SENSOR", 8.0, 153.0, 3.6, m["paint"]))
    extras.append(legend("hs_high_back_legend", "SENSOR", SENSOR_BACK[0], SENSOR_BACK[1] - 11.0, 4.0,
                         m["paint"], z=BACK_TOP - 1.3 + 0.05, back=True))
    for k, (x, y, z, sign) in enumerate((sx_, sy_, sz_, ss_) for sx_ in (-37.0, 37.0) for sy_, sz_, ss_ in
                                        ((100.0, HZ, 1), (118.0, HZ, 1), (106.0, BACK_TOP, -1), (118.0, BACK_TOP, -1))):
        extras.append(prism("hs_high_screw_%d" % k, circle(x, y, 1.9, 6), z - 0.2 * sign, z + 0.6 * sign,
                            m["steel"], rim=0.25, rim_segments=2))
    ring = ring_prism("hs_high_scan_ring", circle(SCAN[0], SCAN[1], 9.8, 64),
                      circle(SCAN[0], SCAN[1], 8.6, 64), HZ - 0.05, HZ + 0.22, m["paint"])
    extras.append(ring)

    fx, fy, fw, fh = PAD_FRONT
    extras.append(ring_prism("hs_high_speaker_bezel", rrect(fx, fy, fw + 3.6, fh + 3.6, 4.0, 5),
                             rrect(fx, fy, fw + 0.4, fh + 0.4, 3.0, 5), HZ - 0.1, HZ + 1.3, m["polymer"]))
    extras.append(legend("hs_high_legend_mic", "MIC", fx, fy - fh / 2 - 5.0, 3.0, m["paint"]))

    sx, sy, sw, sh = SENSOR_BACK
    extras.append(ring_prism("hs_high_plate_bezel", rrect(sx, sy, sw + 5.0, sh + 5.0, 6.5, 5),
                             rrect(sx, sy, sw + 0.4, sh + 0.4, 5.2, 5), BACK_TOP - 1.3, BACK_TOP + 0.8,
                             m["polymer"]))
    extras.append(ring_prism("hs_high_plate_line", rrect(sx, sy, sw - 8.0, sh - 8.0, 3.0, 5),
                             rrect(sx, sy, sw - 9.4, sh - 9.4, 2.3, 5), BACK_TOP - 1.45, BACK_TOP - 1.3,
                             m["pad"]))
    for k, (x, y) in enumerate((px_, py_) for px_ in (-23.0, 23.0) for py_ in (sy - 17.0, sy + 17.0)):
        extras.append(prism("hs_high_plate_screw_%d" % k, circle(x, y, 1.7, 8), BACK_TOP - 1.3 - 0.9,
                            BACK_TOP - 1.3 + 0.1, m["steel"], rim=0.25, rim_segments=2))

    extras.append(block("hs_high_pad_plate", (26.0, 0.7, 16.0), (NOSE_X, NOSE_TOP, 0.0), 0.3, 2, m["pad"]))
    for k, z in enumerate((-5.1, -1.7, 1.7, 5.1)):
        extras.append(block("hs_high_pad_rib_%d" % k, (22.0, 1.0, 1.5), (NOSE_X, NOSE_TOP + 0.5, z), 0.35, 2,
                            m["pad"]))
    return extras


def merge_low(parts):
    body, rest = parts[0], parts[1:]
    group = bpy.data.collections.new("hs_low_parts")
    bpy.context.scene.collection.children.link(group)
    for obj in rest:
        bpy.context.scene.collection.objects.unlink(obj)
        group.objects.link(obj)
    union = body.modifiers.new("Union", "BOOLEAN")
    union.operation, union.solver, union.operand_type = "UNION", "EXACT", "COLLECTION"
    union.collection, union.use_self = group, True
    kc.apply_modifiers(body)
    for obj in rest:
        bpy.data.objects.remove(obj)
    bpy.data.collections.remove(group)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.dissolve_degenerate(bm, dist=2e-6, edges=bm.edges[:])
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-6)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(body.data)
    bm.free()
    body.name = body.data.name = NAME + "_low"
    return body


def finish_high(objects):
    for obj in objects:
        kc.smooth_by_angle(obj, 42.0)


FACE_VIEWS = {
    "quarter": ((-0.5, -0.4, -0.75), (0, 1, 0)),
    "face": ((0, 0, -1), (0, 1, 0)),
    "side": ((-1, 0, 0), (0, 1, 0)),
}
REAR_VIEWS = {
    "rear": ((0.5, -0.35, 0.8), (0, 1, 0)),
    "top": ((0, -1, 0), (0, 0, -1)),
}


def stills(tag, objects, sockets=False):
    stock = kc.VIEWS
    try:
        kc.VIEWS = FACE_VIEWS
        kc.render_iteration(NAME, tag, objects, sockets=sockets)
        kc.VIEWS = REAR_VIEWS
        kc.render_iteration(NAME, tag + "-back", objects, sockets=sockets)
    finally:
        kc.VIEWS = stock


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    parser.add_argument("--size", type=int, default=2048, help="bake size in pixels")
    parser.add_argument("--sockets", action="store_true", help="show the sockets in the stills")
    args = parser.parse_args(argv)

    kc.reset_scene()
    m = materials()
    high = build_parts(m, True) + build_high_extras(m)
    finish_high(high)
    low = merge_low(build_parts(m, False))

    lowest = min(v.co.z for v in low.data.vertices)
    for obj in high + [low]:
        obj.data.transform(Matrix.Translation((0.0, 0.0, -lowest)))
    lift = -lowest / MM

    kc.socket("socket.hand", (0.0, (52.0 + lift) * MM, -4.0 * MM), low)
    kc.socket("socket.screen", (SCREEN_C[0] * MM, (SCREEN_C[1] + lift) * MM, GLASS_Z * MM), low)

    print("heartbeat_sensor: low %d tris, high %d tris, %s mm (x/y/z)" % (
        kc.tris([low]), kc.tris(high), kc.dimensions_mm([low])))
    result = kc.qa([low])
    print("heartbeat_sensor: QA of the unbaked low pass=%s %s %s" % (result["pass"], result["errors"], result["warnings"]))
    stills(args.tag, high, args.sockets)
    if args.low:
        stills(args.tag + "-low", [low], args.sockets)

    if not args.bake:
        return

    kc.bake_high_to_low(low, high, NAME, size=args.size, extrusion=0.0025)
    result = kc.qa([low])
    print("heartbeat_sensor: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("heartbeat_sensor: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("heartbeat_sensor: QA warning %s" % line)
    for obj in high:
        obj.hide_set(True)
        obj.hide_render = True
    kc.export_glb(NAME, [low])
    kc.save_blend(NAME)
    stills("baked", [low], args.sockets)
    print("heartbeat_sensor: low %d tris, %s mm" % (kc.tris([low]), kc.dimensions_mm([low])))


main()
