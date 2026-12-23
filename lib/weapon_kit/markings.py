import math

import bpy
import numpy as np

from .mesh import mm_ as mm

PX = mm(0.04)
SS = 2
LETTER = mm(2.6)

ENGRAVED = (0.012, 0.012, 0.013)
ENGRAVED_ROUGH = 0.68
LIP = (0.070, 0.070, 0.073)
LIP_OFFSET = mm(0.2)
ENGRAVE = 1.2


def _blank(w, h):
    return np.zeros((int(round(h / PX)) * SS, int(round(w / PX)) * SS), bool)


def _fill_triangles(grid, tris, x0, y0):
    cell = PX / SS
    h, w = grid.shape
    for t in tris:
        (ax, ay), (bx, by), (cx, cy) = (((p[0] - x0) / cell, (p[1] - y0) / cell) for p in t)
        i0, i1 = max(int(math.floor(min(ax, bx, cx))), 0), min(int(math.ceil(max(ax, bx, cx))), w)
        j0, j1 = max(int(math.floor(min(ay, by, cy))), 0), min(int(math.ceil(max(ay, by, cy))), h)
        if i0 >= i1 or j0 >= j1:
            continue
        xs, ys = np.meshgrid(np.arange(i0, i1) + 0.5, np.arange(j0, j1) + 0.5)
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        inside = (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)
        grid[j0:j1, i0:i1] |= inside


def _text_tris(text, height, x, y, align="CENTER", spacing=1.0):
    cu = bpy.data.curves.new("_marking_text", "FONT")
    cu.body = text
    cu.size = height / 0.73
    cu.align_x = align
    cu.space_character = spacing
    cu.fill_mode = "FRONT"
    ob = bpy.data.objects.new("_marking_text", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    me.calc_loop_triangles()
    co = np.array([v.co[:2] for v in me.vertices]) if len(me.vertices) else np.zeros((0, 2))
    tris = [co[list(t.vertices)] + (x, y) for t in me.loop_triangles]
    ev.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(cu)
    return tris


def _poly_tris(points, cx, cy, scale, flip=False):
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    pts = [((-x if flip else x) * scale + cx, y * scale + cy) for x, y in points]
    tris = tessellate_polygon([[Vector((p[0], p[1], 0.0)) for p in pts]])
    return [np.array([pts[i] for i in t]) for t in tris]


def _ring(grid, cx, cy, r, width, x0, y0):
    cell = PX / SS
    h, w = grid.shape
    xs, ys = np.meshgrid(x0 + (np.arange(w) + 0.5) * cell, y0 + (np.arange(h) + 0.5) * cell)
    d = np.hypot(xs - cx, ys - cy)
    grid |= (d <= r) & (d >= r - width)


class Decal:

    def __init__(self, name, window):
        self.name = name
        self.window = window
        u0, v0, w, h = window
        self.grid = _blank(w, h)
        self.filled = _blank(w, h)
        self.tris = []
        self.fill_tris = []

    def text(self, lines, x, y_top, height=LETTER, pitch=1.6, align="CENTER", spacing=1.0,
             filled=False):
        for k, line in enumerate(lines):
            tris = _text_tris(line, height, x, y_top - height - k * height * pitch, align,
                              spacing)
            self.tris += tris
            if filled:
                self.fill_tris += tris

    def shape(self, points, cx, cy, radius, flip=False, filled=False):
        tris = _poly_tris(points, cx, cy, radius, flip)
        self.tris += tris
        if filled:
            self.fill_tris += tris

    def ring(self, cx, cy, r, width):
        u0, v0 = self.window[:2]
        _ring(self.grid, cx, cy, r, width, u0, v0)

    def dot(self, cx, cy, r, filled=False):
        u0, v0 = self.window[:2]
        _ring(self.grid, cx, cy, r, r, u0, v0)
        if filled:
            _ring(self.filled, cx, cy, r, r, u0, v0)

    def image(self):
        img = bpy.data.images.get(self.name)
        if img is not None:
            return img
        u0, v0 = self.window[:2]
        _fill_triangles(self.grid, self.tris, u0, v0)
        _fill_triangles(self.filled, self.fill_tris, u0, v0)
        h, w = self.grid.shape

        def down(grid):
            return grid.reshape(h // SS, SS, w // SS, SS).mean(axis=(1, 3)).astype(np.float32)
        img = bpy.data.images.new(self.name, w // SS, h // SS, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        rgba = np.ones((h // SS, w // SS, 4), np.float32)
        rgba[..., 0] = rgba[..., 2] = down(self.grid)
        rgba[..., 1] = down(self.filled)
        img.pixels.foreach_set(rgba.ravel())
        return img


def xyz(g, co):
    return g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs


def world(g, co):
    info = g.node("ShaderNodeObjectInfo")
    add = g.node("ShaderNodeVectorMath", operation="ADD")
    g.put(add.inputs[0], co)
    g.put(add.inputs[1], info.outputs["Location"])
    return xyz(g, add.outputs[0])


def normal(g):
    geo = g.node("ShaderNodeNewGeometry")
    return xyz(g, geo.outputs["Normal"])


def project(g, decal, u, v, gate, channel="Red"):
    u0, v0, w, h = decal.window
    uu = g.math("DIVIDE", g.math("SUBTRACT", u, u0), w)
    vv = g.math("DIVIDE", g.math("SUBTRACT", v, v0), h)
    vec = g.node("ShaderNodeCombineXYZ", {"X": uu, "Y": vv, "Z": 0.0})
    tex = g.node("ShaderNodeTexImage", {"Vector": vec.outputs[0]}, image=decal.image(),
                 extension="CLIP", interpolation="Cubic")
    paint = g.node("ShaderNodeSeparateColor", {"Color": tex.outputs["Color"]}).outputs[channel]
    return g.math("MULTIPLY", paint, gate)


def lip(g, mark, above):
    return g.math("MULTIPLY", above, g.math("SUBTRACT", 1.0, mark), clamp=True)
