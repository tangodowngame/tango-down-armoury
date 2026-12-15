import os

import bpy
from mathutils import Vector

from weapon_kit import build as kit
from weapon_kit import studio

from . import frame
from .frame import Y, Z

CLOSE = {
    "AKM": [
        ("close_receiver_right", (0.0, Y(560), Z(100)), (-0.36, -0.02, 0.04), 60, None, 1600,
         1000),
        ("close_stock", (0.0, Y(200), Z(150)), (-0.40, -0.05, 0.10), 50, None, 1600, 1000),
        ("close_grip", (0.0, Y(415), Z(205)), (-0.20, 0.02, 0.02), 60, None, 1600, 1000),
        ("close_handguard", (0.0, Y(815), Z(90)), (-0.30, -0.06, 0.08), 50, None, 1600, 1000),
        ("close_magazine", (0.0, Y(640), Z(220)), (-0.30, -0.10, 0.06), 50, None, 1600, 1000),
    ],
}


def _whole(name):
    lo, hi = kit.bounds(frame.variant_collections(name))
    c = (lo + hi) / 2
    width = (hi.y - lo.y) * 1.08
    return [
        ("studio_right", tuple(c), (-1.0, 0, 0), None, width, 2000, 900),
        ("studio_left", tuple(c), (1.0, 0, 0), None, width, 2000, 900),
        ("studio_threequarter", tuple(c), Vector((-0.72, -0.60, 0.40)) * width * 1.1, 40, None,
         1800, 1000),
    ]


def run(out, show_variant, variants=("AKM", "AK74", "AKS74U")):
    sc = bpy.context.scene
    studio.setup(sc)
    for name in variants:
        show_variant(name)
        d = os.path.join(out, name.lower())
        os.makedirs(d, exist_ok=True)
        for shot, target, off, lens, ortho, w, h in _whole(name) + CLOSE.get(name, []):
            studio.look(sc, os.path.join(d, shot + ".png"), target, off, lens, ortho, w, h)
    studio.cleanup(sc)
    show_variant("AKM")
