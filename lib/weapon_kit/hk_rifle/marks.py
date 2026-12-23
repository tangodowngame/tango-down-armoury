"""Engraved and paint-filled markings on a receiver and housing: white above a height, red
below it."""
from .. import markings
from ..mesh import mm_ as mm

SIGN = {"left": 1, "right": -1}
WHITE_FILL = (0.30, 0.29, 0.27)
RED_FILL = (0.22, 0.030, 0.018)
BOOST = 1.9


class Engraving:
    """`decal(side)` gives each side's Decal, `skin_x` the half width marked faces stand beyond.
    `paint` and `height` go in a finish's extras; only objects with the "markings" property
    show them."""

    def __init__(self, decal, skin_x, red_below, white=WHITE_FILL, red=RED_FILL):
        self.decal, self.skin_x, self.red_below = decal, skin_x, red_below
        self.white, self.red = white, red

    def _side(self, g, w, n, side, channel, above):
        s = SIGN[side]
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        z = g.math("ADD", w["Z"], above) if above else w["Z"]
        out = g.ramp(g.math("SUBTRACT", g.math("MULTIPLY", w["X"], float(s)), self.skin_x),
                     mm(-0.3), mm(0.3))
        faces = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.7, 0.85)
        return markings.project(g, self.decal(side), u, z, g.math("MULTIPLY", out, faces), channel)

    def _marks(self, g, co, channel="Red", above=0.0):
        w, n = markings.world(g, co), markings.normal(g)
        both = g.math("ADD", self._side(g, w, n, "left", channel, above),
                      self._side(g, w, n, "right", channel, above), clamp=True)
        return g.math("MULTIPLY", both, g.ramp(g.attr("markings"), 0.4, 0.6))

    def paint(self, g, co, m, col, rough, wear):
        mark = self._marks(g, co)
        lip = markings.lip(g, mark, self._marks(g, co, above=markings.LIP_OFFSET))
        kept = g.math("SUBTRACT", 1.0, g.ramp(g.noise(co, 900.0, detail=4.0), 0.52, 0.70))
        filled = g.math("MULTIPLY", self._marks(g, co, "Green"), kept)
        red = g.ramp(g.math("SUBTRACT", self.red_below, markings.world(g, co)["Z"]), 0.0, mm(0.2))
        fill = g.mixc(red, self.white, self.red)

        def paint(col, rough, metal):
            col = g.mixc(g.math("MULTIPLY", mark, 0.85), col, markings.ENGRAVED)
            col = g.mixc(g.math("MULTIPLY", lip, 0.7), col, markings.LIP)
            col = g.mixc(g.math("MULTIPLY", filled, 0.85), col, fill)
            return (col, g.mixf(mark, rough, markings.ENGRAVED_ROUGH), g.mixf(mark, metal, 0.0))
        return col, rough, wear, paint

    def height(self, g, co):
        return g.math("MULTIPLY", self._marks(g, co), -markings.ENGRAVE)
