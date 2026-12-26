"""Smooth black lacquer over the pressings, browner bare steel for the barrel and the feed, black plastic
for the furniture. Edges wear thin and bright where hands and the belt rub."""
import math

import bpy
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, Z, mm

_STEEL = dict(kit.FINISHES["Blued"], base=(0.0150, 0.0149, 0.0147), rough=(0.42, 0.54), metal=0.3, wear=0.5, peel=0.1, micro="fine")
_PLASTIC = dict(kit.FINISHES["Polymer"], base=(0.0105, 0.0107, 0.0103), rough=(0.48, 0.60), wear_col=(0.042, 0.042, 0.041), wear=0.5, peel=0.15, micro="fine")
FINISHES = {
    "Lacquer": dict(_STEEL, base=(0.0080, 0.0080, 0.0082), rough=(0.26, 0.36), metal=0.0, wear_col=(0.20, 0.198, 0.192), wear_rough=0.32),
    "Barrel": dict(_STEEL, base=(0.0600, 0.0570, 0.0510), rough=(0.42, 0.54), metal=0.35, wear_col=(0.20, 0.19, 0.175)),
    "Feed": dict(_STEEL, base=(0.0620, 0.0590, 0.0480), rough=(0.38, 0.50), metal=0.45, wear_col=(0.28, 0.265, 0.24)),
    "Steel": dict(_STEEL, wear_col=(0.20, 0.198, 0.19)),
    "Bright": dict(_STEEL, base=(0.130, 0.120, 0.105), rough=(0.32, 0.44), metal=0.75, wear_col=(0.30, 0.29, 0.27)),
    "Plastic": _PLASTIC,
    "Selector": _PLASTIC,
    "Plate": dict(_STEEL, base=(0.0270, 0.0262, 0.0215), rough=(0.44, 0.56), metal=0.3, wear_col=(0.17, 0.165, 0.145)),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.0180, 0.0180, 0.0185), rough=(0.58, 0.72)),
}
LACQUER, BARREL, FEED, STEEL, BRIGHT, PLASTIC, SELECTOR, PLATE, RUBBER = (PREFIX + "_" + n for n in FINISHES)

USUAL_RUB = 0.65
RUB = {"Selector": 1.0, "CockingHandle": 1.0, "FeedCover": 1.0, "FeedLips": 1.0, "Trigger": 0.8, "Handguard": 0.8, "Barrel": 0.5}
WHITE, RED = (0.60, 0.59, 0.56), (0.46, 0.030, 0.030)
# the engraving's lower colour is the white one: safe stands under the three red signs
FIRE = Engraving(markings.fire, mm(13.0), markings.WHITE_BELOW, white=RED, red=WHITE)
PANEL = Engraving(markings.panel, mm(17.0), -1.0)
MARK = Engraving(markings.mark, mm(17.0), -1.0, white=WHITE)


def _edged(reach, level, bare=0.85):
    def extra(g, co, m, col, rough, w):
        m["rub"] = g.math("MULTIPLY", wear.edges(g, co, m, reach, level), g.attr("rub"))
        return col, rough, g.math("MULTIPLY", m["rub"], bare), None
    return extra


_plastic, _metal, _lacquer = _edged(mm(0.6), 0.5, 0.6), _edged(mm(0.45), 0.75), _edged(mm(0.4), 0.6, 0.8)


def _teeth(g, co):
    """(where, height) of the ribs across the butt pad's rear face."""
    p, n = marks.world(g, co), marks.normal(g)
    wave = g.math("ADD", 0.5, g.math("MULTIPLY", g.math("COSINE", g.math("MULTIPLY", p["Z"], 2 * math.pi / mm(5.2))), 0.5))
    where = g.math("MULTIPLY", g.ramp(n["Y"], 0.35, 0.6), kit.band(g, p["Z"], Z(792), Z(376), mm(0.6)))
    return g.math("MULTIPLY", where, g.attr("teeth")), wave


def _rubber(g, co, m, col, rough, w):
    col, rough, w, _ = _plastic(g, co, m, col, rough, w)
    on, wave = _teeth(g, co)
    low = g.math("MULTIPLY", on, g.math("SUBTRACT", 1.0, wave))
    return g.mixc(g.math("MULTIPLY", low, 0.6), col, (0.007, 0.007, 0.007)), rough, w, None


def _rubber_height(g, co):
    on, wave = _teeth(g, co)
    return g.math("MULTIPLY", on, g.math("SUBTRACT", wave, 1.0))


def _signed(edged, signs):
    def extra(g, co, m, col, rough, w):
        col, rough, w, _ = edged(g, co, m, col, rough, w)
        return signs.paint(g, co, m, col, rough, w)
    return extra


EXTRAS = {n: _metal for n in FINISHES}
EXTRAS.update({"Lacquer": _signed(_lacquer, PANEL), "Plastic": _signed(_plastic, FIRE), "Selector": _signed(_plastic, MARK), "Rubber": _rubber})
HEIGHTS = {"Lacquer": PANEL.height, "Plastic": FIRE.height, "Rubber": _rubber_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(PREFIX + "_"):
            ob["rub"] = RUB.get(ob.name[len(PREFIX) + 1:], USUAL_RUB)
    for name in ("Receiver", "TriggerHousing", "Selector"):
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
    bpy.data.objects[PREFIX + "_ButtPad"]["teeth"] = 1.0
