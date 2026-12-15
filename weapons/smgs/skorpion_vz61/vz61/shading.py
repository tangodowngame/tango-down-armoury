from weapon_kit import decal as kit_decal
from weapon_kit import shading as kit

from . import markings

PREFIX = "VZ61"

FINISHES = {
    "Blued": dict(kit.FINISHES["Blued"], base=(0.052, 0.056, 0.064),
                  wear_col=(0.22, 0.225, 0.235)),
    "Steel": kit.FINISHES["Steel"],
    "MagSteel": kit.FINISHES["MagSteel"],
    "Wood": dict(base=(0.40, 0.15, 0.034), rough=(0.38, 0.52), metal=0.0,
                 wear_col=(0.42, 0.17, 0.06), wear_rough=0.5, wear=0.4,
                 grime=0.5, peel=0.3, micro="fine"),
}


RUB = {"VZ61_Bolt": 1.0, "VZ61_Selector": 0.9, "VZ61_Trigger": 0.8, "VZ61_Grip": 0.9,
       "VZ61_Mag20": 0.7, "VZ61_Stock": 0.6, "VZ61_TriggerGuard": 0.6, "VZ61_Lower": 0.5,
       "VZ61_Fittings": 0.5,
       "VZ61_Receiver": 0.4, "VZ61_Nose": 0.4, "VZ61_Barrel": 0.3, "VZ61_FrontSight": 0.3,
       "VZ61_RearSight": 0.3, "VZ61_RearEnd": 0.4}


ENGRAVED = (0.010, 0.010, 0.011)
ENGRAVED_ROUGH = 0.72
LIP = (0.11, 0.112, 0.118)
LIP_OFFSET = 0.0002
RED = (0.30, 0.025, 0.018)
ENGRAVE = 1.2
SKIN_X = 0.0117

_marks = None


def set_properties():
    import bpy
    for name, rub in RUB.items():
        bpy.data.objects[name]["rub"] = rub
    for name in RUB:
        bpy.data.objects[name]["markings"] = 1.0 if name == "VZ61_Lower" else 0.0


def _left(g, co, channel="Red", above=0.0):
    global _marks
    if _marks is None:
        _marks = markings.decal()
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    geo = g.node("ShaderNodeNewGeometry")
    nx = g.node("ShaderNodeSeparateXYZ", {"Vector": geo.outputs["Normal"]}).outputs["X"]
    gate = g.math("MULTIPLY", g.ramp(g.attr("markings"), 0.4, 0.6),
                  g.math("MULTIPLY", g.ramp(nx, 0.7, 0.85),
                         g.ramp(xyz["X"], SKIN_X - 0.0002, SKIN_X)))
    z = g.math("ADD", xyz["Z"], above) if above else xyz["Z"]
    return kit_decal.project(g, _marks, xyz["Y"], z, gate, channel)


def _blued(g, co, m, col, rough, wear):
    mark = _left(g, co)
    lip = g.math("MULTIPLY", _left(g, co, above=LIP_OFFSET), g.math("SUBTRACT", 1.0, mark),
                 clamp=True)
    red = _left(g, co, "Blue")

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.85), col, ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.5), col, LIP)
        col = g.mixc(g.math("MULTIPLY", red, 0.9), col, RED)
        return col, g.mixf(mark, rough, ENGRAVED_ROUGH), metal
    return col, rough, wear, paint


def _blued_height(g, co):
    return g.math("MULTIPLY", _left(g, co), -ENGRAVE)


def _wood(g, co, m, col, rough, wear):
    wave = g.node("ShaderNodeTexWave", {"Vector": co, "Scale": 200.0, "Distortion": 3.5,
                                        "Detail": 3.0, "Detail Scale": 1.5},
                  wave_type="BANDS", bands_direction="Y")
    late = g.ramp(wave.outputs["Fac"], 0.55, 0.95)
    streak = g.ramp(g.noise(co, 18.0, detail=2.0), 0.35, 0.75)
    pores = g.ramp(g.noise(co, 1400.0, detail=2.0), 0.62, 0.78)
    dark = g.math("ADD", g.math("MULTIPLY", late, 0.55), g.math("MULTIPLY", pores, 0.25),
                  clamp=True)
    col = g.mixc(g.math("MULTIPLY", streak, 0.35), col, (0.30, 0.10, 0.022))
    col = g.mixc(dark, col, (0.13, 0.042, 0.012))
    rough = g.math("ADD", rough, g.math("MULTIPLY", late, 0.08), clamp=True)
    return col, rough, wear, None


EXTRAS = {"Wood": _wood, "Blued": _blued}
HEIGHTS = {"Blued": _blued_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def material(finish):
    return PREFIX + "_" + finish
