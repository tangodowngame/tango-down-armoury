"""Black all over: enamel on the pressed steel, a little more shine on the cover, near-black barrel steel, and
plastic a shade greyer than the steel. The edges are worn in one thin line."""
import bpy
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.ak import black_grip, surfaces
from weapon_kit.engraving import Engraving

from . import markings
from .frame import AK_GRIP, PREFIX, P, Z, mm

PLASTIC_BASE = dict(kit.FINISHES["Polymer"], base=(0.0345, 0.0345, 0.0360), rough=(0.48, 0.60), wear_col=(0.066, 0.066, 0.068), wear=0.45, peel=0.2)
FINISHES = {
    "Steel": dict(surfaces.BLUED, base=(0.0125, 0.0126, 0.0135), rough=(0.44, 0.56), wear=0.55),
    "Cover": dict(surfaces.BLUED, base=(0.0125, 0.0126, 0.0136), rough=(0.32, 0.42), wear=0.6),
    "Blued": dict(surfaces.BLUED, base=(0.0120, 0.0122, 0.0132), rough=(0.32, 0.44), wear=0.45),
    "Pins": dict(surfaces.BLUED, base=(0.030, 0.030, 0.031), rough=(0.36, 0.50), metal=0.45, wear=0.6, wear_col=(0.20, 0.197, 0.19)),
    # the trigger group's pins are left bare, and the stock's latch is duller
    "Bright": dict(kit.FINISHES["Blued"], base=(0.155, 0.149, 0.140), rough=(0.32, 0.44), metal=0.85, wear=0.4, wear_col=(0.40, 0.39, 0.365),
                   grime=0.9, peel=0.1, micro="fine"),
    "Latch": dict(kit.FINISHES["Blued"], base=(0.120, 0.116, 0.110), rough=(0.34, 0.48), metal=0.8, wear=0.5, wear_col=(0.30, 0.295, 0.28),
                  grime=0.9, peel=0.1, micro="fine"),
    "Plastic": PLASTIC_BASE,
    "ForeEnd": PLASTIC_BASE,
    "Grip": dict(PLASTIC_BASE, rough=(0.50, 0.62)),
    "Rubber": dict(kit.FINISHES["Polymer"], base=(0.0165, 0.0165, 0.0172), rough=(0.60, 0.74), wear=0.4),
}
STEEL, COVER, BLUED, PINS, BRIGHT, LATCH, PLASTIC, FORE_END, GRIP, RUBBER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal("Receiver"), mm(16.6), -1.0)
COVER_NUMBER = Engraving(markings.decal("TopCover"), mm(16.6), -1.0)
CARRIER_NUMBER = Engraving(markings.decal("BoltCarrier"), mm(14.0), -1.0)
MARKED = ("Receiver", "TopCover", "BoltCarrier")
RUB = {"Selector": 0.7, "SelectorAxle": 0.8, "Trigger": 1.0, "MagCatch": 1.0, "BoltCarrier": 0.8, "TriggerGuard": 0.8, "StockSlingLoop": 0.9,
       "FrontSlingLoop": 0.9, "MuzzleCollar": 0.8, "CoverCatch": 0.8, "SightMount": 0.8, "StockRelease": 0.8}
USUAL_RUB = 0.65

CHEQUERING = black_grip.Chequering(AK_GRIP)
# the fore-end's sunk panel, anticlockwise from its lower rear corner as seen from the left, corners cut twice
PANEL = [P(c, r) for c, r in ((1051.0, 121), (1053.0, 125.8), (1058.0, 128.6), (1255, 124.0), (1265, 119.2), (1271.4, 112.6), (1273.4, 106), (1272.4, 98.6),
                              (1268.2, 91.0), (1262.4, 87.2), (1058.0, 87.0), (1053.2, 89.6), (1051.0, 94.2))]


def _worn(reach, level):
    def extra(g, co, m, col, rough, w):
        """A thin line along the edges, barer where hands rub, and faint strokes along the gun."""
        strokes = g.noise(kit._stretched(g, co, (1.0, 0.035, 1.0)), 1500.0, detail=3.0)
        col = g.mixc(g.math("MULTIPLY", g.ramp(strokes, 0.30, 0.70), 0.20), col, (0.034, 0.034, 0.0345))
        rough = g.math("ADD", rough, g.math("MULTIPLY", g.math("SUBTRACT", strokes, 0.5), 0.06))
        m["rub"] = g.math("MULTIPLY", wear.edges(g, co, m, reach, level), g.attr("rub"))
        return col, rough, g.math("MULTIPLY", m["rub"], 0.85), None
    return extra


