"""Finishes: black enamelled steel, the suppressor's gloss blueing and its chequered sleeve, and the
pebbled plastic of handguard and grip."""
import math

from .. import markings, shading
from ..mesh import mm_ as mm

FINISHES = {
    "Steel": dict(shading.FINISHES["Steel"], base=(0.0150, 0.0156, 0.0172), rough=(0.40, 0.54), wear=0.7),
    "Gloss": dict(shading.FINISHES["Blued"], base=(0.0135, 0.0140, 0.0160), rough=(0.26, 0.38), metal=0.25, wear=0.6,
                  wear_col=(0.17, 0.165, 0.16)),
    "Chequer": dict(shading.FINISHES["Blued"], base=(0.0300, 0.0305, 0.0315), rough=(0.60, 0.74), metal=0.1, wear=0.7,
                    wear_col=(0.13, 0.13, 0.13), micro=None),
    "Pebble": dict(base=(0.0375, 0.0338, 0.0308), rough=(0.66, 0.80), metal=0.0, wear_col=(0.082, 0.073, 0.066),
                   wear_rough=0.55, wear=0.5, grime=0.7, peel=0.1),
    "Bright": dict(shading.FINISHES["Steel"], base=(0.20, 0.20, 0.195), rough=(0.34, 0.46), metal=0.8, wear=0.4),
}
PITCH = mm(1.9)
RUB = {"Receiver": 0.55, "TopCover": 0.55, "CoverButton": 0.9, "TailLug": 0.6, "BoltCarrier": 0.7, "CockingHandle": 1.0,
       "Safety": 1.0, "SafetyAxle": 0.8, "Trigger": 0.9, "TriggerGuard": 0.8, "CatchHousing": 0.8, "FireSelector": 0.8, "MagCatch": 1.0,
       "Handguard": 0.7, "Collar": 0.8, "SlingEye": 0.8, "Suppressor": 0.7, "FrontSight": 0.9, "RearSight": 0.8,
       "RearSightLeaf": 0.8, "RearSightSlider": 1.0}


def _knurl(g, co):
    """The sleeve's origin is on the bore, so its chequering winds round Y."""
    at = markings.xyz(g, co)
    angle = g.math("ARCTAN2", at["X"], at["Z"])
    count = round(2 * math.pi * mm(18.8) / PITCH)
    return shading.knurl(g, angle, at["Y"], count / 2, PITCH * 2)


def chequer(g, co, m, col, rough, wear):
    low = g.ramp(_knurl(g, co), 0.10, -0.45)
    col = g.mixc(g.math("MULTIPLY", low, 0.60), col, (0.0095, 0.0095, 0.0100))
    # rubbed paler along the top of the pattern, in some places more than others
    worn = g.math("MULTIPLY", g.ramp(_knurl(g, co), 0.35, 0.95),
                  g.ramp(g.noise(shading._stretched(g, co, (1.0, 0.35, 1.0)), 38.0, detail=4.0), 0.50, 0.72))
    col = g.mixc(g.math("MULTIPLY", worn, 0.45), col, (0.090, 0.090, 0.090))
    return col, rough, wear, None


def chequer_height(g, co):
    return g.math("MULTIPLY", _knurl(g, co), 0.42)


def _pebbles(g, co):
    return g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 880.0, "Randomness": 0.95},
                  feature="SMOOTH_F1").outputs["Distance"]


def pebble(g, co, m, col, rough, wear):
    pits = g.ramp(_pebbles(g, co), 0.42, 0.78)
    col = g.mixc(g.math("MULTIPLY", pits, 0.55), col, (0.0150, 0.0135, 0.0125))
    return col, rough, wear, None


def pebble_height(g, co):
    return g.math("MULTIPLY", _pebbles(g, co), -0.85)


EXTRAS = {"Chequer": chequer, "Pebble": pebble}
HEIGHTS = {"Chequer": chequer_height, "Pebble": pebble_height}
