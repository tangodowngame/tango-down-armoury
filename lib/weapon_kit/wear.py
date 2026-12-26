"""Thin, even wear along the edges of a dark finish. The kit's own mask (`shading.masks`) reaches four
times as far in and comes and goes in stretches, which leaves pale smudges on flat sides."""
from .mesh import mm_ as mm


def edges(g, co, m, reach=mm(0.55), level=0.62, zone=None):
    """`level` is how bare an edge is from 0 to 1, and `zone` a mask of where hands rub it barer.
    Put the result in m["rub"] as well as in the wear."""
    geo = g.node("ShaderNodeNewGeometry")
    bevel = g.node("ShaderNodeBevel", {"Radius": reach}, samples=16).outputs["Normal"]
    dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.put(dot.inputs[0], bevel)
    g.put(dot.inputs[1], geo.outputs["Normal"])
    edge = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", 1.0, dot.outputs["Value"]), 0.004, 0.09), g.ramp(m["ao"], 0.86, 0.98))
    most = level if zone is None else g.math("ADD", level, g.math("MULTIPLY", zone, 0.3))
    most = g.math("MULTIPLY", most, g.math("ADD", 0.65, g.math("MULTIPLY", g.noise(co, 60.0, detail=2.0), 0.7)))
    chips = g.math("MULTIPLY", g.noise(co, 900.0, detail=4.0, rough=0.6), 0.5)
    return g.math("MULTIPLY", g.math("MULTIPLY", edge, most), g.math("SUBTRACT", 1.1, chips), clamp=True)
