"""The front sight: a folded strip with two pierced ears and the post between them."""
from weapon_kit import mesh
from weapon_kit.pistol import fuse
from weapon_kit.shapes import across, side_slab

from . import frame, shading
from .frame import TOP, P, Y, made, mm, pts

OUT, THICK, FOOT = mm(7.6), mm(1.8), TOP - mm(0.4)
EAR = ((630.5, 72.4, 0), (634, 50, 1.4), (640, 44.5, 1.0), (657, 33.5, 1.6), (667.5, 28.2, 5.0), (682, 34.5, 4.6), (683, 50, 0), (683, 72.4, 0))
HOLE, HOLE_R = (667.5, 47.5), mm(2.75)
POST = (649.0, mm(0.95))


def _ear(side):
    def build(bm):
        line = [(y, FOOT if r == 72.4 else z, k) for (_, r, _), (y, z, k) in zip(EAR, pts(EAR, OUT))]
        side_slab(bm, side, line, OUT - THICK, OUT, 0.0, segs=4)
    return build


def _strip(bm):
    """The strip's floor, and its rear end turned up between the ears."""
    x = OUT - mm(0.6)
    y0, y1 = Y(680, OUT), Y(637, OUT)
    mesh.prism(bm, [(y0, FOOT), (y0, TOP + mm(1.7)), (y1 - mm(2.1), TOP + mm(1.7)), (y1 - mm(1.7), TOP + mm(3.4)), (y1, TOP + mm(3.4)), (y1 + mm(0.4), FOOT)], -x, x)


def _post(bm):
    y, half = Y(POST[0]), POST[1]
    mesh.prism(bm, [(y - mm(3.4), TOP + mm(1)), (y - mm(1.2), frame.SIGHT_Z), (y + mm(1.2), frame.SIGHT_Z), (y + mm(2.0), TOP + mm(1))], -half, half)


def _holes(bm):
    across(bm, P(*HOLE, OUT), HOLE_R, -mm(12), mm(12), 20)


def build():
    made("FrontSight", fuse(_strip, _ear(1), _ear(-1), _post), shading.STEEL, 0.3, (0.0, *P(657, 66, OUT)), angle=50, segments=1, cut=_holes)
