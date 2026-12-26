"""One 40x46 mm high explosive round, for any launcher that takes it.

The outline is a line drawing of the round, scaled to the 40 mm it is named for. Origin: the middle of
the base, on the axis, nose along -Y. SEAT is how far ahead of a breech face its base stands.
"""
import math

from weapon_kit import mesh, shapes

from .placing import fitted
from .shading import material

mm = mesh.mm_

SET = "Round40x46"
LENGTH, RIM_R, CASE_R, CASE = 98.0, 21.3, 20.4, 46.6
SEAT = 0.3
SEGS = 24

LINE = [(0.0, 0.0), (0.0, 20.9), (1.8, RIM_R), (1.8, 18.8), (3.4, 18.8), (5.0, CASE_R), (CASE, CASE_R), (CASE + 0.2, 20.1), (68.2, 20.1), (68.4, 19.5)]
# half an ellipse, as round as the one photographed
NOSE = [(69.0 + (LENGTH - 69.0) * math.sin(math.radians(a)), 19.9 * math.cos(math.radians(a))) for a in (0, 20, 39, 57, 74)] + [(LENGTH, 0.0)]


def _build(bm):
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in LINE + NOSE], (0, 0, 0), (0, -1, 0), SEGS)
    for f in bm.faces:
        t = -f.calc_center_median().y
        f.material_index = 2 if t > mm(68.9) else 1 if t > mm(CASE + 0.1) else 0


def place(collection, prefix, at, parent=None):
    ob = fitted(prefix + "_Round40x46", collection, _build, [material(f) for f in ("RoundCase", "RoundGreen", "RoundGold")], at, parent)
    return shapes.crease(ob, 30.0)
