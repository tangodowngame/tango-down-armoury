"""Worn black enamel, a plum-brown moulded grip and a varnished red-brown handguard."""

import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.ak import surfaces
from weapon_kit.ak.black_grip import Chequering

from . import markings
from .frame import BORE_Z, FRAME, PREFIX, RECEIVER, SELECTOR, Y, Z, mm
from .front import KNURL, POST_COL
from .furniture import CHEQUERS

_ENAMEL = dict(kit.FINISHES["Blued"], base=(0.0310, 0.0324, 0.0358), rough=(0.42, 0.54), metal=0.0, wear_col=(0.37, 0.37, 0.375), wear_rough=0.34, wear=0.8, grime=0.6,
               peel=0.18, micro="fine")
FINISHES = {
    "Steel": _ENAMEL,
    "Cover": dict(_ENAMEL, base=(0.0270, 0.0281, 0.0308), rough=(0.34, 0.46)),
    "Barrel": dict(_ENAMEL, base=(0.0140, 0.0142, 0.0148), rough=(0.42, 0.54), wear_col=(0.20, 0.20, 0.203)),
    "Sleeve": dict(_ENAMEL, base=(0.0190, 0.0194, 0.0206), rough=(0.44, 0.56), wear_col=(0.22, 0.22, 0.223), wear=0.6),
    "Can": dict(_ENAMEL, base=(0.0170, 0.0172, 0.0176), rough=(0.40, 0.52), wear_col=(0.30, 0.29, 0.27), wear=0.8),
    "Rivets": dict(_ENAMEL, base=(0.048, 0.049, 0.052), rough=(0.32, 0.44), metal=0.35),
    "Carrier": dict(_ENAMEL, base=(0.105, 0.105, 0.108), rough=(0.34, 0.46), metal=0.7, wear_col=(0.34, 0.34, 0.345)),
    "Bare": dict(kit.FINISHES["Blued"], base=(0.27, 0.268, 0.262), rough=(0.34, 0.46), metal=0.85, wear=0.4, wear_col=(0.42, 0.415, 0.40), grime=0.9, peel=0.1, micro="fine"),
    "Butt": dict(_ENAMEL, base=(0.0320, 0.0334, 0.0366), rough=(0.50, 0.62), wear_col=(0.13, 0.13, 0.135), wear=0.5, micro="mottle"),
    "Grip": dict(base=(0.0450, 0.0270, 0.0280), rough=(0.40, 0.52), metal=0.0, wear_col=(0.080, 0.046, 0.046), wear_rough=0.44, wear=0.5, grime=0.6, peel=0.15, micro="fine"),
    "Wood": dict(surfaces.BIRCH, base=(0.150, 0.0330, 0.0125), rough=(0.46, 0.58), wear_col=(0.33, 0.150, 0.062), grime=0.6),
}
STEEL, COVER, BARREL, SLEEVE, CAN, RIVETS, CARRIER, BARE, BUTT, GRIP, WOOD = (PREFIX + "_" + n for n in FINISHES)

RUB = {"Receiver": 0.8, "Housing": 0.7, "Handle": 0.9, "TopCover": 0.8, "Selector": 1.0, "Trigger": 0.9, "MagCatch": 0.9, "ButtPad": 0.7, "Grip": 0.7, "Handguard": 0.9,
       "Sleeve": 0.6, "Foregrip": 0.7, "Suppressor": 0.7, "GasBlock": 0.7, "BoltCarrier": 0.8, "RearSight": 0.8}
MARKED = tuple(markings.STAMPS)
STAMPS = {part: markings.letters(part) for part in MARKED}
SCRAPE = 640.0  # the column of the white line the lever's tab has worn down the receiver

CHEQUERING = Chequering(FRAME)
CHEQUERING.panel = CHEQUERS


def _edges(level, share, reach=0.6):
    def extra(g, co, m, col, rough, worn):
        m["rub"] = wear.edges(g, co, m, mm(reach), level)
        return col, rough, g.math("MULTIPLY", m["rub"], share), None
    return extra


