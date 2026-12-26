"""The 12 gauge 2 3/4 in shell. Origin: the middle of the head's rear face, the crimp at -Y."""
import math

from .. import mesh
from ..mesh import mm_ as mm

LENGTH = mm(58.0)
HULL_R = mm(10.2)
HEAD_R = mm(10.3)
RIM_R = mm(11.2)
HEAD = mm(14.0)
SEGS = 20


def head(bm, segs=SEGS):
    mesh.lathe(bm, [(0.0, 0.0), (0.0, mm(3.0)), (mm(0.5), mm(3.2)), (0.0, mm(3.6)),
                    (0.0, RIM_R - mm(0.4)), (mm(0.4), RIM_R), (mm(1.5), RIM_R), (mm(1.9), HEAD_R),
                    (HEAD, HEAD_R), (HEAD, 0.0)], (0, 0, 0), (0, -1, 0), segs)


def hull(bm, segs=SEGS):
    """The plastic hull, with a six-point crimp dished into its front."""
    rings = mesh.lathe(bm, [(HEAD - mm(1.0), 0.0), (HEAD - mm(1.0), HULL_R * 0.8),
                            (HEAD + mm(0.1), HULL_R * 0.8), (HEAD + mm(0.1), HULL_R),
                            (LENGTH - mm(1.5), HULL_R), (LENGTH, HULL_R - mm(1.8)),
                            (LENGTH - mm(2.4), HULL_R * 0.45), (LENGTH - mm(2.6), 0.0)],
                       (0, 0, 0), (0, -1, 0), segs)
    for i, v in enumerate(rings[-2]):
        v.co.y += mm(0.5) * math.cos(6 * 2 * math.pi * i / segs)


def build(at, segs=SEGS):
    """A part builder for a shell with its head at `at`: brass in slot 0, hull in slot 1."""
    def shell(bm):
        with mesh.transformed(bm, mesh.Matrix.Translation(at)):
            head(bm, segs)
            with mesh.material(1):
                hull(bm, segs)
    return shell
