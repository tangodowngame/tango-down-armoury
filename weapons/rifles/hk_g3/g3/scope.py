"""The claw mount and the shared 4x24 scope on it.

Two yokes hook into the receiver's claw dents and carry a bar high enough to leave the iron sights
in view beneath it. The scope's axis stands 87.5 mm above the bore, the figure in the Z24's
manual."""
from attachments import scope
from weapon_kit import mesh

from . import frame, shading
from .frame import Y, Z, made, mm

COLLECTION = frame.SCOPE
AXIS_Z = frame.BORE_Z + mm(87.5)
CROWN = frame.BORE_Z + mm(36.6)
YOKES = (Y(1217.5), Y(1354.5))
YOKE = mm(7.4)
BAR = (Y(1190), Y(1373))
BAR_TOP = AXIS_Z - scope.FOOT
ARCH = CROWN + mm(18.6)
# (x, z) in mm from the crown: the outside of a yoke's leg, then its inside, from the claw up
OUTSIDE = [(11.5, -13.8), (16.4, -13.8), (17.4, -12.8), (17.4, 12.0), (15.6, 17.0), (10.5, 22.0)]
INSIDE = [(11.5, -8.8), (13.4, -7.8), (13.4, 10.5), (11.8, 14.6), (8.0, 18.6)]
LEVER_Z = CROWN + mm(4.0)


def _yoke(bm, y):
    right = [(mm(x), CROWN + mm(z)) for x, z in INSIDE[::-1] + OUTSIDE]
    mesh.extrude_y(bm, right + [(-x, z) for x, z in reversed(right)], y - YOKE, y + YOKE)


def _bar(bm):
    y0, y1 = BAR
    a, b = YOKES
    low = ARCH + mm(4.2)
    line = [(y0, BAR_TOP, mm(1.0)), (y0, low + mm(1.0), mm(2.0)), (y0 + mm(5), ARCH, mm(1.5)),
            (a + YOKE + mm(1), ARCH, mm(1.5)), (a + YOKE + mm(6), low, mm(3)),
            (b - YOKE - mm(6), low, mm(3)), (b - YOKE - mm(1), ARCH, mm(1.5)),
            (y1 - mm(1), ARCH, mm(1.0)), (y1, ARCH + mm(1), mm(1.0)), (y1, BAR_TOP, mm(1.0))]
    mesh.slab(bm, line, -scope.FOOT_HALF, scope.FOOT_HALF, mm(0.5), steps=1)


def _lever(bm, y):
    """On the left of a yoke: a pivot and a flat lever lying back along the gun."""
    face, z = mm(17.0), LEVER_Z
    mesh.lathe(bm, [(0, mm(5.6)), (mm(1.6), mm(5.6)), (mm(1.6), mm(4.0)), (mm(5.2), mm(4.0)),
                    (mm(5.8), mm(3.4)), (mm(5.8), 0)], (face, y, z), (1, 0, 0), 18)
    arm = [(y - mm(5.2), z - mm(4.6), mm(4.4)), (y + mm(5), z - mm(4.6), mm(4)),
           (y + mm(27), z - mm(8.0), mm(2.4)), (y + mm(28), z - mm(3.0), mm(2.4)),
           (y + mm(5), z + mm(4.6), mm(6)), (y - mm(5.2), z + mm(4.6), mm(4.4))]
    mesh.slab(bm, arm, face + mm(1.4), face + mm(4.4), mm(0.6), steps=1)


def _screw(bm, y):
    mesh.lathe(bm, [(0, mm(4.6)), (mm(2.6), mm(4.6)), (mm(3.2), mm(4.0)), (mm(3.2), 0)],
               (-mm(17.0), y, LEVER_Z), (-1, 0, 0), 18)


def _mount(bm):
    _bar(bm)
    for y in YOKES:
        _yoke(bm, y)
        _lever(bm, y)
        _screw(bm, y)


def _mount_cuts(bm):
    for y in YOKES:
        mesh.box(bm, (-mm(21), y - mm(6), LEVER_Z - mm(0.7)),
                 (-mm(19.0), y + mm(6), LEVER_Z + mm(0.7)))


def build():
    made.into(COLLECTION)("ScopeMount", _mount, shading.STEEL, 0.4, segments=1, cut=_mount_cuts)
    middle = sum(YOKES) / 2
    scope.place(COLLECTION, "G3A3", (0.0, middle - scope.MIDDLE, AXIS_Z))
