import math

from weapon_kit import mesh

from .frame import mm

EAR = mm(3.0)
POST_R = mm(0.9)
NOTCH_W = mm(2.0)
NOTCH_D = mm(1.8)
DRUM_PROUD = mm(1.2)


def ears(tower, half):
    def build(bm):
        for s in (1, -1):
            x0, x1 = sorted((s * (half - EAR), s * half))
            mesh.slab(bm, tower, x0, x1, mm(1.0))
    return build


def window(outline):
    def build(bm):
        mesh.prism(bm, outline, -mm(14.0), mm(14.0))
    return build


def post(drum, drum_r, top_z, half):
    y, z = drum

    def build(bm):
        x = half + DRUM_PROUD
        mesh.cylinder(bm, (-x, y, z), (x, y, z), drum_r, 16)
        h = top_z - z
        mesh.lathe(bm, [(0, POST_R), (h - POST_R, POST_R), (h - POST_R * 0.3, POST_R * 0.7),
                        (h, 0.0)], (0, y, z), (0, 0, 1), 10)
    return build


def notch(y0, y1, top_z):
    def build(bm):
        r = NOTCH_W / 2
        zc = top_z - NOTCH_D + r
        u = [(r * math.cos(a), zc + r * math.sin(a))
             for a in (math.pi + math.pi * k / 8 for k in range(9))]
        u += [(r, top_z + mm(3.0)), (-r, top_z + mm(3.0))]
        mesh.extrude_y(bm, u, min(y0, y1) - mm(1.0), max(y0, y1) + mm(1.0))
    return build
