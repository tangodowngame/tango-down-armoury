import bpy
from magazines import shading as magazines
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit

from . import markings, paint
from .frame import PREFIX, mm

PHOSPHATED = dict(kit.FINISHES["Blued"], base=(0.0205, 0.0210, 0.0215), rough=(0.50, 0.62), metal=0.3, wear=0.55)
FINISHES = {
    "Phosphate": PHOSPHATED,
    "Receiver": dict(PHOSPHATED, wear=0.6),
    "Steel": dict(PHOSPHATED, base=(0.0190, 0.0192, 0.0200), rough=(0.44, 0.56), wear=0.75),
    "Knurled": dict(PHOSPHATED, wear=0.9),
    "Knob": dict(PHOSPHATED, base=(0.0215, 0.0218, 0.0225), rough=(0.42, 0.54), wear=0.9),
    "Bolt": dict(base=(0.060, 0.0595, 0.058), rough=(0.36, 0.48), metal=0.6, wear_col=(0.30, 0.295, 0.285), wear_rough=0.28, wear=0.6, grime=0.8,
                 peel=0.1, micro="fine"),
    "Mount": dict(base=(0.0185, 0.0188, 0.0198), rough=(0.44, 0.56), metal=0.0, wear_col=(0.26, 0.26, 0.265), wear_rough=0.34, wear=0.7, grime=0.6,
                  peel=0.15, micro="fine"),
    # oiled walnut: dark, dull and open in the grain
    "Walnut": dict(base=(0.0500, 0.0232, 0.0122), rough=(0.58, 0.68), metal=0.0, wear_col=(0.090, 0.051, 0.030), wear_rough=0.62, wear=0.5, grime=0.6,
                   peel=0.08),
    "Fibreglass": dict(base=(0.0300, 0.0205, 0.0180), rough=(0.50, 0.62), metal=0.0, wear_col=(0.070, 0.054, 0.047), wear_rough=0.46, wear=0.5,
                       grime=0.6, peel=0.25, micro="mottle"),
    # black anodised aluminium, rubbed grey
    "Can": dict(base=(0.0165, 0.0165, 0.0175), rough=(0.46, 0.60), metal=0.0, wear_col=(0.115, 0.115, 0.118), wear_rough=0.40, wear=0.6, grime=0.5,
                peel=0.15, micro="fine"),
    "CanBore": dict(base=(0.008, 0.008, 0.008), rough=(0.85, 0.95), metal=0.0, wear_col=(0.008, 0.008, 0.008), wear_rough=0.9, wear=0.0, grime=0.0,
                    peel=0.0),
}
PHOSPHATE, RECEIVER, STEEL, KNURLED, KNOB, BOLT, MOUNT, WOOD, FIBREGLASS, CAN, CAN_BORE = (PREFIX + "_" + n for n in FINISHES)

RUB = {"Stock": 0.8, "StockLiner": 0.5, "ButtPlate": 0.9, "ShoulderRest": 0.9, "SlingSwivels": 0.8, "Handguard": 0.6, "HandguardClip": 0.6,
       "Receiver": 0.7, "OperatingRod": 1.0, "Bolt": 0.8, "BoltLock": 0.9, "Barrel": 0.4, "FrontBand": 0.8, "GasCylinder": 0.6, "GasLock": 0.7,
       "GasPlug": 0.8, "GasValve": 0.8, "FlashHider": 0.8, "HiderNut": 0.8, "FrontSight": 0.8, "TriggerHousing": 0.8, "Trigger": 0.9, "Safety": 1.0,
       "MagLatch": 1.0, "SelectorLock": 0.8, "RearAperture": 0.7, "WindageKnob": 0.9, "ElevationKnob": 0.9, "ScopeMount": 0.7, "MountKnob": 1.0, "Suppressor": 0.5}

DARK, FIGURE, PALE = (0.0170, 0.0078, 0.0046), (0.0265, 0.0118, 0.0063), (0.0780, 0.0405, 0.0222)
OLD = (0.0210, 0.0105, 0.0064)


