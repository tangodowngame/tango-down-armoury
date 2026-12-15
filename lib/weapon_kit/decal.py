import math

import bpy
import numpy as np

PX = 0.00004
SS = 2


def _blank(w, h, px):
    return np.zeros((round(h / px) * SS, round(w / px) * SS), bool)


def fill_triangles(grid, tris, x0, y0, px=PX):
    cell = px / SS
    h, w = grid.shape
    for t in tris:
        (ax, ay), (bx, by), (cx, cy) = (((p[0] - x0) / cell, (p[1] - y0) / cell) for p in t)
        i0, i1 = max(math.floor(min(ax, bx, cx)), 0), min(math.ceil(max(ax, bx, cx)), w)
        j0, j1 = max(math.floor(min(ay, by, cy)), 0), min(math.ceil(max(ay, by, cy)), h)
        if i0 >= i1 or j0 >= j1:
            continue
        xs, ys = np.meshgrid(np.arange(i0, i1) + 0.5, np.arange(j0, j1) + 0.5)
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12:
            continue
        l1 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / d
        l2 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / d
        grid[j0:j1, i0:i1] |= (l1 >= 0) & (l2 >= 0) & (l1 + l2 <= 1)


def text_tris(text, height, x, y, align="CENTER", spacing=1.0, font=None):
    cu = bpy.data.curves.new("_marking_text", "FONT")
    cu.body = text
    if font is not None:
        cu.font = font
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


def poly_tris(points):
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    tris = tessellate_polygon([[Vector((p[0], p[1], 0.0)) for p in points]])
    return [np.array([points[i] for i in t]) for t in tris]


class Decal:

    def __init__(self, name, window, px=PX):
        self.name = name
        self.window = window
        self.px = px
        w, h = window[2:]
        self.layers = {k: _blank(w, h, px) for k in ("cut", "white", "red")}
        self.tris = {k: [] for k in self.layers}

    def text(self, lines, x, y_top, height, pitch=1.6, align="CENTER", spacing=1.0,
             cut=True, paint=None):
        for k, line in enumerate(lines):
            tris = text_tris(line, height, x, y_top - height - k * height * pitch, align,
                             spacing)
            self._add(tris, cut, paint)

    def shape(self, points, cut=True, paint=None):
        self._add(poly_tris(points), cut, paint)

    def _add(self, tris, cut, paint):
        if cut:
            self.tris["cut"] += tris
        if paint:
            self.tris[paint] += tris

    def image(self):
        img = bpy.data.images.get(self.name)
        if img is not None:
            return img
        u0, v0 = self.window[:2]
        for k, grid in self.layers.items():
            fill_triangles(grid, self.tris[k], u0, v0, self.px)
        h, w = self.layers["cut"].shape

        def down(grid):
            return grid.reshape(h // SS, SS, w // SS, SS).mean(axis=(1, 3)).astype(np.float32)
        img = bpy.data.images.new(self.name, w // SS, h // SS, alpha=False, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        rgba = np.ones((h // SS, w // SS, 4), np.float32)
        rgba[..., 0] = down(self.layers["cut"])
        rgba[..., 1] = down(self.layers["white"])
        rgba[..., 2] = down(self.layers["red"])
        img.pixels.foreach_set(rgba.ravel())
        return img


def project(g, decal, u, v, gate, channel="Red"):
    u0, v0, w, h = decal.window
    uu = g.math("DIVIDE", g.math("SUBTRACT", u, u0), w)
    vv = g.math("DIVIDE", g.math("SUBTRACT", v, v0), h)
    vec = g.node("ShaderNodeCombineXYZ", {"X": uu, "Y": vv, "Z": 0.0})
    tex = g.node("ShaderNodeTexImage", {"Vector": vec.outputs[0]}, image=decal.image(),
                 extension="CLIP", interpolation="Cubic")
    value = g.node("ShaderNodeSeparateColor", {"Color": tex.outputs["Color"]}).outputs[channel]
    return g.math("MULTIPLY", value, gate)
