import os

from weapon_kit import studio

from .frame import R

CENTRE = (0.0, *R(-5.0, 140.0))
WIDE = 0.86

WHOLE = [
    ("studio_left", CENTRE, (1.0, 0, 0), None, WIDE, 2000, 900),
    ("studio_right", CENTRE, (-1.0, 0, 0), None, WIDE, 2000, 900),
    ("studio_threequarter", CENTRE, (0.72, -0.60, 0.40), 40, None, 1800, 1000),
    ("studio_threequarter_right", CENTRE, (-0.75, 0.55, 0.35), 40, None, 1800, 1000),
]
CLOSE = [
    ("close_magazine", (0.0, *R(180.0, 90.0)), (0.30, -0.10, -0.05), 60, None, 1600, 1000),
    ("close_magazine_right", (0.0, *R(180.0, 90.0)), (-0.30, 0.06, -0.08), 60, None, 1600,
     1000),
    ("close_grip", (0.0, *R(30.0, 110.0)), (0.28, -0.12, -0.04), 60, None, 1600, 1000),
    ("close_receiver", (0.0, *R(-60.0, 200.0)), (0.24, -0.16, 0.14), 55, None, 1600, 1000),
    ("close_butt", (0.0, *R(350.0, 130.0)), (0.26, 0.20, 0.04), 55, None, 1600, 1000),
    ("close_muzzle", (0.0, *R(-355.0, 186.0)), (0.16, -0.14, 0.06), 60, None, 1600, 1000),
    ("close_gas", (0.0, *R(-150.0, 160.0)), (0.20, -0.06, -0.08), 55, None, 1600, 1000),
]


def run(out):
    os.makedirs(out, exist_ok=True)
    import bpy
    sc = bpy.context.scene
    studio.setup(sc)
    for name, target, off, lens, ortho, w, h in WHOLE + CLOSE:
        studio.look(sc, os.path.join(out, name + ".png"), target, off, lens, ortho, w, h)
    studio.cleanup(sc)
