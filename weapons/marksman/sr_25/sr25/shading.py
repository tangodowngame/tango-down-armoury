import math

import bpy
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit import wear
from weapon_kit.engraving import Engraving
from weapon_kit.pistol.surfaces import lattice

from . import frame, markings, suppressor
from .frame import PREFIX, Z, mm

_ANODISED = dict(kit.FINISHES["Anodised"], base=(0.0066, 0.0067, 0.0071), rough=(0.44, 0.56), wear_col=(0.16, 0.16, 0.165), wear_rough=0.36, wear=0.5, grime=0.5,
                 peel=0.12, micro="fine")
_STEEL = dict(kit.FINISHES["Blued"], base=(0.0125, 0.0126, 0.0130), rough=(0.44, 0.56), metal=0.2, wear_col=(0.17, 0.17, 0.172), wear_rough=0.36, wear=0.6, grime=0.5,
              peel=0.12, micro="fine")
_PLASTIC = dict(kit.FINISHES["Furniture"], base=(0.0130, 0.0130, 0.0130), rough=(0.56, 0.70), wear_col=(0.040, 0.040, 0.040), wear=0.5, grime=0.4, peel=0.2)
FINISHES = {
    "Receiver": _ANODISED,
    "Fore": dict(_ANODISED, base=(0.0072, 0.0073, 0.0076)),
    "Nut": dict(_ANODISED, base=(0.0230, 0.0232, 0.0240), rough=(0.46, 0.58)),
    "Handle": dict(_ANODISED, base=(0.0165, 0.0166, 0.0172), wear=0.7),
    "Steel": _STEEL,
    "Sight": dict(_STEEL, base=(0.0290, 0.0291, 0.0295)),
    "Drum": dict(_STEEL, base=(0.0290, 0.0291, 0.0295)),
    "Barrel": dict(_STEEL, base=(0.0230, 0.0222, 0.0212), rough=(0.46, 0.58)),
    "Cover": dict(_STEEL, base=(0.0245, 0.0240, 0.0222), rough=(0.48, 0.60)),
    "Carrier": dict(_STEEL, base=(0.0420, 0.0420, 0.0430), rough=(0.36, 0.48), metal=0.5, wear_col=(0.24, 0.24, 0.242)),
    "Spring": dict(_STEEL, base=(0.22, 0.20, 0.17), rough=(0.34, 0.46), metal=0.7),
    "Clip": dict(_STEEL, base=(0.0420, 0.0330, 0.0270), rough=(0.42, 0.54), metal=0.4),
    "Rings": dict(_STEEL, base=(0.0330, 0.0322, 0.0300), rough=(0.50, 0.62)),
    "Plastic": _PLASTIC,
    "Stock": dict(_PLASTIC, base=(0.0300, 0.0299, 0.0295), rough=(0.58, 0.72)),
    "Can": dict(_STEEL, base=(0.0330, 0.0330, 0.0334), rough=(0.58, 0.72), wear=0.4),
}
RECEIVER, FORE, NUT, HANDLE, STEEL, SIGHT, DRUM, BARREL, COVER, CARRIER, SPRING, CLIP, RINGS, PLASTIC, STOCK, CAN = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(16.0), Z(1000))
FORE_TEXT = Engraving(markings.fore, mm(11.4), Z(1000), white=(0.24, 0.235, 0.22))
RUB = {"Upper": 0.6, "UpperRail": 0.7, "Lower": 0.6, "ForeEnd": 0.5, "TopRail": 0.7, "SideRails": 0.7, "Barrel": 0.4, "BoltCarrier": 0.6, "ChargingHandle": 0.9,
       "Trigger": 0.9, "Selector": 0.9, "MagCatch": 0.8, "BoltCatch": 0.8, "Grip": 0.6, "Stock": 0.5, "ButtPlate": 0.6, "ScopeRings": 0.6, "Suppressor": 0.5}


def _edges(level, share, reach=0.8):
    def extra(g, co, m, col, rough, worn):
        m["rub"] = wear.edges(g, co, m, mm(reach), level)
        return col, rough, g.math("MULTIPLY", m["rub"], share), None
    return extra


def _engraved(engraving, level):
    def extra(g, co, m, col, rough, worn):
        col, rough, worn, _ = _edges(level, 0.7, 0.9)(g, co, m, col, rough, worn)
        return engraving.paint(g, co, m, col, rough, worn)
    return extra