def _scrape(g, co):
    p = kit_markings.world(g, co)
    lean = g.math("ADD", g.math("SUBTRACT", p["Y"], Y(SCRAPE)), g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], SELECTOR[1]), -0.06))
    line = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", lean), mm(0.3), mm(0.75)))
    ends = kit.band(g, p["Z"], Z(494), Z(398), mm(1.0))
    side = g.math("MULTIPLY", g.ramp(p["X"], -RECEIVER + mm(1), -RECEIVER + mm(0.6)), g.attr("receiver"))
    broken = g.ramp(g.noise(kit._stretched(g, co, (1.0, 1.0, 0.12)), 2600.0, detail=3.0), 0.30, 0.56)
    return g.math("MULTIPLY", g.math("MULTIPLY", line, ends), g.math("MULTIPLY", side, broken))


def _steel(g, co, m, col, rough, worn):
    """Even black, a little greyer in broad places, and thin bare edges."""
    slow = g.ramp(g.noise(co, 24.0, detail=2.0), 0.40, 0.70)
    col = g.mixc(g.math("MULTIPLY", slow, 0.35), col, (0.044, 0.046, 0.051))
    col, rough, worn, _ = _edges(0.82, 0.95, 0.75)(g, co, m, col, rough, worn)
    worn = g.math("MAXIMUM", worn, g.math("MULTIPLY", _scrape(g, co), 0.95))
    paints = []
    for part in MARKED:
        col, rough, worn, paint = STAMPS[part].paint(g, co, m, col, rough, worn)
        paints.append((part, paint))

    def both(col, rough, metal):
        for part, paint in paints:
            on = g.attr("is_" + part.lower())
            a, b, c = paint(col, rough, metal)
            col, rough, metal = g.mixc(on, col, a), g.mixf(on, rough, b), g.mixf(on, metal, c)
        return col, rough, metal
    return col, rough, worn, both


def _steel_height(g, co):
    out = 0.0
    for part in MARKED:
        out = g.math("ADD", out, g.math("MULTIPLY", STAMPS[part].height(g, co), g.attr("is_" + part.lower())))
    return out


def _grip(g, co, m, col, rough, worn):
    # moulded in a dark plum brown with faint cloudy streaks
    cloud = g.noise(kit._stretched(g, co, (1.0, 1.0, 0.45)), 70.0, detail=4.0, distortion=0.8)
    col = g.mixc(g.math("MULTIPLY", g.ramp(cloud, 0.42, 0.68), 0.5), col, (0.0315, 0.0165, 0.0175))
    return CHEQUERING.paint(g, co, m, col, rough, g.math("MULTIPLY", worn, 0.6))


_birch = surfaces.Birch(dark=(0.062, 0.0125, 0.0060), pale=(0.235, 0.072, 0.026), ply=mm(3.4), bare=0.55)


def _knurl(g, co):
    """Fine turned roughness over the front of the suppressor's tube."""
    p = kit_markings.world(g, co)
    ahead = g.math("SUBTRACT", Y(POST_COL), p["Y"])
    on = kit.band(g, ahead, KNURL[1], KNURL[0], mm(0.4))
    turn = g.math("ARCTAN2", p["X"], g.math("SUBTRACT", p["Z"], BORE_Z))
    rows = kit.knurl(g, turn, p["Y"], 62, mm(2.6))
    return g.math("MULTIPLY", g.math("MULTIPLY", rows, on), 0.35)


_plain = _edges(0.66, 0.8)
EXTRAS = {n: _plain for n in ("Cover", "Barrel", "Sleeve", "Can", "Rivets", "Carrier", "Butt")}
EXTRAS.update({"Steel": _steel, "Grip": _grip, "Wood": _birch.paint})
HEIGHTS = {"Steel": _steel_height, "Grip": CHEQUERING.height, "Wood": _birch.height, "Can": _knurl}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for part in MARKED:
        ob = bpy.data.objects[PREFIX + "_" + part]
        ob["markings"] = 1
        ob["is_" + part.lower()] = 1
    bpy.data.objects[PREFIX + "_Receiver"]["receiver"] = 1
