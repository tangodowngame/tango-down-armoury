import os

import bpy
from weapon_kit import studio

from .frame import Y, Z

SHOTS = {
    "studio_left": ((0, Y(633), Z(330)), (1.2, 0, 0), None, 0.56),
    "studio_right": ((0, Y(633), Z(330)), (-1.2, 0, 0), None, 0.56),
    "studio_threeq": ((0, Y(633), Z(330)), (0.55, -0.48, 0.30), 50, None),
    "studio_threeq_right": ((0, Y(633), Z(330)), (-0.55, -0.48, 0.30), 50, None),
    "studio_mag_top": ((0, Y(560), Z(240)), (0.12, 0.10, 0.40), 50, None),
    "studio_eye": ((0, Y(400), Z(110)), (0.02, 0.42, 0.07), 40, None),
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
