"""What the open case shows: the timer box, its lamps and key, and the wrapped blocks."""
import math

import bmesh
import bpy
from mathutils import Vector

from . import sizes as z
from .case import ALONG_U
from .shapes import TO_WORLD, Shape, frame, inset, rrect

PANEL = frame((0, z.BOX_SIDE[1][0], z.BOX_SIDE[1][1]), (1, 0, 0), (0, math.cos(z.PANEL_LEAN), math.sin(z.PANEL_LEAN)))


def on_panel(across, up, out=0.0, turn=0.0):
    a = math.radians(turn)
    return PANEL @ frame((across, up, out), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0))


def oblong(half_x, half_y, height):
    return [(half_x, half_y, height), (-half_x, half_y, height), (-half_x, -half_y, height), (half_x, -half_y, height)]


def box(high):
    s = Shape("box")
    side = list(z.BOX_SIDE)[::-1]
    small = inset(side, 2.0)
    rings = [[(v, w, u) for v, w in loop] for loop, u in
             ((small, -z.BOX_U), (side, 2 - z.BOX_U), (side, z.BOX_U - 2), (small, z.BOX_U))]
    s.loft(rings, "paint", place=ALONG_U, skip=(5,), weight=1.0)
    s.share(2.4, lambda n: n.x > 0.4 and n.z > 0.4)

    fx, fy = z.FACE[0] / 2 - 0.5, z.FACE[1] / 2 - 0.5
    place = on_panel(*z.FACE_AT)
    s.loft([oblong(fx + 6, fy + 6, -0.5), oblong(fx + 6, fy + 6, 3.4), oblong(fx + 4.6, fy + 4.6, 4.8),
            oblong(fx + 1, fy + 1, 4.8), oblong(fx, fy, 1.2)], "bezel", first=False, last=False, weight=1.6, place=place)
    for _, across, words in z.LAMPS:
        s.lathe([(10, -0.4), (10, 2.6), (8.8, 3.8), (7.4, 3.8), (7.2, 1.2)], 14, "steel", on_panel(across, z.LAMP_UP),
                weight=1.6)
        if high:
            s.text(words, 6.6, "lettering", on_panel(across, 25.4))
    s.lathe([(10, -0.4), (10, 2.2), (8.6, 3.4), (7.6, 3.4), (7.2, 5.0)], 14, "steel", on_panel(*z.KEY_AT), weight=1.6,
            cap=True)
    for points in z.WIRES.values():
        s.lathe([(5.2, -0.6), (5.2, 2.0), (4.2, 3.0), (3.0, 3.0)], 10, "rubber",
                frame((points[0][0], 12.0, z.OUT), (1, 0, 0), (0, 0, 1)))
    if high:
        s.box((-8.2, -1.6, 4.4), (8.2, 1.6, 5.25), "dark", drop=("-z",), place=on_panel(*z.KEY_AT, 0, z.KEY_TURN))
        for up in (4.5, z.PANEL_LENGTH - 4.5):
            s.lathe([(2.4, -0.2), (2.4, 0.5), (1.8, 0.9), (0, 0.9)], 16, "steel", on_panel(131.5, up))
        s.box((31, 6, -0.4), (92, 19, 0.35), "hazard", drop=("-z",), place=PANEL)
        for k in range(7):
            s.box((-36 + 12 * k - 2, 70, 102.6), (-36 + 12 * k + 2, 104, 103.12), "dark", drop=("-z",))
    return s


def lens(name, across, high):
    s = Shape("lamp_" + name)
    s.lathe([(6.8, 1.4), (6.8, 4.4), (5.4, 7.0), (3.0, 8.5), (0, 9.0)], 14, "lens_" + name.lower(),
            on_panel(across, z.LAMP_UP), weight=2.2)
    return s


def key(high):
    s = Shape("key")
    place = on_panel(*z.KEY_AT, 0, z.KEY_TURN)
    s.box((-3.6, -2.6, 4.2), (3.6, 2.6, 13), "brass", drop=("-z",), weight=2.0, place=place)
    outer = [(9.5 * math.cos(a), 21 + 9.5 * math.sin(a)) for a in (math.pi / 5 * (k + 0.5) for k in range(10))]
    inner = [(3.2 * math.cos(a), 24 + 3.2 * math.sin(a)) for a in (math.pi / 5 * (k + 0.5) for k in range(10))]
    rings = [[(x, y, t) for x, y in loop] for loop, t in ((inner, -1.4), (outer, -1.4), (outer, 1.4), (inner, 1.4),
                                                          (inner, -1.4))]
    s.loft(rings, "brass", first=False, last=False, weight=2.0, place=place @ frame((0, 0, 0), (1, 0, 0), (0, 0, 1)))
    bmesh.ops.remove_doubles(s.bm, verts=s.bm.verts[:], dist=1e-6)
    return s


def blocks(high):
    s = Shape("blocks")
    for u, lift, turn in z.BLOCKS:
        a = math.radians(turn)
        place = frame((u, -75, 0), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0))
        top = z.BLOCK_TOP + lift
        s.loft([[(x, y, w) for x, y, _ in rrect(hx, hy, r, 1)] for hx, hy, r, w in
                ((31.5, 45, 3, 37), (32.5, 46, 3.5, 44), (32.5, 46, 3.5, top - 5), (30.5, 44, 3.5, top - 1.2),
                 (24, 37, 3.5, top))], "wrap", first=False, place=place)
        if high:
            s.box((-6, -46, top - 0.5), (10, 44, top + 0.25), "wrap", place=place, drop=("-z",))
            for x in (-1, 1):
                s.box((x * 16 - 9, -46.5, 46), (x * 16 + 9, -45.6, top - 6), "wrap", place=place, drop=("+y",))
    return s


def bands(high):
    s = Shape("bands")
    for v in z.BANDS:
        half = [((0, 68.5), (0, 65.5)), ((67.5, 68.9), (67.5, 65.9)), ((132, 68.6), (131, 65.6)),
                ((137.4, 62), (134.4, 61)), ((137.4, 39), (134.4, 39))]
        path = [((-o[0], o[1]), (-i[0], i[1])) for o, i in half[:0:-1]] + half
        rings = [[(i[0], v + 11, i[1]), (o[0], v + 11, o[1]), (o[0], v - 11, o[1]), (i[0], v - 11, i[1])]
                 for o, i in path]
        s.loft(rings, "tape", first=False, last=False, skip=(3,))
    return s


def patches(ends, high):
    s = Shape("patches")
    for k, end in enumerate(ends):
        place = frame((end[0], -85, 0), (1, 0.05 * (k - 2), 0), (-0.05 * (k - 2), 1, 0))
        s.loft([rrect(12.5, 9.5, 3, 1, 64.8), rrect(12.5, 9.5, 3, 1, 67.8), rrect(6, 7.5, 2.5, 1, end[2] + 4.6)],
               "tape", first=False, place=place, sharp=60)
    return s


def timer_face():
    """A flat rectangle of its own, with the whole of its picture across it."""
    mesh = bpy.data.meshes.new("Bomb_TimerFace")
    x, y = z.FACE[0] / 2, z.FACE[1] / 2
    place = on_panel(*z.FACE_AT, 1.6)
    corners = [TO_WORLD @ place @ Vector(p) for p in ((-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0))]
    mesh.from_pydata(corners, [], [(0, 1, 2, 3)])
    layer = mesh.uv_layers.new(name="UVMap")
    for loop, uv in zip(layer.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop.uv = uv
    return mesh
