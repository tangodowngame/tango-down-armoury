import os

import bpy

from weapon_kit import studio

from . import stock
from .frame import P, Y, Z

CENTRE = (0.0, Y(640), Z(330))
OPEN_CENTRE = (0.0, Y(1300), Z(330))

WHOLE = [
    ("studio_left", CENTRE, (1.0, 0, 0), None, 0.36, 1800, 1100),
    ("studio_right", CENTRE, (-1.0, 0, 0), None, 0.36, 1800, 1100),
    ("studio_threequarter", CENTRE, (-0.55, -0.42, 0.30), 45, None, 1800, 1100),
    ("studio_threequarter_left", CENTRE, (0.55, 0.42, 0.28), 45, None, 1800, 1100),
]
OPEN = [
    ("studio_open_left", OPEN_CENTRE, (1.0, 0, 0), None, 0.60, 2000, 900),
    ("studio_open_threequarter", OPEN_CENTRE, (-0.75, -0.40, 0.35), 40, None, 1800, 1100),
]
CLOSE = [
    ("close_grip", (0.0, *P(1130, 540)), (0.20, 0.06, 0.04), 60, None, 1400, 1000),
    ("close_knob_selector", (0.0, *P(700, 200)), (0.26, -0.02, 0.06), 60, None, 1600, 1000),
    ("close_mag_well", (0.0, *P(640, 330)), (-0.18, -0.10, -0.08), 55, None, 1400, 1000),
    ("close_muzzle", (0.0, *P(150, 170)), (-0.10, -0.14, 0.06), 60, None, 1400, 1000),
    ("close_marks", (0.0, *P(860, 250)), (0.24, 0.0, 0.03), 70, None, 1600, 1000),
    ("close_butt", (0.0, *P(100, 230)), (0.10, -0.16, 0.09), 45, None, 1400, 1000),
]


def run(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    stock.set_position("folded")
    for name, t, off, lens, ortho, w, h in WHOLE + CLOSE:
        studio.look(sc, os.path.join(out, name + ".png"), t, off, lens, ortho, w, h)
    stock.set_position("open")
    for name, t, off, lens, ortho, w, h in OPEN:
        studio.look(sc, os.path.join(out, name + ".png"), t, off, lens, ortho, w, h)
    stock.set_position("folded")
    studio.cleanup(sc)
