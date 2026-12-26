"""The carry handle, and the rear sight behind it."""
from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import side_slab

from . import frame, shading
from .frame import HANDLE, P, Y, Z, made, mm, pts

OUTLINE = pts((482, 13.2, 0.6), (482, 19.4, 0.8), (490.6, 50.6), (510.4, 50.6), (516, 30), (655, 30), (663, 37.4), (705.4, 37.4, 0.8),
              (707.4, 29, 1.5), (700, 13.2, 4))
# the window's edge in the middle and out at the sides, where its top is cut away
INNER = ((510.4, 60, 0), (506.6, 27.2, 9), (663.2, 27.2, 11), (663.2, 60, 0))
OUTER = ((510.8, 60, 0), (506.0, 20.4, 13), (664.4, 20.4, 15), (663.6, 60, 0))
INNER_X = mm(9.2)
LEDGE_X, LEDGE = mm(9.4), 16.8
TROUGH_X, TROUGH = mm(2.9), 16.6
TUNNEL = (29.0, 40.4)

SIGHT = pts((706.2, 37.4, 0.8), (714.2, 37.4), (715.4, 29.8, 1), (717, 28.4, 1), (726, 28.4, 2), (740, 49.6, 0.8), (740, 52.4), (706.2, 52.4))
APERTURE = (720.5, 34.4)
KNOB = (721.8, 42.6)


def _handle(bm):
    mesh.slab(bm, OUTLINE, -HANDLE, HANDLE, mm(0.8), steps=1, segs=4)


def _window(bm):
    a, b = (mesh.fillet(pts(*line), 0.0, 5) for line in (INNER, OUTER))
    assert len(a) == len(b)
    out = mm(20)
    mesh.loft(bm, [[(x, *p) for p in line] for x, line in ((-out, b), (-HANDLE + mm(1.0), b), (-INNER_X, a), (INNER_X, a), (HANDLE - mm(1.0), b), (out, b))])


def _tunnel(bm, half=mm(5.0)):
    """The way through both feet of the handle, so that the sights can be used with it on."""
    top, bottom = (Z(r) for r in TUNNEL)
    line = mesh.fillet([(-half, bottom, mm(1)), (half, bottom, mm(1)), (half, top, mm(4)), (-half, top, mm(4))], 0.0, 4)
    mesh.loft(bm, [[(x, Y(c), z) for x, z in line] for c in (470, 720)])


def _mount_cuts(bm):
    _tunnel(bm, mm(6.4))


def _handle_cuts(bm):
    """The ledge along either side of the top, and the trough down its middle."""
    _tunnel(bm)
    for side in (1, -1):
        x0, x1 = sorted((side * LEDGE_X, side * mm(30)))
        mesh.box(bm, (x0, Y(470), Z(LEDGE)), (x1, Y(715), Z(5)))
    mesh.box(bm, (-TROUGH_X, Y(470), Z(TROUGH)), (TROUGH_X, Y(715), Z(5)))


def _mount(bm):
    """What holds the handle down: a clamp under its front foot and a dark block under its rear."""
    mesh.slab(bm, pts((490.6, 46.6, 0.5), (510.8, 46.6, 0.5), (510.8, 52.6), (490.6, 52.6)), -mm(15.4), mm(15.4), mm(0.6), steps=1)
    mesh.slab(bm, pts((663.6, 35), (700.4, 35), (700.4, 53), (663.6, 53, 0.5)), -mm(11.0), mm(11.0), mm(0.6), steps=1)
    mesh.slab(bm, pts((699, 39, 0.6), (704.4, 39, 0.6), (704.4, 49.4, 0.6), (699, 49.4, 0.6)), -mm(12.6), mm(12.6), mm(0.6), steps=1)
    y, z = P(665, 43.4)
    mesh.lathe(bm, [(0, mm(1.6)), (mm(4.6), mm(1.6)), (mm(5.2), mm(1.0)), (mm(5.2), 0)], (0, y, z), (0, -1, 0), 12)


def _sight(bm):
    mesh.slab(bm, SIGHT, -mm(12.4), mm(12.4), mm(0.8), steps=1, segs=3)
    mesh.slab(bm, pts((705, 48.4, 0.5), (740.4, 48.4, 0.5), (740.4, 53), (705, 53)), -mm(14.2), mm(14.2), mm(0.5), steps=1)


def _sight_cuts(bm):
    mesh.box(bm, (-mm(6.8), Y(700), Z(42.6)), (mm(6.8), Y(745), Z(20)))


def _aperture(bm):
    """The leaf between the ears, with a peep hole in the raised arm and one in the arm lying flat."""
    c, r = APERTURE
    mesh.slab(bm, [(mm(5.6), Z(44), 0), (mm(5.6), Z(33.6), mm(3.0)), (mm(3.6), Z(30.4), mm(3.0)), (-mm(3.6), Z(30.4), mm(3.0)),
                   (-mm(5.6), Z(33.6), mm(3.0)), (-mm(5.6), Z(44), 0)], Y(c) - mm(1.1), Y(c) + mm(1.1), mm(0.3), steps=1, segs=3)
    for v in bm.verts:
        v.co.x, v.co.y = v.co.y, v.co.x
    mesh.slab(bm, pts((721, 40.4), (731, 40.4, 0.6), (731, 43), (721, 43)), -mm(5.0), mm(5.0), mm(0.3), steps=1)


def _aperture_cuts(bm):
    c, r = APERTURE
    y, z = Y(c), Z(r)
    mesh.lathe(bm, [(-mm(6), mm(1.1)), (mm(0.4), mm(1.1)), (mm(1.2), mm(2.2)), (mm(6), mm(2.2))], (0, y, z), (0, 1, 0), 14)


def _knobs(bm):
    y, z = P(*KNOB)
    for side, r in ((1, mm(5.0)), (-1, mm(6.2))):
        mesh.lathe(bm, [(-mm(1), r), (mm(2.0), r), (mm(2.6), r - mm(0.6)), (mm(2.6), 0)], (side * mm(12.4), y, z), (side, 0, 0), 20)
    mesh.lathe(bm, [(0, mm(2.6)), (mm(1.0), mm(2.6)), (mm(1.4), mm(2.1)), (mm(1.4), 0)], (mm(15.0), y, z), (1, 0, 0), 12)


def _knob_cuts(bm):
    y, z = P(*KNOB)
    mesh.box(bm, (-mm(20), y - mm(8), z - mm(0.7)), (-mm(13.8), y + mm(8), z + mm(0.7)))
    for s in (1, -1):
        mesh.cylinder(bm, (-mm(20), y, z + s * mm(3.4)), (-mm(13.6), y, z + s * mm(3.4)), mm(0.7), 8)
    mesh.box(bm, (mm(15.8), y - mm(4), z - mm(0.45)), (mm(20), y + mm(4), z + mm(0.45)))


def build():
    steel = shading.RECEIVER
    made("CarryHandle", _handle, shading.ALLOY, 0.35, segments=1, first=(_window,), cut=_handle_cuts)
    made("HandleMount", _mount, shading.PHOSPHATE, 0.25, segments=1, cut=_mount_cuts)
    made("RearSight", _sight, steel, 0.3, segments=1, cut=_sight_cuts)
    made("SightLeaf", _aperture, shading.PHOSPHATE, 0.1, (0.0, *P(721, 41.6)), segments=1, cut=_aperture_cuts)
    made("SightKnobs", _knobs, shading.STEEL, 0.1, angle=TURNED, sharp=34, segments=1, cut=_knob_cuts)
