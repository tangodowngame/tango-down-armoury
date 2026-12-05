from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import markings
from .frame import mm

PREFIX = "PSG1"

FINISHES = dict(kit.FINISHES, Walnut=kit.WALNUT)

STEEL = PREFIX + "_Steel"
BLUED = PREFIX + "_Blued"
FURNITURE = PREFIX + "_Furniture"
RUBBER = PREFIX + "_Rubber"
ANODISED = PREFIX + "_Anodised"
LENS = PREFIX + "_Lens"
WALNUT = PREFIX + "_Walnut"

PROPERTIES = {"PSG1_Receiver": {"rub": 0.6, "markings": 1}, "PSG1_Handguard": {"rub": 0.8},
              "PSG1_Grip": {"rub": 0.9}, "PSG1_PalmShelf": {"rub": 0.7},
              "PSG1_Stock": {"rub": 0.5}, "PSG1_ButtPlate": {"rub": 0.7},
              "PSG1_CheekPiece": {"rub": 0.6}, "PSG1_CockingHandle": {"rub": 0.9},
              "PSG1_TriggerHousing": {"rub": 0.5, "markings": 1}, "PSG1_Barrel": {"rub": 0.3},
              "PSG1_Scope": {"rub": 0.4}, "PSG1_Mount": {"rub": 0.4}}


SKIN_X = mm(12.0)
SELECTOR_FILL = (0.15, 0.15, 0.145)


def _marks(g, co, channel="Red", above=0.0):
    w = marks.world(g, co)
    z = g.math("ADD", w["Z"], above) if above else w["Z"]
    n = marks.normal(g)
    on = g.ramp(g.attr("markings"), 0.4, 0.6)
    outer = g.ramp(g.math("SUBTRACT", w["X"], SKIN_X), mm(-0.3), mm(0.3))
    gate = g.math("MULTIPLY", g.ramp(n["X"], 0.7, 0.85), g.math("MULTIPLY", outer, on))
    return marks.project(g, markings.decal("left"), w["Y"], z, gate, channel)


def _steel(g, co, m, col, rough, wear):
    mark = _marks(g, co)
    lip = marks.lip(g, mark, _marks(g, co, above=marks.LIP_OFFSET))
    kept = g.math("SUBTRACT", 1.0, g.ramp(g.noise(co, 900.0, detail=4.0), 0.45, 0.62))
    filled = g.math("MULTIPLY", _marks(g, co, "Green"), kept)

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.8), col, marks.ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.6), col, marks.LIP)
        col = g.mixc(g.math("MULTIPLY", filled, 0.5), col, SELECTOR_FILL)
        return col, g.mixf(mark, rough, marks.ENGRAVED_ROUGH), metal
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
        ob = bpy.data.objects.get(name)
        if ob is not None:
            for k, v in props.items():
                ob[k] = v
