import os

import bpy

from weapon_kit import studio as ks

from .frame import P

C = lambda c, r: (0.0, *P(c, r))

SHOTS = {
    "studio_right": (C(380, 150), (-1.0, 0.0, 0.0), None, 0.52, 1800, 1100),
    "studio_left": (C(380, 150), (1.0, 0.0, 0.0), None, 0.52, 1800, 1100),
    "studio_threeq": (C(380, 150), (-0.45, -0.40, 0.25), 50, None, 1600, 1000),
    "studio_threeq_left": (C(380, 150), (0.45, 0.40, 0.25), 50, None, 1600, 1000),
    "studio_receiver": (C(300, 80), (-0.16, -0.10, 0.10), 50, None, 1600, 1000),
    "studio_grip": (C(280, 200), (-0.16, 0.06, -0.05), 50, None, 1600, 1000),
}
EXTENDED = ("studio_right", "studio_threeq")


def run(out, show_stock):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    ks.setup(sc)
    for name, (t, off, lens, ortho, w, h) in SHOTS.items():
        ks.look(sc, os.path.join(out, name + ".png"), t, off, lens=lens, ortho=ortho, w=w, h=h)
    show_stock("extended")
    for name in EXTENDED:
        t, off, lens, ortho, w, h = SHOTS[name]
        if ortho:
            ortho, t = ortho * 1.3, (t[0], t[1] + 0.07, t[2])
        ks.look(sc, os.path.join(out, name + "_extended.png"), t, off, lens=lens,
                ortho=ortho, w=w, h=h)
    show_stock("folded")
    ks.cleanup(sc)