def _coils(g, co, m, col, rough, worn):
    gap = g.ramp(_wave(g, co), 0.1, -0.7)
    return g.mixc(gap, col, (0.004, 0.004, 0.004)), rough, worn, None


def _wave(g, co):
    return g.math("SINE", g.math("MULTIPLY", marks.xyz(g, co)["Y"], 2 * math.pi / mm(0.95)))


def _coil_height(g, co):
    return g.math("MULTIPLY", _wave(g, co), 0.6)


def _drum(g, co, m, col, rough, worn):
    """Short white lines round the coned face."""
    col, rough, worn, _ = _edges(0.6, 0.7)(g, co, m, col, rough, worn)
    p = marks.xyz(g, co)
    r = g.node("ShaderNodeVectorMath", {"Vector": g.node("ShaderNodeCombineXYZ", {"X": 0.0, "Y": p["Y"], "Z": p["Z"]}).outputs[0]}, operation="LENGTH").outputs["Value"]
    turn = g.math("MULTIPLY", g.math("ARCTAN2", p["Z"], p["Y"]), 20 / (2 * math.pi))
    off = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", g.math("ADD", turn, 20.0)), 0.5))
    line = g.math("MULTIPLY", g.ramp(off, 0.05, 0.03), kit.band(g, r, mm(7.4), mm(8.7), mm(0.1)))
    return g.mixc(g.math("MULTIPLY", line, 0.8), col, (0.22, 0.22, 0.21)), rough, worn, None


def _chequer(g, co):
    """Raised points on both sides of the grip, inside the panel, in rows that follow its slant."""
    w, n = marks.world(g, co), marks.normal(g)
    inside = marks.project(g, markings.panel(), w["Y"], w["Z"], g.ramp(g.math("ABSOLUTE", n["X"]), 0.45, 0.65))
    points = lattice(g, w["Y"], w["Z"], (mm(1.75), mm(0.62)), (mm(0.62), -mm(1.75)))
    cut = g.math("MULTIPLY", g.math("SUBTRACT", g.ramp(points, 0.05, 0.75), 1.0), 1.5)
    return g.math("MULTIPLY", g.math("MULTIPLY", cut, inside), g.attr("chequer"))


def _dimples(g, co):
    """Round hollows pressed into the suppressor's tube."""
    w = marks.world(g, co)
    total, r = 0.0, mm(suppressor.R)
    turn = g.math("ARCTAN2", g.math("SUBTRACT", w["Z"], frame.BORE_Z), w["X"])
    rows = {}
    for y, a in suppressor.dimples():
        rows.setdefault(y, a % 60)
    for y, a in rows.items():
        part = g.math("FRACT", g.math("ADD", g.math("DIVIDE", g.math("SUBTRACT", turn, math.radians(a)), math.pi / 3), 10.5))
        u = g.math("MULTIPLY", g.math("SUBTRACT", part, 0.5), r * math.pi / 3)
        flat = g.node("ShaderNodeCombineXYZ", {"X": u, "Y": g.math("SUBTRACT", w["Y"], y), "Z": 0.0}).outputs[0]
        d = g.node("ShaderNodeVectorMath", {"Vector": flat}, operation="LENGTH").outputs["Value"]
        total = g.math("ADD", total, g.ramp(d, mm(3.0), mm(0.6)))
    return g.math("MULTIPLY", total, -1.3)


EXTRAS = {n: _edges(0.60, 0.70) for n in ("Nut", "Handle", "Steel", "Sight", "Barrel", "Cover", "Carrier", "Rings")}
EXTRAS.update({"Receiver": _engraved(ENGRAVING, 0.55), "Fore": _engraved(FORE_TEXT, 0.55), "Spring": _coils, "Drum": _drum, "Can": _edges(0.5, 0.6)})
HEIGHTS = {"Receiver": ENGRAVING.height, "Fore": FORE_TEXT.height, "Spring": _coil_height, "Plastic": _chequer, "Can": _dimples}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    for name in ("Lower", "ForeEnd"):
        bpy.data.objects[PREFIX + "_" + name]["markings"] = 1
    bpy.data.objects[PREFIX + "_Grip"]["chequer"] = 1.0
