"""Grey-brown phosphate on the pressed steel, blue-black on the barrel, a little bare steel along the
edges, and a pebbled black grip."""
import bpy

from weapon_kit import engraving, wear
from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import markings
from .frame import FLOOR, HALF, PREFIX, mm

PHOSPHATE = dict(kit.FINISHES["Blued"], base=(0.060, 0.0560, 0.0545), rough=(0.54, 0.66), metal=0.30, wear_col=(0.33, 0.322, 0.312), wear_rough=0.36,
                 wear=0.7, grime=0.6, peel=0.15, micro="mottle")
BLUE = dict(kit.FINISHES["Blued"], base=(0.021, 0.0212, 0.0235), rough=(0.32, 0.43), metal=0.5, wear_col=(0.24, 0.24, 0.245), wear_rough=0.30,
            wear=0.7, grime=0.6, peel=0.08, micro="fine")
FINISHES = {
    "Steel": PHOSPHATE,
    "Bolt": dict(BLUE, base=(0.026, 0.0255, 0.0255), rough=(0.38, 0.50), wear=0.8),
    "Knob": dict(PHOSPHATE, base=(0.038, 0.0335, 0.0325), rough=(0.44, 0.56), wear=0.9),
    "Controls": dict(PHOSPHATE, base=(0.033, 0.0315, 0.0315), rough=(0.42, 0.54), wear=0.9),
    # the selector's bluing has turned plum
    "Plum": dict(PHOSPHATE, base=(0.066, 0.0425, 0.0425), rough=(0.42, 0.54), wear=0.8),
    "Pins": dict(BLUE, base=(0.030, 0.0295, 0.030), rough=(0.34, 0.46), wear=0.8),
    "Blued": BLUE,
    "Can": dict(BLUE, base=(0.0135, 0.0136, 0.0145), rough=(0.36, 0.48), metal=0.35, wear=0.6),
    "CanBore": dict(BLUE, base=(0.007, 0.007, 0.007), rough=(0.6, 0.7), metal=0.2, wear=0.2),
    "Grip": dict(kit.FINISHES["Polymer"], base=(0.0140, 0.0140, 0.0146), rough=(0.50, 0.62), wear_col=(0.045, 0.045, 0.046), wear=0.5, peel=0.1, micro="fine"),
}
STEEL, BOLT, KNOB, CONTROLS, PLUM, PINS, BLUED, CAN, CAN_BORE, GRIP = (PREFIX + "_" + n for n in FINISHES)

EDGE = mm(0.55)
ENGRAVING = engraving.Engraving(markings.decal, HALF - mm(1.0), -1.0)


def _worn(reach, level):
    def extra(g, co, m, col, rough, w):
        m["rub"] = wear.edges(g, co, m, reach, level)
        return col, rough, g.math("MULTIPLY", m["rub"], 0.95), None
    return extra


_edge, _small = _worn(EDGE, 0.95), _worn(1.6 * EDGE, 0.85)


def _steel(g, co, m, col, rough, w):
    return ENGRAVING.paint(g, co, m, *_edge(g, co, m, col, rough, w)[:3])


def _bead(g, co):
    """The runs of weld round the top of the magazine housing."""
    p = marks.world(g, co)
    band = g.math("MULTIPLY", g.ramp(p["Z"], FLOOR - mm(2.5), FLOOR - mm(1.9)), g.attr("weld"))
    along = g.math("ADD", g.math("ABSOLUTE", p["Y"]), g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], FLOOR), 0.5))
    ripple = g.math("ABSOLUTE", g.math("SINE", g.math("MULTIPLY", along, 3.14159 / mm(1.7))))
    return g.math("MULTIPLY", band, g.math("ADD", ripple, g.math("MULTIPLY", g.noise(co, 900.0), 0.5)))


def _steel_height(g, co):
    return g.math("ADD", ENGRAVING.height(g, co), g.math("MULTIPLY", _bead(g, co), 1.1))


def _pebbles(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 1250.0, "Randomness": 1.0}, feature="SMOOTH_F1").outputs["Distance"]
    return g.math("SUBTRACT", 1.0, g.ramp(cells, 0.15, 0.62))


def _grip(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(1.2), 0.4)
    high = _pebbles(g, co)
    return g.mixc(high, col, (0.0215, 0.0215, 0.0225)), g.mixf(high, rough, 0.44), g.math("MULTIPLY", m["rub"], 0.4), None


def _grip_height(g, co):
    return g.math("MULTIPLY", _pebbles(g, co), 0.55)


EXTRAS = {"Steel": _steel, "Grip": _grip, "Bolt": _edge, "Can": _edge, **{n: _small for n in ("Knob", "Controls", "Plum", "Pins", "Blued")}}
HEIGHTS = {"Steel": _steel_height, "Grip": _grip_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    bpy.data.objects[PREFIX + "_Lower"]["markings"] = 1.0
    bpy.data.objects[PREFIX + "_Housing"]["weld"] = 1.0
