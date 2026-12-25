import bpy
from weapon_kit import shading as kit
from weapon_kit.engraving import Engraving
from weapon_kit.markings import world

from . import markings
from .frame import PREFIX, S, SPLIT_Z, Y, Z, mm

FINISHES = {
    # stoved paint over phosphate, a warm grey green
    "Receiver": dict(kit.FINISHES["Steel"], base=(0.064, 0.0650, 0.0590), rough=(0.50, 0.62), metal=0.0, wear_col=(0.20, 0.198, 0.19),
                     wear_rough=0.40, wear=0.75, grime=0.7, peel=0.45, micro="peel"),
    "Steel": dict(kit.FINISHES["Steel"], base=(0.0270, 0.0275, 0.0270), rough=(0.44, 0.56), wear=0.7),
    "Phosphate": dict(kit.FINISHES["Blued"], base=(0.0200, 0.0203, 0.0208), rough=(0.46, 0.58), metal=0.3, wear=0.55),
    "Barrel": dict(kit.FINISHES["Blued"], base=(0.0230, 0.0232, 0.0232), rough=(0.48, 0.60), metal=0.25, wear=0.5),
    "Bright": dict(base=(0.30, 0.285, 0.265), rough=(0.28, 0.40), metal=0.8, wear_col=(0.5, 0.49, 0.47), wear_rough=0.26, wear=0.3,
                   grime=0.7, peel=0.1, micro="fine"),
    "Polymer": dict(kit.FINISHES["Furniture"], base=(0.0185, 0.0188, 0.0198), rough=(0.54, 0.66), wear=0.35),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.0165, 0.0166, 0.0170)),
}
RECEIVER, STEEL, PHOSPHATE, BARREL, BRIGHT, POLYMER, RUBBER = (PREFIX + "_" + n for n in FINISHES)

RED, WHITE = (0.42, 0.022, 0.014), (0.62, 0.61, 0.58)
MARKS = [Engraving(lambda side, c=name: markings.decal(side, c), mm(10.5), -1.0, white=fill)
         for name, fill in (("red", RED), ("white", WHITE))]
RUB = {"Receiver": 0.7, "LowerReceiver": 0.8, "RearSight": 0.8, "RearSightDrum": 0.9, "RearSightFittings": 0.9, "CoverRivets": 0.9,
       "BoltCarrier": 0.7, "ChargingHandle": 1.0, "Selector": 1.0, "Trigger": 0.9, "TriggerGuard": 0.8, "MagRelease": 0.9, "Pins": 0.9,
       "LeftFittings": 0.9, "Grip": 0.6, "Stock": 0.6, "StockLatch": 0.7, "ButtPad": 0.5}
FRONT_RUB = {"Barrel": 0.3, "GasBlock": 0.8, "FrontSight": 0.9, "GasValve": 0.9, "FlashHider": 0.9, "Handguard": 0.6}
MARKED = ("Receiver", "LowerReceiver", "RearSight", "RearSightDrum")
# the SG 551's ribs: a groove either side of each, 13.05 columns apart, round the lower half only
RIB_FIRST, RIB_LAST, RIB_PITCH = 898.6, 1212.0, 13.05
# the SG 552's: two rows of shallow pockets on each side, in the columns and rows of its own picture
POCKETS, POCKET_PITCH, POCKET_WIDE, POCKET_ROWS = (631.0, 11), 9.1, 7.0, ((66.0, 81.4), (87.2, 98.8))
# the grip's fine level grooves
GROOVE_FIRST, GROOVE_PITCH, GROOVES = 234.4, 8.0, 9


def _marked(g, co, m, col, rough, wear):
    paints = [e.paint(g, co, m, col, rough, wear)[3] for e in MARKS]

    def paint(*look):
        for p in paints:
            look = p(*look)
        return look
    return col, rough, wear, paint


def _marked_height(g, co):
    return g.math("ADD", *(e.height(g, co) for e in MARKS))


def _axis(g, socket, zero, one):
    """A picture's columns or rows, from a world axis and where its 0 and 1 stand."""
    return g.math("DIVIDE", g.math("SUBTRACT", zero, socket), zero - one)


