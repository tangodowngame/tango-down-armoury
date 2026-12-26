import bpy
from magazines import shading as magazines
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving

from . import markings
from .frame import PREFIX, Z, mm

PHOSPHATED = dict(kit.FINISHES["Blued"], base=(0.0185, 0.0188, 0.0195), rough=(0.42, 0.54), metal=0.3, wear=0.5)
FINISHES = {
    # painted glass fibre: near-black, dull and pebbled
    "Stock": dict(base=(0.0265, 0.0269, 0.0274), rough=(0.64, 0.78), metal=0.0, wear_col=(0.078, 0.078, 0.078), wear_rough=0.62, wear=0.45, grime=0.5,
                  peel=0.2),
    "Phosphate": PHOSPHATED,
    "Receiver": dict(PHOSPHATED, wear=0.55),
    "Steel": dict(PHOSPHATED, base=(0.0170, 0.0173, 0.0182), rough=(0.38, 0.50), wear=0.7),
    "Base": dict(PHOSPHATED, base=(0.034, 0.0338, 0.0328), rough=(0.50, 0.62), wear=0.6),
    "Knurled": dict(PHOSPHATED, base=(0.0215, 0.0218, 0.0222), wear=0.8),
    "Bolt": dict(base=(0.085, 0.085, 0.087), rough=(0.30, 0.42), metal=0.7, wear_col=(0.30, 0.30, 0.30), wear_rough=0.26, wear=0.5, grime=0.7, peel=0.1,
                 micro="fine"),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.0260, 0.0260, 0.0265)),
    "Brass": magazines.FINISHES["Brass"],
    "Copper": magazines.FINISHES["Copper"],
}
STOCK, PHOSPHATE, RECEIVER, STEEL, BASE, KNURLED, BOLT, RUBBER, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(13.6), Z(400))
RUB = {"Stock": 0.6, "ButtPad": 0.4, "ButtRods": 0.4, "LengthWheel": 0.9, "Barrel": 0.35, "RecoilLug": 0.4, "FrontSightBase": 0.8, "Receiver": 0.6,
       "Tang": 0.5, "FrontBase": 0.7, "RearBase": 0.7, "Bolt": 0.9, "BoltShroud": 0.7, "Safety": 1.0, "Trigger": 0.9, "TriggerGuard": 0.8,
       "Floorplate": 0.7, "SlingStuds": 0.9, "Rounds": 0.4}
DARK, PALE = (0.0115, 0.0117, 0.0120), (0.0620, 0.0627, 0.0635)


def _lumps(g, co):
    return g.ramp(g.noise(co, 760.0, detail=1.0, rough=0.45), 0.30, 0.70)


def _pebble(g, co):
    """The paint's texture: soft lumps about a millimetre across, broken by finer ones."""
    return g.math("ADD", g.math("MULTIPLY", _lumps(g, co), 0.42), g.math("MULTIPLY", g.noise(co, 2300.0, detail=2.0), 0.42))


def _mottled(g, co, m, col, rough, wear):
    """Slightly uneven in tone, a few millimetres to a patch, and paler on the crowns of the lumps."""
    patch = g.noise(co, 330.0, detail=4.0, rough=0.70)
    broad = g.noise(co, 34.0, detail=2.0)
    lumps = _lumps(g, co)
    col = g.mixc(g.math("MULTIPLY", g.ramp(patch, 0.50, 0.68), 0.42), col, DARK)
    col = g.mixc(g.math("MULTIPLY", g.ramp(patch, 0.48, 0.32), 0.36), col, PALE)
    col = g.mixc(g.math("MULTIPLY", g.ramp(broad, 0.45, 0.70), 0.22), col, DARK)
    col = g.mixc(g.math("MULTIPLY", lumps, 0.26), col, PALE)
    return col, rough, wear, None


def _knurl(g, co):
    """Diamonds round the wheel, which turns about its own tilted axis; near enough to Y for its rim."""
    p, n = kit_markings.xyz(g, co), kit_markings.normal(g)
    gate = g.ramp(g.math("ABSOLUTE", n["Y"]), 0.6, 0.4)
    return g.math("MULTIPLY", g.math("MULTIPLY", kit.knurl(g, g.math("ARCTAN2", p["X"], p["Z"]), p["Y"], 40.0, 0.0030), gate), 0.8)


EXTRAS = {"Receiver": ENGRAVING.paint, "Stock": _mottled}
HEIGHTS = {"Receiver": ENGRAVING.height, "Stock": _pebble, "Knurled": _knurl}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Receiver"]["markings"] = 1
