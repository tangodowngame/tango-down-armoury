import os

import bpy
from weapon_kit import studio

from .frame import Y, Z

SHOTS = {
    "studio_right": ((0, Y(1220), Z(240)), (-1.2, 0, 0), None, 1.02),
    "studio_left": ((0, Y(1220), Z(240)), (1.2, 0, 0), None, 1.02),
    "studio_threeq": ((0, Y(1220), Z(170)), (-0.80, -0.55, 0.38), 50, None),
    "studio_threeq_left": ((0, Y(1220), Z(170)), (0.80, -0.55, 0.38), 50, None),
    "studio_forend": ((0, Y(1740), Z(110)), (-0.20, -0.08, -0.06), 50, None),
    "studio_receiver": ((0, Y(1080), Z(110)), (-0.26, -0.05, 0.08), 50, None),
    "studio_eye": ((0, Y(2398), Z(14)), (0.0, Y(700) - Y(2398), Z(16.5) + 0.012 - Z(14)), 40,
                   None),
}


def run(out, shots=None):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    paths = []
    for name, (target, offset, lens, ortho) in (shots or SHOTS).items():
        paths.append(studio.look(sc, os.path.join(out, name + ".png"), target, offset,
                                 lens=lens, ortho=ortho))
    studio.cleanup(sc)
    return paths
