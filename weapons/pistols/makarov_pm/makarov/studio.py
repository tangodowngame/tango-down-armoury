import os

import bpy

from weapon_kit import studio

from .frame import P, Y, Z, mm

CENTRE = (0.0, mm(-65.0), mm(-5.0))
WIDE = 0.24

WHOLE = [
    ("studio_left", CENTRE, (1.0, 0, 0), None, WIDE, 2000, 1400),
    ("studio_right", CENTRE, (-1.0, 0, 0), None, WIDE, 2000, 1400),
    ("studio_threequarter", CENTRE, (-0.30, -0.28, 0.20), 50, None, 1800, 1200),
    ("studio_threequarter_left", CENTRE, (0.30, 0.26, 0.16), 50, None, 1800, 1200),
]
CLOSE = [
    ("close_grip_right", (0.0,) + P(380, 1100), (-0.16, -0.02, 0.02), 85, None, 1600, 1200),
    ("close_star_left", (mm(14.0),) + P(330, 1150), (0.09, 0.02, 0.02), 100, None, 1400, 1000),
    ("close_serrations_left", (mm(11.0),) + P(400, 250), (0.12, 0.05, 0.05), 85, None, 1600,
     1000),
    ("close_port_right", (mm(-8.0),) + P(1000, 120), (-0.10, -0.06, 0.07), 85, None, 1600, 1000),
    ("close_muzzle", (0.0, Y(1978), Z(220)), (-0.06, -0.11, 0.04), 85, None, 1400, 1000),
    ("close_hammer", (0.0,) + P(80, 250), (-0.06, 0.10, 0.06), 85, None, 1400, 1000),
    ("close_floor_plate", (0.0,) + P(420, 1555), (-0.10, -0.06, -0.10), 85, None, 1400, 1000),
]


def run(out, shots=None):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    for name, target, offset, lens, ortho, w, h in shots or (WHOLE + CLOSE):
        studio.look(sc, os.path.join(out, name + ".png"), target, offset, lens, ortho, w, h)
    studio.cleanup(sc)
