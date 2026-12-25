"""Varnished furniture glued up from thin veneers that lie flat to the gun's sides: a curve cut
through them shows them as lines, and a flat side as broad figure."""
import math
from collections import namedtuple

from . import markings, shading
from .mesh import mm_ as mm

SPEC = dict(base=(0.104, 0.0365, 0.0150), rough=(0.52, 0.62), metal=0.0, wear_col=(0.165, 0.085, 0.042),
            wear_rough=0.6, wear=0.45, grime=0.5, peel=0.10)

Colours = namedtuple("Colours", "dark glue line pale pore cross stain dent")
BROWN = Colours((0.046, 0.0155, 0.0072), (0.024, 0.0090, 0.0050), (0.066, 0.023, 0.0098), (0.165, 0.068, 0.028),
                (0.030, 0.0115, 0.0060), (0.034, 0.0125, 0.0064), (0.052, 0.0190, 0.0088), (0.034, 0.0160, 0.0095))


def spec(tint=(1.0, 1.0, 1.0), **kw):
    """A finish for the wood, its colours multiplied by `tint`."""
    return dict(SPEC, base=_tinted(SPEC["base"], tint), wear_col=_tinted(SPEC["wear_col"], tint), **kw)


def _tinted(colour, tint):
    return tuple(c * t for c, t in zip(colour, tint))


class Laminate:
    """`ply` is a veneer's thickness and `turn` how far the grain leans from the gun's length, in
    degrees about X. `paint` and `height` go in a finish's extras."""

    def __init__(self, ply=mm(1.7), turn=0.0, tint=(1.0, 1.0, 1.0), colours=BROWN):
        self.ply, self.turn = ply, turn
        self.colours = Colours(*(_tinted(c, tint) for c in colours))
        self.bare = _tinted(SPEC["wear_col"], tint)

    def _along(self, g, co):
        if not self.turn:
            return co
        return g.node("ShaderNodeVectorRotate", {"Vector": co, "Angle": math.radians(self.turn)},
                      rotation_type="X_AXIS").outputs[0]

    @staticmethod
    def _noise(g, co, stretch, scale, **kw):
        return g.noise(shading._stretched(g, co, stretch), scale, **kw)

    def _layers(self, g, co):
        slow = self._noise(g, co, (1.0, 0.30, 1.0), 24.0, detail=2.0, rough=0.5)
        fine = self._noise(g, co, (1.0, 0.08, 1.0), 260.0, detail=2.0)
        shift = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", slow, 0.5), self.ply * 2.5),
                       g.math("MULTIPLY", g.math("SUBTRACT", fine, 0.5), self.ply * 0.3))
        x = markings.xyz(g, co)["X"]
        wave = g.math("SINE", g.math("MULTIPLY", g.math("ADD", x, shift), math.pi / self.ply))
        return g.ramp(wave, -0.15, 0.55), g.ramp(g.math("ABSOLUTE", wave), 0.30, 0.05)

    def _pores(self, g, co):
        return self._noise(g, co, (1.0, 0.020, 1.0), 1900.0, detail=3.0)

    def paint(self, g, co, m, col, rough, wear):
        co, c = self._along(g, co), self.colours

        def over(col, colour, much, how):
            return g.mixc(g.math("MULTIPLY", how, much), col, colour)
        dark, glue = self._layers(g, co)
        long = self._noise(g, co, (1.0, 0.030, 1.0), 420.0, detail=4.0, distortion=0.6)
        # the veneers between run the other way
        cross = self._noise(g, co, (1.0, 1.0, 0.030), 900.0, detail=3.0)
        col = over(col, c.dark, 0.78, dark)
        col = over(col, c.glue, 0.55, glue)
        col = over(col, c.line, 0.45, g.math("MULTIPLY", g.ramp(long, 0.42, 0.68), g.math("SUBTRACT", 1.0, dark)))
        col = over(col, c.pale, 0.28, g.ramp(long, 0.50, 0.30))
        col = over(col, c.pore, 0.40, g.ramp(self._pores(g, co), 0.54, 0.74))
        col = over(col, c.cross, 0.35, g.math("MULTIPLY", g.ramp(cross, 0.52, 0.72), dark))
        col = over(col, c.stain, 0.40, g.ramp(g.noise(co, 14.0, detail=3.0), 0.46, 0.72))
        dents = g.ramp(self._noise(g, co, (1.0, 0.45, 1.0), 120.0, detail=3.0, rough=0.6), 0.66, 0.73)
        col = over(col, c.dent, 0.45, dents)
        return over(col, self.bare, 0.85, wear), g.mixf(dents, rough, 0.70), 0.0, None

    def height(self, g, co):
        co = self._along(g, co)
        _, glue = self._layers(g, co)
        return g.math("MULTIPLY", g.math("ADD", self._pores(g, co), glue), -0.10)
