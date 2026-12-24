import bpy

from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit

from . import markings
from .frame import BORE_Z, PREFIX, Y, mm
from .shapes import crop

PAINT = dict(kit.FINISHES["Steel"], base=(0.030, 0.0305, 0.032), rough=(0.46, 0.60), wear=1.0)
WOOD_SPEC = dict(base=(0.108, 0.047, 0.021), rough=(0.50, 0.60), metal=0.0,
                 wear_col=(0.150, 0.095, 0.056), wear_rough=0.6, wear=0.5, grime=0.5, peel=0.12)
GRIP_SPEC = dict(base=(0.085, 0.030, 0.018), rough=(0.38, 0.50), metal=0.0,
                 wear_col=(0.115, 0.050, 0.030), wear_rough=0.45, wear=0.5, grime=0.7, peel=0.15)
OLIVE_SPEC = dict(base=(0.105, 0.108, 0.045), rough=(0.50, 0.64), metal=0.0,
                  wear_col=(0.20, 0.20, 0.19), wear_rough=0.45, wear=0.45, grime=0.7, peel=0.4,
                  micro="peel")
CARD_SPEC = dict(base=(0.150, 0.150, 0.045), rough=(0.58, 0.72), metal=0.0,
                 wear_col=(0.115, 0.115, 0.08), wear_rough=0.6, wear=0.4, grime=0.6, peel=0.3)
ALU_SPEC = dict(base=(0.52, 0.52, 0.53), rough=(0.34, 0.46), metal=1.0, wear_col=(0.7, 0.7, 0.7),
                wear_rough=0.3, wear=0.3, grime=0.6, peel=0.1, micro="fine")
FINISHES = {"Black": PAINT, "Steel": kit.FINISHES["Blued"], "Wood": WOOD_SPEC, "Grip": GRIP_SPEC,
            "Olive": OLIVE_SPEC, "Card": CARD_SPEC, "Aluminium": ALU_SPEC,
            "Rubber": kit.FINISHES["Rubber"],
            "Lens": dict(kit.FINISHES["Lens"], base=(0.020, 0.014, 0.030))}
BLACK, STEEL, WOOD, GRIP, OLIVE, CARD, ALUMINIUM, RUBBER, LENS = (PREFIX + "_" + n for n in FINISHES)

STENCIL = (0.012, 0.012, 0.012)
SEAMS = tuple(Y(c) for c in (796.0, 843.3))
SEAM = mm(0.45)
RIB = mm(2.55)
# the muzzle and the venturi's rim, which take the knocks
KNOCKED = ((467.0, 469.5), (1629.0, 1639.5))
# where the grips are ribbed: first and last column, bottom and top row, of the enlarged picture
RIBS = ((756, 866, 1078, 852), (1338, 1440, 972, 634))


def _seams(g, co):
    """The turned lines round the chamber."""
    y = kit_markings.world(g, co)["Y"]
    lines = [kit.band(g, y, s - SEAM / 2, s + SEAM / 2, SEAM / 3) for s in SEAMS]
    return g.math("MULTIPLY", g.math("ADD", *lines), g.attr("seams"))


def _serial(g, co):
    p, n = kit_markings.world(g, co), kit_markings.normal(g)
    gate = g.math("MULTIPLY", g.math("GREATER_THAN", n["X"], 0.9), g.attr("serial"))
    return kit_markings.project(g, markings.decal("housing"), p["Y"], p["Z"], gate)


def _black(g, co, m, col, rough, wear):
    mark = g.math("MAXIMUM", _seams(g, co), _serial(g, co))
    col = g.mixc(mark, col, kit_markings.ENGRAVED)
    y = kit_markings.world(g, co)["Y"]
    ends = g.math("ADD", *(kit.band(g, y, Y(a), Y(b), mm(1.0)) for a, b in KNOCKED))
    wear = kit.zone_wear(g, co, m, wear, ends, 0.8)
    return col, g.mixf(mark, rough, kit_markings.ENGRAVED_ROUGH), wear, None


def _black_height(g, co):
    mark = g.math("MAXIMUM", _seams(g, co), _serial(g, co))
    return g.math("MULTIPLY", mark, -kit_markings.ENGRAVE)


def _grain(g, co):
    """Long streaks down the gun's length, for a guard turned from the plank."""
    long = kit._stretched(g, co, (1.0, 0.035, 1.0))
    broad = g.noise(long, 190.0, detail=3.0, distortion=0.8)
    fine = g.noise(kit._stretched(g, co, (1.0, 0.02, 1.0)), 1500.0, detail=3.0)
    return broad, fine


def _split(g, co):
    """The guard is two halves: the join runs along its top and bottom."""
    p = kit_markings.world(g, co)
    return g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", p["X"]), mm(0.25), mm(0.55)))


def _knocks(g, co):
    """Dents, thickest beside the straps and over the swell."""
    y = kit_markings.world(g, co)["Y"]
    zone = 0.10
    for c0, c1 in ((909, 945), (1140, 1262), (1375, 1414)):
        zone = g.math("ADD", kit.band(g, y, Y(c0), Y(c1), mm(14)), zone, clamp=True)
    long = kit._stretched(g, co, (1.0, 0.45, 1.0))
    spots = g.ramp(g.noise(long, 130.0, detail=3.0, rough=0.6), 0.62, 0.70)
    return g.math("MULTIPLY", spots, zone)