_edge, _small = _worn(mm(0.5), 0.75), _worn(mm(0.7), 0.8)


def _stamped(engraving, worn):
    def extra(g, co, m, col, rough, w):
        return engraving.paint(g, co, m, *worn(g, co, m, col, rough, w)[:3])
    return extra


def _cover(g, co, m, col, rough, w):
    """The cover's round back is tight enough to pass for an edge, so nothing shows along it."""
    col, rough, w, _ = _edge(g, co, m, col, rough, w)
    p = marks.world(g, co)
    kept = g.math("MAXIMUM", g.ramp(p["Z"], Z(57), Z(60)), g.ramp(g.math("MULTIPLY", p["X"], -1.0), mm(4), mm(6)))
    kept = g.math("MULTIPLY", kept, 0.8)
    m["rub"] = g.math("MULTIPLY", m["rub"], kept)
    return COVER_NUMBER.paint(g, co, m, col, rough, g.math("MULTIPLY", w, kept))


def _plastic(g, co, m, col, rough, w):
    m["rub"] = g.math("MULTIPLY", wear.edges(g, co, m, mm(0.8), 0.5), g.attr("rub"))
    return black_grip.plastic(g, co, m, col, rough, g.math("MULTIPLY", m["rub"], 0.5))


def _woven(g, co):
    """(inside the panel, how high the point stands): long lozenges in rows, as if woven."""
    p = marks.xyz(g, co)
    inside = black_grip.within(g, co, PANEL, mm(0.55))
    along, up = g.math("DIVIDE", p["Y"], mm(4.6)), g.math("DIVIDE", p["Z"], mm(2.3))
    row = g.math("FLOOR", g.math("ADD", up, 100.0))
    shift = g.math("MULTIPLY", g.math("MODULO", row, 2.0), 0.5)
    u = g.math("SUBTRACT", g.math("FRACT", g.math("ADD", g.math("ADD", along, shift), 100.0)), 0.5)
    v = g.math("SUBTRACT", g.math("FRACT", g.math("ADD", up, 100.0)), 0.5)
    # each lozenge leans, so that the rows run into each other
    v = g.math("ADD", v, g.math("MULTIPLY", u, 0.34))
    high = g.math("SUBTRACT", 1.0, g.math("MAXIMUM", g.math("MULTIPLY", g.math("ABSOLUTE", u), 1.7), g.math("MULTIPLY", g.math("ABSOLUTE", v), 2.0)))
    return inside, g.ramp(high, 0.02, 0.55)


def _fore_end(g, co, m, col, rough, w):
    col, rough, w, _ = _plastic(g, co, m, col, rough, w)
    inside, high = _woven(g, co)
    low = g.math("MULTIPLY", inside, g.math("SUBTRACT", 1.0, high))
    col = g.mixc(g.math("MULTIPLY", low, 0.75), col, (0.0060, 0.0060, 0.0063))
    return col, g.mixf(low, rough, 0.75), g.math("MULTIPLY", w, g.math("SUBTRACT", 1.0, inside)), None


def _fore_end_height(g, co):
    inside, high = _woven(g, co)
    return g.math("ADD", g.math("MULTIPLY", inside, g.math("SUBTRACT", g.math("MULTIPLY", high, 1.4), 2.2)), black_grip.seam_height(g, co))


EXTRAS = {"Steel": _stamped(ENGRAVING, _edge), "Cover": _cover, "Blued": _stamped(CARRIER_NUMBER, _edge), "Pins": _small, "Latch": _small,
          "Plastic": _plastic, "Rubber": _small, "ForeEnd": _fore_end, "Grip": CHEQUERING.paint}
HEIGHTS = {"Steel": ENGRAVING.height, "Cover": COVER_NUMBER.height, "Blued": CARRIER_NUMBER.height, "Plastic": black_grip.seam_height,
           "ForeEnd": _fore_end_height, "Grip": CHEQUERING.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for ob in bpy.data.objects:
        if ob.type == "MESH" and ob.name.startswith(PREFIX + "_"):
            ob["rub"] = RUB.get(ob.name[len(PREFIX) + 1:], USUAL_RUB)
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
