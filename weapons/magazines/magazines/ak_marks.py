import os

import bpy

from weapon_kit import shading as kit
from weapon_kit.decal import Decal, project

from . import ak

mm = ak.mm

PLUM_COLOUR = (0.04243, 0.01253, 0.01662)
PLUM_ROUGHNESS = 0.48517
BAKELITE_COLOUR = (0.22605, 0.03922, 0.00791)
BAKELITE_ROUGHNESS = 0.58458
POLYMER_COLOUR = (0.00493, 0.00485, 0.00482)
PLUM_UV = ((0.02, 0.29), (0.02, 0.62))
PLUM_YZ = ((mm(-130.0), mm(10.0)), (mm(-180.0), mm(25.0)))

STAMPED = (0.006, 0.006, 0.0065)
STAMPED_ROUGH = 0.65
LIP = (0.05, 0.05, 0.052)
LIP_OFFSET = mm(0.25)
STAMP_DEPTH = 1.0
WITNESS_R = mm(1.5)
HOLE = (0.003, 0.003, 0.003)


def _xyz(g, v):
    return g.node("ShaderNodeSeparateXYZ", {"Vector": v}).outputs


def _length2(g, a, b):
    return g.math("SQRT", g.math("ADD", g.math("MULTIPLY", a, a), g.math("MULTIPLY", b, b)))


def spine(g, co, magazine, l, shift=0.0):
    c = magazine.c
    base, _, t = c.at(l)
    p = _xyz(g, co)
    dy = g.math("SUBTRACT", p["Y"], base.x)
    dz = g.math("SUBTRACT", p["Z"], base.y)
    v = g.math("ADD", g.math("ADD", g.math("MULTIPLY", dy, t.x), g.math("MULTIPLY", dz, t.y)),
               shift)
    radial = _length2(g, g.math("SUBTRACT", p["Y"], c.centre.x),
                      g.math("SUBTRACT", p["Z"], c.centre.y))
    back = c.radius + magazine.v.spine[1]
    on_strip = g.ramp(radial, back - mm(0.4), back - mm(0.2))
    nrm = _xyz(g, g.node("ShaderNodeNewGeometry").outputs["Normal"])
    out = g.math("ADD", g.math("MULTIPLY", nrm["Y"], -_n(c, l)[0]),
                 g.math("MULTIPLY", nrm["Z"], -_n(c, l)[1]))
    gate = g.math("MULTIPLY", on_strip, g.ramp(out, 0.6, 0.8))
    return p["X"], v, gate


def _n(c, l):
    _, n, _ = c.at(l)
    return (n.x, n.y)


def izhmash():
    d = Decal("AK762_Izhmash", (mm(-4.5), mm(-5.0), mm(9.0), mm(10.0)))
    s = mm(0.6)
    a, b, c = (0.0, mm(-4.04)), (mm(-3.5), mm(2.02)), (mm(3.5), mm(2.02))
    for p, q in ((a, b), (b, c), (c, a)):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = (dx * dx + dy * dy) ** 0.5
        ox, oy = -dy / n * s / 2, dx / n * s / 2
        d.shape([(p[0] - ox, p[1] - oy), (q[0] - ox, q[1] - oy), (q[0] + ox, q[1] + oy),
                 (p[0] + ox, p[1] + oy)])
    d.shape([(mm(-0.3), mm(1.1)), (mm(0.3), mm(1.1)), (mm(0.3), mm(-0.9)), (mm(-0.3), mm(-0.9))])
    d.shape([(mm(-1.1), mm(-0.8)), (mm(1.1), mm(-0.8)), (0.0, mm(-2.6))])
    return d


_decals = {}


def decal(name):
    if name not in _decals:
        _decals[name] = {"izhmash": izhmash, "four": ink_four}[name]()
    return _decals[name]


def images():
    return [decal(n).name for n in ("izhmash", "four")]


def mark(g, co, magazine, shift=0.0):
    u, v, gate = spine(g, co, magazine, magazine.v.mark, shift)
    return project(g, decal("izhmash"), u, v, gate)


def witness(g, co, magazine):
    u, v, gate = spine(g, co, magazine, magazine.v.witness)
    r = _length2(g, u, v)
    return g.math("MULTIPLY", g.math("SUBTRACT", 1.0, g.ramp(r, WITNESS_R - mm(0.15),
                                                             WITNESS_R + mm(0.15))), gate)


def zone(g):
    return g.node("ShaderNodeAttribute", attribute_type="GEOMETRY",
                  attribute_name=ak.WEAR_ZONE).outputs["Factor"]


def crowns(g, co, magazine):
    x = g.math("ABSOLUTE", _xyz(g, co)["X"])
    half = magazine.c.half
    return g.ramp(x, half + mm(0.6), half + mm(0.95))


def zoned(col, rough, wear, g, co, m, magazine=None, crown=0.5):
    z = g.math("MAXIMUM", kit.handled(g, 0.15), zone(g))
    if magazine is not None:
        z = g.math("MAXIMUM", z, g.math("MULTIPLY", crowns(g, co, magazine), crown))
    wear = kit.zone_wear(g, co, m, wear, z, 0.9)
    z = zone(g)
    lips = g.ramp(z, 0.9, 0.99)
    rough = g.mixf(g.math("MULTIPLY", lips, 0.5), rough, 0.3)
    return col, rough, wear


def stamped(g, co, magazine, col, rough, wear):
    if magazine.v.mark is not None:
        cut = mark(g, co, magazine)
        lip = g.math("MULTIPLY", mark(g, co, magazine, -LIP_OFFSET),
                     g.math("SUBTRACT", 1.0, cut), clamp=True)
        col = g.mixc(lip, col, LIP)
        col = g.mixc(cut, col, STAMPED)
        rough = g.mixf(cut, rough, STAMPED_ROUGH)
        wear = g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, cut))
    if magazine.v.witness is not None:
        hole = witness(g, co, magazine)
        col = g.mixc(hole, col, HOLE)
        rough = g.mixf(hole, rough, 0.9)
        wear = g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, hole))
    return col, rough, wear


def stamped_height(g, co, magazine):
    h = 0.0
    if magazine.v.mark is not None:
        h = g.math("SUBTRACT", h, g.math("MULTIPLY", mark(g, co, magazine), STAMP_DEPTH))
    if magazine.v.witness is not None:
        h = g.math("SUBTRACT", h, g.math("MULTIPLY", witness(g, co, magazine), 2.0))
    return h


def plum(g, co):
    return PLUM_COLOUR, PLUM_ROUGHNESS


def bakelite(g, co):
    return BAKELITE_COLOUR, BAKELITE_ROUGHNESS


def polymer(g, co):
    return POLYMER_COLOUR


def ink_four():
    d = Decal("AK545_Ink4", (mm(-58.0), mm(-9.0), mm(12.0), mm(10.0)))
    d.text(["4"], mm(-52.0), mm(-1.0), height=mm(6.0), cut=False, paint="white")
    return d


def ink(g, co, decal_name, half):
    p = _xyz(g, co)
    nrm = _xyz(g, g.node("ShaderNodeNewGeometry").outputs["Normal"])
    outer = g.ramp(p["X"], half - mm(0.2), half + mm(0.1))
    gate = g.math("MULTIPLY", g.ramp(nrm["X"], 0.8, 0.95), outer)
    return project(g, decal(decal_name), p["Y"], p["Z"], gate, "Green")


def tinted(g, colour, factor):
    v = g.node("ShaderNodeVectorMath", operation="MULTIPLY")
    g.put(v.inputs[0], colour)
    v.inputs[1].default_value = factor
    return v.outputs[0]
