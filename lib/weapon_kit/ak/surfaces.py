"""Birch furniture and worn blued steel."""
import math

from .. import markings, shading
from ..mesh import mm_ as mm

BIRCH = dict(base=(0.031, 0.0142, 0.0086), rough=(0.52, 0.66), metal=0.0, wear_col=(0.150, 0.080, 0.040),
             wear_rough=0.62, wear=0.6, grime=0.7, peel=0.12)
BLUED = dict(shading.FINISHES["Steel"], base=(0.0185, 0.0188, 0.0195), rough=(0.40, 0.56), metal=0.15,
             wear_col=(0.22, 0.215, 0.205), wear_rough=0.34, wear=0.95, grime=0.8)


class Birch:
    """Solid or thickly laminated wood with old varnish: broad figure where a curve cuts the rings,
    dark in the hollows and knocked through to pale wood in places. `ply` is a ring's thickness
    and `turn` how far the grain leans from the gun's length, in degrees about X."""

    def __init__(self, dark=(0.022, 0.0088, 0.0052), pale=(0.135, 0.072, 0.038), ply=mm(5.2), bare=0.55, turn=0.0):
        self.dark, self.pale, self.ply, self.bare, self.turn = dark, pale, ply, bare, turn

    def _along(self, g, co):
        if not self.turn:
            return co
        return g.node("ShaderNodeVectorRotate", {"Vector": co, "Angle": math.radians(self.turn)},
                      rotation_type="X_AXIS").outputs[0]

    def _rings(self, g, co):
        x = markings.xyz(g, co)
        slow = g.noise(shading._stretched(g, co, (0.7, 0.22, 1.0)), 20.0, detail=2.0, rough=0.5)
        fine = g.noise(shading._stretched(g, co, (1.0, 0.07, 1.0)), 240.0, detail=2.0)
        across = g.math("ADD", x["X"], g.math("MULTIPLY", x["Z"], 0.22))
        shift = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", slow, 0.5), mm(24)),
                       g.math("MULTIPLY", g.math("SUBTRACT", fine, 0.5), mm(2.6)))
        return g.math("SINE", g.math("MULTIPLY", g.math("ADD", across, shift), 2 * math.pi / self.ply))

    def _grain(self, g, co):
        return (g.noise(shading._stretched(g, co, (1.0, 0.030, 1.0)), 420.0, detail=4.0, distortion=0.6),
                g.noise(shading._stretched(g, co, (1.0, 0.020, 1.0)), 1700.0, detail=3.0))

    def _knocks(self, g, co):
        spots = g.noise(shading._stretched(g, co, (1.0, 0.40, 1.0)), 105.0, detail=4.0, rough=0.62)
        where = g.ramp(g.noise(co, 22.0, detail=2.0), 0.44, 0.62)
        return g.math("MULTIPLY", g.ramp(spots, 0.59, 0.66), where)

    def _dents(self, g, co):
        marks = g.noise(shading._stretched(g, co, (1.0, 0.22, 0.6)), 150.0, detail=3.0, rough=0.55)
        return g.math("MULTIPLY", g.ramp(marks, 0.63, 0.70), g.ramp(g.noise(co, 31.0, detail=2.0), 0.42, 0.60))

    def paint(self, g, co, m, col, rough, wear):
        co = self._along(g, co)
        # the rings show in some places and fade in others
        clear = g.ramp(g.noise(shading._stretched(g, co, (1.0, 0.35, 1.0)), 30.0, detail=2.0), 0.38, 0.66)
        ring = g.math("MULTIPLY", g.ramp(self._rings(g, co), -0.7, 1.0),
                      g.math("ADD", 0.25, g.math("MULTIPLY", clear, 0.75)))
        long, pores = self._grain(g, co)
        col = g.mixc(g.math("MULTIPLY", ring, 0.72), col, self.dark)
        col = g.mixc(g.math("MULTIPLY", g.ramp(long, 0.44, 0.68), 0.55), col, self.dark)
        light = g.math("MULTIPLY", g.ramp(long, 0.47, 0.28), g.math("SUBTRACT", 1.0, ring))
        col = g.mixc(g.math("MULTIPLY", light, 0.30), col, self.pale)
        col = g.mixc(g.math("MULTIPLY", g.ramp(pores, 0.54, 0.74), 0.45), col, (0.014, 0.0062, 0.0040))
        stain = g.ramp(g.noise(co, 13.0, detail=4.0), 0.46, 0.70)
        col = g.mixc(g.math("MULTIPLY", stain, 0.55), col, (0.021, 0.0095, 0.0062))
        col = g.mixc(g.math("MULTIPLY", self._dents(g, co), 0.70), col, (0.012, 0.0062, 0.0044))
        knocks = self._knocks(g, co)
        col = g.mixc(g.math("MULTIPLY", knocks, self.bare), col, self.pale)
        col = g.mixc(g.math("MULTIPLY", wear, 0.75), col, BIRCH["wear_col"])
        return col, g.mixf(knocks, rough, 0.74), 0.0, None

    def height(self, g, co):
        co = self._along(g, co)
        _, pores = self._grain(g, co)
        worn_in = g.math("ADD", g.math("MULTIPLY", self._knocks(g, co), 0.9),
                         g.math("MULTIPLY", self._dents(g, co), 0.8))
        return g.math("MULTIPLY", g.math("ADD", g.math("MULTIPLY", pores, 0.14), worn_in), -1.0)


def worn(g, co, m, wear, col, rough, bare=(0.135, 0.132, 0.125), most=0.5):
    """Blueing rubbed thin over the flats that are handled: patches of greyer steel with fine
    scratches along the gun."""
    patch = g.ramp(g.noise(co, 34.0, detail=4.0, rough=0.6), 0.46, 0.72)
    lines = g.ramp(g.noise(shading._stretched(g, co, (1.0, 0.05, 1.0)), 900.0, detail=3.0), 0.40, 0.70)
    thin = g.math("MULTIPLY", g.math("MULTIPLY", patch, g.math("ADD", 0.35, g.math("MULTIPLY", lines, 0.65))),
                  shading.handled(g, most))
    return g.mixc(thin, col, bare), g.mixf(thin, rough, 0.40)
