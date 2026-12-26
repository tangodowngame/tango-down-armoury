"""Dull grey-black moulded plastic with a fine grain, over dark steel."""
import bpy

from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear

from . import markings
from .frame import BORE_Z, JACKET, PREFIX, THREAD, Y, mm

_PLASTIC = dict(kit.FINISHES["Polymer"], base=(0.0215, 0.0216, 0.0220), rough=(0.58, 0.70), wear_col=(0.115, 0.115, 0.116), wear=0.5, peel=0.1, micro="fine")
_STEEL = dict(kit.FINISHES["Blued"], base=(0.030, 0.030, 0.030), rough=(0.38, 0.50), metal=0.35, wear=0.6, peel=0.1, micro="fine")
FINISHES = {
    "Polymer": _PLASTIC,
    "Plastic": dict(_PLASTIC, base=(0.0180, 0.0181, 0.0184), rough=(0.50, 0.62)),
    "Handle": dict(_PLASTIC, base=(0.0150, 0.0150, 0.0153), rough=(0.48, 0.60)),
    "Tube": dict(_STEEL, base=(0.085, 0.081, 0.075), rough=(0.32, 0.44), metal=0.7),
    "Steel": _STEEL,
    "Barrel": dict(_STEEL, base=(0.170, 0.167, 0.160), rough=(0.32, 0.44), metal=0.7),
    "Bolt": dict(_STEEL, base=(0.075, 0.074, 0.073), rough=(0.36, 0.48), metal=0.5),
    "Control": dict(_STEEL, base=(0.0270, 0.0270, 0.0272), metal=0.2),
    "Bright": dict(_STEEL, base=(0.190, 0.182, 0.168), rough=(0.34, 0.46), metal=0.85),
    "Pin": dict(_STEEL, base=(0.120, 0.119, 0.115), rough=(0.36, 0.48), metal=0.7),
    "Sight": dict(_STEEL, base=(0.0180, 0.0180, 0.0183), rough=(0.42, 0.54), metal=0.2),
    "Sleeve": dict(_STEEL, base=(0.0180, 0.0181, 0.0195), rough=(0.26, 0.36), metal=0.3),
    "Can": dict(_STEEL, base=(0.0220, 0.0220, 0.0224), rough=(0.46, 0.58), metal=0.2),
    "CanBore": dict(_STEEL, base=(0.0040, 0.0040, 0.0040), rough=(0.70, 0.80), metal=0.0, wear=0.0),
}
POLYMER, PLASTIC, HANDLE, TUBE, STEEL, BARREL, BOLT, CONTROL, BRIGHT, PIN, SIGHT, SLEEVE, CAN, CAN_BORE = (PREFIX + "_" + n for n in FINISHES)
WHITE = (0.50, 0.49, 0.47)


def _edged(reach, level, bare):
    def extra(g, co, m, col, rough, w):
        m["rub"] = wear.edges(g, co, m, reach, level)
        return col, rough, g.math("MULTIPLY", m["rub"], bare), None
    return extra


_plastic = _edged(mm(0.7), 0.6, 0.65)
_metal = _edged(mm(0.5), 0.75, 0.85)


def _drawn(g, co):
    """(everything drawn on the two sides, the lettering alone)."""
    p, n = marks.world(g, co), marks.normal(g)
    out = [0.0, 0.0]
    for s in (1, -1):
        gate = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.93, 0.98)
        u = g.math("MULTIPLY", p["Y"], float(s))
        for k, channel in enumerate(("Red", "Green")):
            out[k] = g.math("MAXIMUM", out[k], marks.project(g, markings.decal(s), u, p["Z"], gate, channel))
    return out


def _grain(g, co):
    """The fine pebble of the mould."""
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 2600.0, "Randomness": 1.0}, feature="SMOOTH_F1").outputs["Distance"]
    return g.math("SUBTRACT", 1.0, g.ramp(cells, 0.15, 0.62))