def _stretched(g, co, scale, freq, **kw):
    return g.noise(kit._stretched(g, co, scale), freq, **kw)


def _pores(g, co):
    """Short open pores, long along the stock."""
    return g.ramp(_stretched(g, co, (1.0, 0.030, 1.0), 1500.0, detail=2.0), 0.56, 0.70)


def _walnut(g, co, m, col, rough, wear):
    def over(col, colour, much, how):
        return g.mixc(g.math("MULTIPLY", how, much), col, colour)
    # the growth rings: long nested curves on the flat sides
    field = _stretched(g, co, (1.0, 0.16, 1.0), 17.0, detail=1.5, rough=0.4)
    rings = g.math("SINE", g.math("MULTIPLY", field, 62.0))
    streaks = _stretched(g, co, (1.0, 0.035, 1.0), 330.0, detail=4.0, distortion=0.4)
    broad = _stretched(g, co, (1.0, 0.22, 1.0), 38.0, detail=2.0)
    col = over(col, FIGURE, 0.60, g.ramp(broad, 0.42, 0.68))
    col = over(col, DARK, 0.42, g.math("MULTIPLY", g.ramp(rings, 0.45, 1.0), g.ramp(streaks, 0.30, 0.60)))
    col = over(col, PALE, 0.34, g.ramp(streaks, 0.50, 0.32))
    col = over(col, FIGURE, 0.50, g.ramp(streaks, 0.52, 0.70))
    col = over(col, DARK, 0.70, _pores(g, co))
    # darker with oil where the hand goes round the wrist, and at the toe and the fore-end's nose
    stain = g.ramp(g.noise(co, 11.0, detail=2.0), 0.45, 0.72)
    col = over(col, OLD, 0.34, stain)
    dents = g.ramp(_stretched(g, co, (1.0, 0.45, 1.0), 120.0, detail=3.0, rough=0.6), 0.68, 0.74)
    col = over(col, OLD, 0.45, dents)
    return over(col, FINISHES["Walnut"]["wear_col"], 0.8, wear), g.mixf(dents, rough, 0.70), 0.0, None


def _walnut_height(g, co):
    return g.math("MULTIPLY", _pores(g, co), -0.16)


def _knurled(g, co):
    """Diamonds round a part turned about its own Y axis, for the middle 9.6 mm of its length."""
    p = kit_markings.xyz(g, co)
    n = kit_markings.normal(g)
    gate = g.math("MULTIPLY", g.ramp(g.math("ABSOLUTE", p["Y"]), mm(4.8), mm(4.4)), g.ramp(g.math("ABSOLUTE", n["Y"]), 0.5, 0.3))
    return g.math("MULTIPLY", g.math("MULTIPLY", kit.knurl(g, g.math("ARCTAN2", p["X"], p["Z"]), p["Y"], 16.0, 0.0024), gate), 0.55)


def _ribbed(g, co):
    """Fine ridges round the rim of a knob turned about its own X axis."""
    p = kit_markings.xyz(g, co)
    n = kit_markings.normal(g)
    ridges = g.math("SINE", g.math("MULTIPLY", g.math("ARCTAN2", p["Y"], p["Z"]), 48.0))
    return g.math("MULTIPLY", g.math("MULTIPLY", ridges, g.ramp(g.math("ABSOLUTE", n["X"]), 0.5, 0.3)), 0.6)


OWN = {"Receiver": markings.paint, "Walnut": _walnut}
EXTRAS = {f: paint.over(OWN.get(f), green=f in ("Walnut", "Fibreglass")) for f in FINISHES if f != "CanBore"}
HEIGHTS = {"Receiver": markings.height, "Walnut": _walnut_height, "Knurled": _knurled, "Knob": _ribbed}


def sources():
    return {**kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS), **magazines.sources()}


def names():
    return kit.names(PREFIX, FINISHES) + magazines.names()


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
    paint.set_properties()
