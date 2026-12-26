import math

import bpy
from weapon_kit import shading as kit
from weapon_kit import markings as kit_markings
from weapon_kit import wear
from weapon_kit.engraving import Engraving
from weapon_kit.pistol.surfaces import diamonds

from . import frame, markings
from .frame import P, PREFIX, Y, Z, mm

_STEEL = dict(kit.FINISHES["Blued"], base=(0.0215, 0.0217, 0.0222), rough=(0.46, 0.58), metal=0.25, wear_col=(0.17, 0.17, 0.172), wear_rough=0.36, wear=0.6,
              grime=0.5, peel=0.12, micro="fine")
FINISHES = {
    "Receiver": dict(_STEEL, base=(0.0680, 0.0682, 0.0650), rough=(0.52, 0.64), micro="mottle", wear_col=(0.33, 0.33, 0.325)),
    "Barrel": dict(_STEEL, base=(0.0190, 0.0192, 0.0197), rough=(0.38, 0.50)),
    "Brake": dict(_STEEL, base=(0.0230, 0.0231, 0.0232), rough=(0.62, 0.72), wear=0.5, wear_col=(0.30, 0.30, 0.30)),
    "Steel": _STEEL,
    "Carrier": dict(_STEEL, base=(0.0700, 0.0700, 0.0715), rough=(0.36, 0.48), metal=0.5, wear_col=(0.24, 0.24, 0.242)),
    "Spring": dict(_STEEL, base=(0.0600, 0.0600, 0.0600), rough=(0.40, 0.52), metal=0.4),
    "Pin": dict(_STEEL, base=(0.30, 0.30, 0.295), rough=(0.34, 0.46), metal=0.8, wear_col=(0.45, 0.45, 0.44)),
    "Grip": dict(kit.FINISHES["Polymer"], base=(0.0320, 0.0320, 0.0325), rough=(0.58, 0.72), wear_col=(0.055, 0.055, 0.056)),
    "Rubber": dict(kit.FINISHES["Rubber"], base=(0.0400, 0.0400, 0.0405)),
}
RECEIVER, BARREL, BRAKE, STEEL, CARRIER, SPRING, PIN, GRIP, RUBBER = (PREFIX + "_" + n for n in FINISHES)

ENGRAVING = Engraving(markings.decal, mm(15.8), Z(600))
RUB = {"Receiver": 0.6, "Lower": 0.6, "Barrel": 0.4, "MuzzleBrake": 0.7, "BoltCarrier": 0.6, "ChargingHandle": 0.8, "Trigger": 0.8, "Safety": 0.8,
       "Grip": 0.5, "ButtPad": 0.4, "CarryHandle": 0.6, "CarryHandleGrip": 0.5}


def _edges(level, share, reach=1.1):
    def extra(g, co, m, col, rough, worn):
        m["rub"] = wear.edges(g, co, m, mm(reach), level)
        return col, rough, g.math("MULTIPLY", m["rub"], share), None
    return extra


def _receiver(g, co, m, col, rough, worn):
    col, rough, worn, _ = _edges(0.70, 0.75, 1.4)(g, co, m, col, rough, worn)
    return ENGRAVING.paint(g, co, m, col, rough, worn)


def _coils(g, co, m, col, rough, worn):
    y = kit_markings.xyz(g, co)["Y"]
    gap = g.ramp(g.math("SINE", g.math("MULTIPLY", y, 2 * math.pi / mm(4.2))), 0.1, -0.7)
    return g.mixc(gap, col, (0.004, 0.004, 0.004)), rough, worn, None


def _coil_height(g, co):
    return g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", kit_markings.xyz(g, co)["Y"], 2 * math.pi / mm(4.2))), 1.5)


GRIP_FIELD = [(452, 262), (482, 283), (479, 303), (440, 352), (393, 338)]


def _chequer(g, co):
    """Fine chequering on the pistol grip's sides, inside a plain border."""
    w, n = kit_markings.world(g, co), kit_markings.normal(g)
    inside = g.ramp(g.math("ABSOLUTE", n["X"]), 0.72, 0.86)
    pts = [P(*p) for p in GRIP_FIELD]
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) < 0:
        pts = pts[::-1]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dy, dz = b[0] - a[0], b[1] - a[1]
        k = math.hypot(dy, dz)
        d = g.math("ADD", g.math("MULTIPLY", w["Y"], -dz / k), g.math("ADD", g.math("MULTIPLY", w["Z"], dy / k), (a[0] * dz - a[1] * dy) / k))
        inside = g.math("MULTIPLY", inside, g.ramp(d, 0.0, mm(0.5)))
    cut = g.math("MULTIPLY", g.math("SUBTRACT", diamonds(g, w["Y"], w["Z"], mm(2.3), mm(2.3)), 1.0), 1.2)
    return g.math("MULTIPLY", g.math("MULTIPLY", cut, inside), g.attr("chequer"))


EXTRAS = {n: _edges(0.60, 0.70) for n in ("Barrel", "Steel", "Carrier")}
EXTRAS.update({"Receiver": _receiver, "Brake": _edges(0.75, 0.85), "Spring": _coils})
HEIGHTS = {"Receiver": ENGRAVING.height, "Spring": _coil_height, "Grip": _chequer}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, rub in RUB.items():
        bpy.data.objects[PREFIX + "_" + name]["rub"] = rub
    bpy.data.objects[PREFIX + "_Lower"]["markings"] = 1
    bpy.data.objects[PREFIX + "_Grip"]["chequer"] = 1.0