def _polymer(g, co, m, col, rough, w):
    col, rough, w, _ = _plastic(g, co, m, col, rough, w)
    drawn, letters = _drawn(g, co)
    grain = _grain(g, co)
    col = g.mixc(g.math("MULTIPLY", grain, 0.30), col, (0.034, 0.034, 0.035))
    # hands polish the grips a little
    rough = g.math("SUBTRACT", rough, g.math("MULTIPLY", g.ramp(g.noise(co, 24.0, detail=2.0), 0.45, 0.70), 0.05))
    col = g.mixc(g.math("MULTIPLY", drawn, 0.85), col, (0.0070, 0.0070, 0.0072))
    col = g.mixc(g.math("MULTIPLY", letters, 0.30), col, (0.030, 0.030, 0.030))
    return col, rough, w, None


def _polymer_height(g, co):
    drawn, _ = _drawn(g, co)
    return g.math("SUBTRACT", g.math("MULTIPLY", _grain(g, co), 0.08), g.math("MULTIPLY", drawn, 0.9))


def _plastic_height(g, co):
    return g.math("MULTIPLY", _grain(g, co), 0.05)


def _bolt(g, co, m, col, rough, w):
    col, rough, w, _ = _metal(g, co, m, col, rough, w)
    p, n = marks.world(g, co), marks.normal(g)
    text = marks.project(g, markings.decal("bolt"), g.math("MULTIPLY", p["Y"], -1.0), p["Z"], g.ramp(g.math("MULTIPLY", n["X"], -1.0), 0.2, 0.5))
    return g.mixc(g.math("MULTIPLY", text, 0.85), col, WHITE), g.mixf(text, rough, 0.6), g.math("MULTIPLY", w, g.math("SUBTRACT", 1.0, text)), None


def _turns(g, co):
    """Fine turned lines for the thread."""
    y = marks.world(g, co)["Y"]
    wave = g.math("SINE", g.math("MULTIPLY", y, 6.2832 / mm(1.25)))
    return g.math("MULTIPLY", kit.band(g, y, Y(THREAD[0] + 5), Y(THREAD[1] - 2), mm(0.2)), g.math("MULTIPLY", wave, g.ramp(_out(g, co), JACKET - mm(1.0), JACKET - mm(0.5))))


def _out(g, co):
    """How far a point stands from the bore."""
    p = marks.world(g, co)
    up = g.math("SUBTRACT", p["Z"], BORE_Z)
    return g.math("SQRT", g.math("ADD", g.math("MULTIPLY", p["X"], p["X"]), g.math("MULTIPLY", up, up)))


def _tube(g, co, m, col, rough, w):
    """Blacker over the thread, and brown where the finish has gone behind it."""
    col, rough, w, _ = _metal(g, co, m, col, rough, w)
    y = marks.world(g, co)["Y"]
    thread = g.math("SUBTRACT", 1.0, g.ramp(y, Y(THREAD[1] - 1), Y(THREAD[1] + 1)))
    thread = g.math("MULTIPLY", thread, g.ramp(_out(g, co), JACKET - mm(2.2), JACKET - mm(1.8)))
    col = g.mixc(thread, col, (0.026, 0.026, 0.028))
    col = g.mixc(g.math("MULTIPLY", g.ramp(g.noise(co, 70.0, detail=4.0), 0.45, 0.75), 0.45), col, (0.040, 0.037, 0.034))
    return col, rough, w, None


EXTRAS = {n: _metal for n in FINISHES if n != "CanBore"}
EXTRAS.update({"Polymer": _polymer, "Plastic": _plastic, "Handle": _plastic, "Bolt": _bolt, "Tube": _tube})
HEIGHTS = {"Polymer": _polymer_height, "Plastic": _plastic_height, "Handle": _plastic_height, "Tube": lambda g, co: g.math("MULTIPLY", _turns(g, co), 1.0)}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(PREFIX + "_"):
            ob["rub"] = 0.6
