import bpy

from weapon_kit import shading as kit
from weapon_kit.hk_rifle import marks, surfaces

from . import markings
from .frame import PREFIX, mm

FINISHES = {
    "Polymer": dict(kit.FINISHES["Furniture"], base=(0.020, 0.0205, 0.022), rough=(0.56, 0.72)),
    "Steel": kit.FINISHES["Steel"],
    "Blued": dict(kit.FINISHES["Blued"], base=(0.075, 0.075, 0.076)),
    "Carrier": dict(surfaces.CARRIER, base=(0.105, 0.102, 0.098), rough=(0.42, 0.54), metal=0.75),
    "Control": dict(kit.FINISHES["Polymer"], base=(0.030, 0.030, 0.031)),
    "Rubber": kit.FINISHES["Rubber"],
    "Anodised": dict(kit.FINISHES["Anodised"], base=(0.022, 0.0225, 0.024), rough=(0.44, 0.58)),
}
POLYMER, STEEL, BLUED, CARRIER, CONTROL, RUBBER, ANODISED = (PREFIX + "_" + n for n in FINISHES)

RUB = {"Receiver": 0.45, "TriggerHousing": 0.6, "Bolt": 0.4, "CockingHandle": 0.9, "Selector": 0.9,
       "Trigger": 0.9, "MagRelease": 0.9, "BoltCatch": 0.7, "Barrel": 0.4, "FrontSight": 0.6,
       "RearSight": 0.6, "Stock": 0.6, "ButtPad": 0.7, "StockRelease": 0.7, "TopRail": 0.6,
       "UnderRail": 0.6, "SideRails": 0.6, "M68Saddle": 0.4}
MARKED = ("Receiver", "TriggerHousing", "Bolt", "Selector", "Fittings")
CHECKERED = ("TriggerHousing",)

MARKS = marks.Engraving(markings.decal, mm(12.0), markings.RED_BELOW, white=(0.45, 0.44, 0.42),
                        red=(0.40, 0.030, 0.020))


class _Panel(marks.Engraving):
    """The checkering shows only on objects with the "checkered" property."""

    def _marks(self, g, co, channel="Red", above=0.0):
        real = g.attr
        g.attr = lambda name: real("checkered" if name == "markings" else name)
        try:
            return super()._marks(g, co, channel, above)
        finally:
            del g.attr


PANEL = _Panel(markings.panel, mm(5.0), 0.0)


def _polymer(g, co, m, col, rough, wear):
    cut = PANEL._marks(g, co)
    col = g.mixc(g.math("MULTIPLY", cut, 0.55), col, (0.007, 0.007, 0.008))
    return MARKS.paint(g, co, m, col, rough, wear)


def _polymer_height(g, co):
    return g.math("ADD", MARKS.height(g, co), g.math("MULTIPLY", PANEL.height(g, co), 0.8))


EXTRAS = {"Polymer": _polymer, "Carrier": MARKS.paint, "Control": MARKS.paint, "Steel": MARKS.paint}
HEIGHTS = {"Polymer": _polymer_height, "Carrier": MARKS.height, "Control": MARKS.height,
           "Steel": MARKS.height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for prop, parts in (("markings", MARKED), ("checkered", CHECKERED)):
        for name in parts:
            bpy.data.objects[PREFIX + "_" + name][prop] = 1
