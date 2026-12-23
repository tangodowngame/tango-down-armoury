from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import markings
from .frame import mm

PREFIX = "G3A3"
GREEN = (0.068, 0.066, 0.045)
WORN_GREEN = (0.115, 0.110, 0.080)
_FURNITURE = dict(kit.FINISHES["Furniture"], base=GREEN, wear_col=WORN_GREEN)

FINISHES = {
    "Steel": kit.FINISHES["Steel"],
    "Blued": kit.FINISHES["Blued"],
    "Furniture": _FURNITURE,
    "Carrier": dict(kit.FINISHES["Blued"], base=(0.12, 0.12, 0.122), rough=(0.34, 0.44), metal=0.9,
                    grime=0.25, micro="fine"),
    "Butt": dict(_FURNITURE, base=(0.055, 0.054, 0.039), rough=(0.74, 0.88), micro="mottle"),
}
STEEL, BLUED, FURNITURE, CARRIER, BUTT = (PREFIX + "_" + n for n in FINISHES)

PROPERTIES = {
    "G3A3_Receiver": {"rub": 0.5, "markings": 1}, "G3A3_TriggerHousing": {"rub": 0.5, "markings": 1},
    "G3A3_EndCap": {"rub": 0.5}, "G3A3_CockingTube": {"rub": 0.5},
    "G3A3_CockingHandle": {"rub": 0.9}, "G3A3_Selector": {"rub": 1.0},
    "G3A3_Trigger": {"rub": 0.9}, "G3A3_TriggerGuard": {"rub": 0.7},
    "G3A3_MagRelease": {"rub": 0.9}, "G3A3_FrontSight": {"rub": 0.6},
    "G3A3_RearSight": {"rub": 0.6}, "G3A3_RearSightDrum": {"rub": 0.7},
    "G3A3_Barrel": {"rub": 0.4}, "G3A3_FlashHider": {"rub": 0.9},
    "G3A3_Handguard": {"rub": 0.8}, "G3A3_Grip": {"rub": 0.8}, "G3A3_Stock": {"rub": 0.6},
    "G3A3_ButtPlate": {"rub": 0.8},
}

SKIN_X = mm(12.0)
WHITE_FILL = (0.30, 0.29, 0.27)
RED_FILL = (0.22, 0.030, 0.018)


def _side(g, w, n, side, channel, above):
    s = markings.SIGN[side]
    u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
    z = g.math("ADD", w["Z"], above) if above else w["Z"]
    out = g.ramp(g.math("SUBTRACT", g.math("MULTIPLY", w["X"], float(s)), SKIN_X), mm(-0.3),
                 mm(0.3))
    faces = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.7, 0.85)
    return marks.project(g, markings.decal(side), u, z, g.math("MULTIPLY", out, faces), channel)


def _marks(g, co, channel="Red", above=0.0):
    w, n = marks.world(g, co), marks.normal(g)
    both = g.math("ADD", _side(g, w, n, "left", channel, above),
                  _side(g, w, n, "right", channel, above), clamp=True)
    return g.math("MULTIPLY", both, g.ramp(g.attr("markings"), 0.4, 0.6))


def _steel(g, co, m, col, rough, wear):
    mark = _marks(g, co)
    lip = marks.lip(g, mark, _marks(g, co, above=marks.LIP_OFFSET))
    kept = g.math("SUBTRACT", 1.0, g.ramp(g.noise(co, 900.0, detail=4.0), 0.52, 0.70))
    filled = g.math("MULTIPLY", _marks(g, co, "Green"), kept)
    red = g.ramp(g.math("SUBTRACT", markings.RED_BELOW, marks.world(g, co)["Z"]), 0.0, mm(0.2))
    fill = g.mixc(red, WHITE_FILL, RED_FILL)

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.85), col, marks.ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.7), col, marks.LIP)
        col = g.mixc(g.math("MULTIPLY", filled, 0.85), col, fill)
        return col, g.mixf(mark, rough, marks.ENGRAVED_ROUGH), g.mixf(mark, metal, 0.0)
    return col, rough, wear, paint


def _steel_height(g, co):
    return g.math("MULTIPLY", _marks(g, co), -marks.ENGRAVE)


EXTRAS = {"Steel": _steel}
HEIGHTS = {"Steel": _steel_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    import bpy
    for name, props in PROPERTIES.items():
        for k, v in props.items():
            bpy.data.objects[name][k] = v
