"""Relief and paint the pistols share."""
import math

from .. import markings, shading


def diamonds(g, y, z, pitch, height):
    """Chequering: 1 at each point and 0 in the grooves, `pitch` along the gun and `height` up."""
    low = 1.0
    for sign in (1.0, -1.0):
        u = g.math("ADD", g.math("DIVIDE", y, pitch), g.math("MULTIPLY", z, sign / height))
        off = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", u), 0.5))
        low = g.math("MINIMUM", g.math("SUBTRACT", 1.0, g.math("MULTIPLY", off, 2.0)), low)
    return low


def disc(g, u, v, at, r, soft):
    """1 inside a circle of the plane (u, v)."""
    flat = g.node("ShaderNodeCombineXYZ", {"X": g.math("SUBTRACT", u, at[0]),
                                           "Y": g.math("SUBTRACT", v, at[1]), "Z": 0.0})
    length = g.node("ShaderNodeVectorMath", {"Vector": flat.outputs[0]},
                    operation="LENGTH").outputs["Value"]
    return g.math("SUBTRACT", 1.0, g.ramp(length, r - soft, r + soft))


def sight_dots(g, co, dots, r, soft=0.0001, prop="dots"):
    """Dots at (x, z) on faces turned to the shooter, on objects with the property."""
    w, n = markings.world(g, co), markings.normal(g)
    total = 0.0
    for at in dots:
        total = g.math("MAXIMUM", disc(g, w["X"], w["Z"], at, r, soft), total)
    return g.math("MULTIPLY", g.math("MULTIPLY", total, g.ramp(n["Y"], 0.6, 0.8)), g.attr(prop))


def side_dot(g, co, at, r, soft=0.0001, prop="side_dot"):
    """A dot at (y, z) on both sides."""
    w, n = markings.world(g, co), markings.normal(g)
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.9, 0.97)
    return g.math("MULTIPLY", g.math("MULTIPLY", disc(g, w["Y"], w["Z"], at, r, soft), side),
                  g.attr(prop))


def strap_lines(g, co, z0, z1, y_front, pitch, soft=0.002, prop="strap_lines"):
    """Fine grooves down the front and back straps between two heights, none forward of y_front."""
    w, n = markings.world(g, co), markings.normal(g)
    faces = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", n["X"]), 0.55, 0.75))
    faces = g.math("MULTIPLY", faces, g.ramp(w["Y"], y_front, y_front + soft / 4))
    lines = g.ramp(g.math("COSINE", g.math("MULTIPLY", w["X"], 2 * math.pi / pitch)), 0.2, 0.9)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", lines, faces),
                                     shading.band(g, w["Z"], z0, z1, soft)), g.attr(prop))


def cross_ribs(g, co, z0, z1, pitch, facing, soft=0.001, prop="cross_ribs"):
    """Fine grooves across a strap between two heights, on faces turned forward (facing -1) or
    back (facing 1)."""
    w, n = markings.world(g, co), markings.normal(g)
    faces = g.ramp(g.math("MULTIPLY", n["Y"], float(facing)), 0.35, 0.6)
    lines = g.ramp(g.math("COSINE", g.math("MULTIPLY", w["Z"], 2 * math.pi / pitch)), 0.2, 0.9)
    return g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", lines, faces),
                                     shading.band(g, w["Z"], z0, z1, soft)), g.attr(prop))


def lattice(g, y, z, along, down, ridge=1.0):
    """Chequering whose two rows of grooves lie at any angles: 1 at each point and 0 in the grooves.
    `along` and `down` are the steps, (y, z), from one point to the next in each row, and `ridge`
    above 1 draws each point out into a ridge down its column."""
    area = along[0] * down[1] - along[1] * down[0]
    low = 1.0
    for a, b, steep in ((down[1], -down[0], 1.0), (-along[1], along[0], ridge)):
        u = g.math("ADD", g.math("MULTIPLY", y, a / area), g.math("MULTIPLY", z, b / area))
        off = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("ADD", u, 500.0)), 0.5))
        low = g.math("MINIMUM", g.math("MULTIPLY", g.math("SUBTRACT", 1.0, g.math("MULTIPLY", off, 2.0)), steep), low)
    return low
