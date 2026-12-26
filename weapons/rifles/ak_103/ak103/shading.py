"""Black all over: dull paint on the pressed steel, a little more shine on the cover, near-black barrel
steel, satin plastic with its moulding lines, and pins left bright."""
import bpy
from weapon_kit import markings as kit_markings
from weapon_kit import shading as kit
from weapon_kit.ak import surfaces
from weapon_kit.engraving import Engraving
from weapon_kit.pistol.surfaces import lattice

from . import markings
from .frame import P, PREFIX, RECEIVER, SELECTOR, Y, Z, mm

PLASTIC_BASE = dict(kit.FINISHES["Polymer"], base=(0.0210, 0.0211, 0.0222), rough=(0.46, 0.58), wear_col=(0.050, 0.050, 0.052),
                    wear=0.45, peel=0.2)
FINISHES = {
    "Steel": dict(surfaces.BLUED, base=(0.0165, 0.0166, 0.0176), rough=(0.44, 0.58), wear=0.55),
    "Cover": dict(surfaces.BLUED, base=(0.0150, 0.0151, 0.0162), rough=(0.30, 0.42), wear=0.6),
    "Blued": dict(surfaces.BLUED, base=(0.0130, 0.0133, 0.0146), rough=(0.30, 0.44), wear=0.45),
    "Pins": dict(surfaces.BLUED, base=(0.030, 0.030, 0.031), rough=(0.36, 0.50), metal=0.45, wear=0.6, wear_col=(0.20, 0.197, 0.19)),
    # the trigger group's pins are left bare, and the stock's latch is duller
    "Bright": dict(kit.FINISHES["Blued"], base=(0.235, 0.226, 0.206), rough=(0.32, 0.44), metal=0.85, wear=0.4,
                   wear_col=(0.40, 0.39, 0.365), grime=0.9, peel=0.1, micro="fine"),
    "Latch": dict(kit.FINISHES["Blued"], base=(0.165, 0.161, 0.155), rough=(0.34, 0.48), metal=0.8, wear=0.5,
                  wear_col=(0.30, 0.295, 0.28), grime=0.9, peel=0.1, micro="fine"),
    "Leaf": dict(surfaces.BLUED, base=(0.115, 0.110, 0.102), rough=(0.38, 0.52), metal=0.6, wear=0.8),
    "Plastic": PLASTIC_BASE,
    "Grip": dict(PLASTIC_BASE, base=(0.0240, 0.0239, 0.0252), rough=(0.50, 0.62)),
    "Rubber": dict(kit.FINISHES["Polymer"], base=(0.0145, 0.0145, 0.0150), rough=(0.60, 0.74), wear=0.4),
}
STEEL, COVER, BLUED, PINS, BRIGHT, LATCH, LEAF, PLASTIC, GRIP, RUBBER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal("Receiver"), RECEIVER - mm(1.0), -1.0)
COVER_NUMBER = Engraving(markings.decal("TopCover"), mm(16.6), -1.0)
CARRIER_NUMBER = Engraving(markings.decal("BoltCarrier"), mm(12.4), -1.0)
RUB = {"Receiver": 0.7, "Rivets": 0.6, "Pins": 0.4, "StockLatch": 0.4, "SightRail": 0.5, "SightRailRivets": 0.5, "TopCover": 0.7,
       "CoverCatch": 0.8, "BoltCarrier": 0.6, "TriggerGuard": 0.6, "Trigger": 0.9, "MagCatch": 0.9, "Selector": 1.0,
       "SelectorAxle": 0.7, "Barrel": 0.4, "MuzzleBrake": 0.6, "GasBlock": 0.6, "FrontSlingLoop": 0.8, "GasTube": 0.5,
       "FrontSight": 0.7, "FrontSightPost": 0.6, "RearSightBlock": 0.6, "GasTubeLever": 0.8, "RearSightLeaf": 0.6,
       "RearSightSlider": 0.8, "HandguardLower": 0.6, "HandguardUpper": 0.5, "UpperFerrules": 0.6, "HandguardCap": 0.6,
       "Grip": 0.7, "GripMount": 0.5, "Stock": 0.6, "StockHinge": 0.45, "StockKnuckle": 0.45, "StockRelease": 0.8, "ButtPlate": 0.6,
       "ButtRibs": 0.7, "ButtButton": 0.6, "StockSlingLoop": 0.8}
MARKED = ("Receiver", "TopCover", "BoltCarrier")

SCRAPE = 750.0  # the column of the line the selector's tab has scraped down the receiver
PANEL = [P(c, r) for c, r in ((486.6, 353.4), (518.6, 363), (561, 226), (524, 226))]  # the grip's chequering
STEP_ALONG, STEP_DOWN = (mm(2.35), mm(0.0)), (mm(0.55), mm(1.85))