def _within(g, value, low, high, soft):
    return g.math("MULTIPLY", g.ramp(value, low, low + soft), g.math("SUBTRACT", 1.0, g.ramp(value, high - soft, high)))


def _from_pitch(g, value, pitch):
    """How far a value is from the middle of its own step."""
    return g.math("MULTIPLY", g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("DIVIDE", value, pitch)), 0.5)), pitch)


def _ribs(g, p):
    column = g.math("SUBTRACT", _axis(g, p["Y"], Y(0), Y(1)), RIB_FIRST - RIB_PITCH / 2)
    groove = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", g.math("SUBTRACT", _from_pitch(g, column, RIB_PITCH), 1.75)), 0.35, 0.85))
    low = g.ramp(g.math("SUBTRACT", SPLIT_Z - mm(1.2), p["Z"]), 0.0, mm(0.3))
    return g.math("MULTIPLY", g.math("MULTIPLY", groove, low), _within(g, column, 0.0, RIB_LAST - RIB_FIRST + 0.5, 0.5))


def _pads(g, p):
    """The faint row of pads above the SG 551's ribs."""
    column = g.math("SUBTRACT", _axis(g, p["Y"], Y(0), Y(1)), RIB_FIRST + RIB_PITCH / 2)
    row = _axis(g, p["Z"], Z(0), Z(1))
    wide = g.math("SUBTRACT", 1.0, g.ramp(_from_pitch(g, column, RIB_PITCH), 4.4, 5.4))
    return g.math("MULTIPLY", g.math("MULTIPLY", wide, _within(g, row, 103.6, 118.2, 1.0)), _within(g, column, 0.0, RIB_LAST - RIB_FIRST, 0.5))


def _pockets(g, p):
    first, count = POCKETS
    column = g.math("SUBTRACT", _axis(g, p["Y"], S.Y(0), S.Y(1)), first - (POCKET_PITCH - POCKET_WIDE) / 2)
    row = _axis(g, p["Z"], S.Z(0), S.Z(1))
    wide = g.math("SUBTRACT", 1.0, g.ramp(_from_pitch(g, column, POCKET_PITCH), POCKET_WIDE / 2 - 0.35, POCKET_WIDE / 2 + 0.35))
    rows = g.math("ADD", *(_within(g, row, a, b, 0.7) for a, b in POCKET_ROWS))
    return g.math("MULTIPLY", g.math("MULTIPLY", wide, rows), _within(g, column, 0.0, POCKET_PITCH * count, 0.2))


def _grooves(g, p):
    row = g.math("SUBTRACT", _axis(g, p["Z"], Z(0), Z(1)), GROOVE_FIRST - GROOVE_PITCH / 2)
    line = g.math("SUBTRACT", 1.0, g.ramp(_from_pitch(g, row, GROOVE_PITCH), 0.35, 1.0))
    # they stop short of the front and back straps, where the surface turns away from the side
    side = g.ramp(g.math("ABSOLUTE", p["X"]), mm(8.5), mm(11.0))
    return g.math("MULTIPLY", g.math("MULTIPLY", line, side), _within(g, row, 0.0, GROOVE_PITCH * GROOVES, 0.2))


RELIEF = (("ribs", _ribs, -3.2), ("ribs", _pads, -1.0), ("pockets", _pockets, -3.4), ("grooves", _grooves, -1.4))


def _moulded(g, co):
    """What is moulded into the plastic; each part carries the property of its own pattern."""
    p = world(g, co)
    total = 0.0
    for name, pattern, depth in RELIEF:
        total = g.math("ADD", total, g.math("MULTIPLY", pattern(g, p), g.math("MULTIPLY", g.attr(name), depth)))
    return total


def sources():
    marked = {n: _marked for n in ("Receiver", "Steel")}
    return kit.sources(PREFIX, FINISHES, marked, {**{n: _marked_height for n in marked}, "Polymer": _moulded})


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in {**RUB, **FRONT_RUB, **{n + "551": r for n, r in FRONT_RUB.items()}}.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
    for name, pattern in (("Handguard551", "ribs"), ("Handguard", "pockets"), ("Grip", "grooves")):
        bpy.data.objects[PREFIX + "_" + name][pattern] = 1.0
