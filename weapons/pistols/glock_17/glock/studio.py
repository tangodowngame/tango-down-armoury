import os

import bpy
from weapon_kit import studio

from .frame import Y, Z

SHOTS = {
    "studio_left": ((0, Y(650), Z(460)), (0.6, 0, 0), None, 0.24),
    "studio_right": ((0, Y(650), Z(460)), (-0.6, 0, 0), None, 0.24),
    "studio_threeq": ((0, Y(650), Z(440)), (0.30, -0.26, 0.16), 50, None),
    "studio_threeq_right": ((0, Y(650), Z(440)), (-0.30, -0.26, 0.16), 50, None),
    "studio_eye": ((0, Y(500), Z(40)), (0.03, 0.30, 0.07), 40, None),
    "studio_grip": ((0, Y(1000), Z(600)), (0.16, 0.10, -0.04), 50, None),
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