def _scrape(g, co):
    p = kit_markings.xyz(g, co)
    lean = g.math("ADD", g.math("SUBTRACT", p["Y"], Y(SCRAPE)), g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], SELECTOR[1]), -0.05))
    line = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", lean), mm(0.25), mm(0.7)))
    ends = kit.band(g, p["Z"], Z(168), Z(113), mm(1.0))
    side = g.math("MULTIPLY", g.ramp(p["X"], -RECEIVER + mm(1), -RECEIVER + mm(0.6)), g.attr("receiver"))
    broken = g.ramp(g.noise(kit._stretched(g, co, (1.0, 1.0, 0.1)), 2600.0, detail=3.0), 0.34, 0.60)
    return g.math("MULTIPLY", g.math("MULTIPLY", line, ends), g.math("MULTIPLY", side, broken))


def _steel(g, co, m, col, rough, wear):
    col, rough, wear = surfaces.worn(g, co, m, wear, col, rough, bare=0.7, keen=1.2)
    wear = g.math("MAXIMUM", wear, g.math("MULTIPLY", _scrape(g, co), 0.8))
    return ENGRAVING.paint(g, co, m, col, rough, wear)


def _cover(g, co, m, col, rough, wear):
    """Wear shows on the cover's rim and rear bend, not along its round back, which is tight enough to
    pass for an edge."""
    p = kit_markings.xyz(g, co)
    col, rough, wear = surfaces.worn(g, co, m, wear, col, rough, bare=0.7, keen=1.2)
    low = g.ramp(p["Z"], Z(80), Z(84))
    bend = g.math("MULTIPLY", g.ramp(p["Y"], Y(531), Y(520)), 0.7)
    rim = g.math("MULTIPLY", g.ramp(p["Y"], Y(760), Y(768)), g.ramp(p["Z"], Z(57), Z(60)))
    kept = g.math("MAXIMUM", low, g.math("MAXIMUM", bend, rim))
    wear, m["rub"] = g.math("MULTIPLY", wear, kept), g.math("MULTIPLY", m["rub"], kept)
    return COVER_NUMBER.paint(g, co, m, col, rough, wear)


def _plain(g, co, m, col, rough, wear):
    return (*surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0), None)


def _blued(g, co, m, col, rough, wear):
    col, rough, wear = surfaces.worn(g, co, m, wear, col, rough, bare=0.6, keen=1.0)
    return CARRIER_NUMBER.paint(g, co, m, col, rough, wear)


def _seam(g, co):
    """The moulding line down the middle of each plastic part."""
    p, n = kit_markings.world(g, co), kit_markings.normal(g)
    line = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", p["X"]), mm(0.12), mm(0.42)))
    return g.math("MULTIPLY", line, g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", n["X"]), 0.4, 0.6)))


def _plastic(g, co, m, col, rough, wear):
    seam = _seam(g, co)
    # polished where it is held
    sheen = g.ramp(g.noise(co, 17.0, detail=2.0), 0.42, 0.66)
    return col, g.math("SUBTRACT", g.mixf(seam, rough, 0.44), g.math("MULTIPLY", sheen, 0.05)), wear, None


def _plastic_height(g, co):
    return g.math("MULTIPLY", _seam(g, co), 0.35)


def _within(g, co, corners, soft):
    """1 inside a four-sided panel on the grip's sides, given anticlockwise as (y, z) seen from the left."""
    p, n = kit_markings.xyz(g, co), kit_markings.normal(g)
    out = g.ramp(g.math("ABSOLUTE", n["X"]), 0.60, 0.80)
    middle = [sum(c[k] for c in corners) / len(corners) for k in (0, 1)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        ny, nz = b[1] - a[1], a[0] - b[0]
        size = (ny * ny + nz * nz) ** 0.5
        if (middle[0] - a[0]) * ny + (middle[1] - a[1]) * nz < 0:
            size = -size
        off = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", p["Y"], a[0]), ny / size),
                     g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], a[1]), nz / size))
        out = g.math("MULTIPLY", out, g.ramp(off, 0.0, soft))
    return out


def _chequer(g, co):
    """(inside the panel, how high the point stands in its chequering)."""
    p = kit_markings.xyz(g, co)
    return _within(g, co, PANEL, mm(0.5)), g.ramp(lattice(g, p["Y"], p["Z"], STEP_ALONG, STEP_DOWN), 0.10, 0.75)


def _grip(g, co, m, col, rough, wear):
    inside, high = _chequer(g, co)
    groove = g.math("MULTIPLY", inside, g.math("SUBTRACT", 1.0, high))
    col = g.mixc(g.math("MULTIPLY", groove, 0.75), col, (0.0050, 0.0050, 0.0052))
    return col, g.mixf(groove, rough, 0.75), g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, inside)), None


def _grip_height(g, co):
    inside, high = _chequer(g, co)
    sunk = g.math("MULTIPLY", inside, g.math("SUBTRACT", g.math("MULTIPLY", high, 1.5), 2.0))
    return g.math("ADD", sunk, _plastic_height(g, co))


EXTRAS = {"Steel": _steel, "Cover": _cover, "Blued": _blued, "Pins": _plain, "Latch": _plain, "Leaf": _plain, "Plastic": _plastic, "Grip": _grip}
HEIGHTS = {"Steel": ENGRAVING.height, "Cover": COVER_NUMBER.height, "Blued": CARRIER_NUMBER.height, "Plastic": _plastic_height,
           "Grip": _grip_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in MARKED:
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
    bpy.data.objects[PREFIX + "_Receiver"]["receiver"] = 1