def _wood(g, co, m, col, rough, wear):
    broad, fine = _grain(g, co)
    col = g.mixc(g.math("MULTIPLY", g.ramp(broad, 0.40, 0.70), 0.42), col, (0.055, 0.023, 0.011))
    col = g.mixc(g.math("MULTIPLY", g.ramp(broad, 0.52, 0.30), 0.30), col, (0.140, 0.066, 0.030))
    col = g.mixc(g.math("MULTIPLY", g.ramp(fine, 0.50, 0.74), 0.38), col, (0.036, 0.015, 0.008))
    dents = _knocks(g, co)
    col = g.mixc(g.math("MULTIPLY", dents, 0.55), col, (0.040, 0.022, 0.013))
    scuffs = g.ramp(g.noise(co, 60.0, detail=8.0, rough=0.7), 0.64, 0.74)
    col = g.mixc(g.math("MULTIPLY", scuffs, 0.35), col, (0.165, 0.098, 0.055))
    rough = g.mixf(g.math("MAXIMUM", dents, scuffs), rough, 0.70)
    col = g.mixc(g.math("MULTIPLY", wear, 0.9), col, WOOD_SPEC["wear_col"])
    split = _split(g, co)
    return g.mixc(split, col, (0.02, 0.008, 0.004)), g.mixf(split, rough, 0.8), 0.0, None


def _wood_height(g, co):
    _, fine = _grain(g, co)
    sunk = g.math("ADD", g.math("MULTIPLY", _knocks(g, co), 0.8),
                  g.math("MULTIPLY", _split(g, co), 1.2))
    return g.math("SUBTRACT", g.math("MULTIPLY", fine, -0.10), sunk)


def _ribs(g, co):
    """0 between the ribs and 1 along them, inside the panel on each side of a grip."""
    p, n = kit_markings.world(g, co), kit_markings.normal(g)
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.80, 0.92)
    total = 0.0
    for x0, x1, low, high in RIBS:
        (y0, z0), (y1, z1) = crop(x0, low), crop(x1, high)
        inside = g.math("MULTIPLY", kit.band(g, p["Y"], y0, y1, mm(0.3)),
                        kit.band(g, p["Z"], z0, z1, mm(0.3)))
        total = g.math("ADD", inside, total)
    phase = g.math("MULTIPLY", p["Y"], 2 * 3.14159265 / RIB)
    groove = g.ramp(g.math("SINE", phase), 0.1, 0.75)
    return g.math("MULTIPLY", g.math("MULTIPLY", groove, total), side)


def _grip(g, co, m, col, rough, wear):
    grooves = _ribs(g, co)
    return g.mixc(g.math("MULTIPLY", grooves, 0.7), col, (0.014, 0.006, 0.004)), \
        g.mixf(grooves, rough, 0.75), wear, None


def _grip_height(g, co):
    return g.math("MULTIPLY", _ribs(g, co), -1.5)


def _stencils(which):
    """Black stencilling laid round the rocket's left side."""
    def extra(g, co, m, col, rough, wear):
        p = kit_markings.world(g, co)
        up = g.math("SUBTRACT", p["Z"], BORE_Z)
        flat = g.node("ShaderNodeCombineXYZ", {"X": p["X"], "Y": up, "Z": 0.0})
        r = g.node("ShaderNodeVectorMath", operation="LENGTH")
        g.put(r.inputs[0], flat.outputs[0])
        around = g.math("MULTIPLY", g.math("ARCTAN2", up, p["X"]), r.outputs["Value"])
        gate = g.math("GREATER_THAN", p["X"], 0.0)
        mark = 0.0
        for name in which:
            mark = g.math("ADD", kit_markings.project(g, markings.decal(name), p["Y"], around, gate),
                          mark, clamp=True)
        worn = g.ramp(g.noise(co, 500.0, detail=4.0), 0.30, 0.42)
        mark = g.math("MULTIPLY", g.math("MULTIPLY", mark, worn), 0.92)
        return g.mixc(mark, col, STENCIL), rough, wear, None
    return extra


EXTRAS = {"Black": _black, "Wood": _wood, "Grip": _grip,
          "Olive": _stencils((markings.HEAD, markings.MOTOR)), "Card": _stencils((markings.MOTOR,))}
HEIGHTS = {"Black": _black_height, "Wood": _wood_height, "Grip": _grip_height}
RUB = {"Tube": 0.8, "Venturi": 0.9, "SightRail": 0.7, "TriggerHousing": 0.9, "Trigger": 0.9, "Hammer": 0.9,
       "Safety": 0.9, "FrontSightBase": 0.7, "RearSightBase": 0.7, "FrontSightLeaf": 0.7,
       "RearSightLeaf": 0.6, "RearSightSlide": 0.8, "HeatGuard": 0.9, "Straps": 0.5,
       "StrapEars": 0.8, "PistolGrip": 0.8, "ForeGrip": 0.8, "PG7V": 0.5, "PGO7_Body": 0.6,
       "PGO7_Bracket": 0.7, "PGO7_Lever": 0.9, "PGO7_Fittings": 0.8, "PGO7_Objective": 0.7}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Tube"]["seams"] = 1.0
    bpy.data.objects[PREFIX + "_TriggerHousing"]["serial"] = 1.0
