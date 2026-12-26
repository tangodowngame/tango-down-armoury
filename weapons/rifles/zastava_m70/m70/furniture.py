"""The wooden handguard with its three slots, its steel ends, and the ribbed plastic grip."""
from weapon_kit import mesh
from weapon_kit.ak import furniture as ak
from weapon_kit.shapes import across, crease, turned

from . import shading
from .frame import BORE_Z, P, Y, Z, made, mm, pts, wood

# column, foot row, top row, half width, foot radius, top radius in mm
LOWER = [(506.2, 125.8, 86.4, 19.0, 14, 2.5), (508, 127.0, 85.4, 20.2, 15, 3), (512, 127.0, 85.4, 20.5, 15.4, 3),
         (560, 124.2, 85.4, 20.6, 15.4, 3), (610, 121.0, 85.4, 20.4, 15.4, 3), (660, 117.6, 85.4, 20.0, 15.2, 3),
         (663.4, 116.6, 86.2, 19.2, 14.4, 2.5)]
UPPER = [(537.4, 79.0, 57.0, 17.2, 2, 15.4), (540, 79.6, 55.9, 17.9, 2, 16.2), (606, 79.6, 56.0, 17.9, 2, 16.2),
         (622, 79.6, 57.0, 17.7, 2, 15.9), (637, 79.6, 59.4, 17.3, 2, 15.2), (660, 79.6, 60.8, 16.8, 2, 14.6),
         (663, 79.0, 61.8, 16.0, 2, 13.8)]
SLOTS = [(545.0, 571.0), (588.8, 615.0), (631.4, 658.0)]
RING = [(497.4, 126.6, 86.6, 18.8, 15, 3.6), (499, 128.0, 85.2, 19.8, 16, 4), (505.4, 128.0, 85.2, 19.8, 16, 4),
        (507, 126.6, 86.6, 18.8, 15, 3.6)]
CAP = [(662.4, 116.4, 86.0, 19.0, 15, 3.6), (664, 118.4, 84.4, 20.3, 16, 4), (670, 118.2, 84.4, 20.3, 16, 4),
       (671.6, 116.6, 86.0, 19.0, 15, 3.6)]
FERRULES = ([(526, 83.0, 61.0, 13.4, 2, 12.0), (527, 83.6, 60.0, 14.4, 2, 13.0), (531.6, 83.6, 60.0, 14.4, 2, 13.0),
             (532.4, 84.0, 56.8, 17.0, 2, 15.4), (533.6, 84.4, 55.6, 18.0, 2, 16.4), (537, 84.4, 55.6, 18.0, 2, 16.4),
             (538.6, 83.4, 56.8, 17.0, 2, 15.4)],
            [(662.0, 80.0, 62.2, 15.8, 2, 13.4), (663.4, 81.0, 60.5, 17.2, 2, 15.6), (668.6, 81.0, 60.7, 17.2, 2, 15.6),
             (670, 80.0, 62.0, 15.8, 2, 13.4)])
CLAMP = [(673, 94, 0), (673, 86.0, 1.4), (681.6, 86.0, 1.4), (681.6, 94, 0)]

# front strap, back strap, half width
GRIP = [((307.2, 129.0), (254.9, 129.4), 13.4), ((307.6, 143.4), (255.5, 143.4), 13.6), ((306.6, 152.6), (255.9, 151.6), 13.7),
        ((304.1, 158.2), (255.3, 157.7), 13.6), ((297.5, 162.6), (253.1, 162.8), 13.4), ((291.9, 168.4), (249.3, 168.9), 13.4),
        ((287.8, 178.0), (243.7, 178.5), 13.7), ((282.8, 191.2), (236.2, 190.7), 14.2), ((277.2, 206.4), (229.8, 204.9), 14.6),
        ((272.7, 220.6), (226.7, 216.0), 14.8), ((270.3, 230.7), (227.1, 222.6), 14.6), ((269.7, 236.3), (230.6, 227.7), 14.2),
        ((269.0, 239.0), (236.7, 231.5), 13.0), ((265.6, 240.7), (244.3, 235.7), 10.4), ((261.0, 240.9), (251.8, 239.0), 6.5),
        ((258.4, 240.8), (255.3, 240.2), 3.0)]
MOUNT = [(271.6, 127.4, 0), (304.6, 127.4, 0), (304.6, 133.2, 1), (271.6, 133.8, 1)]


def _guard(table):
    return lambda bm: ak.guard(bm, wood(table), 4)


def _slots():
    return [sorted((Y(a), Y(b))) for a, b in SLOTS]


def _lower_cuts(bm):
    ak.notches(bm, _slots(), Z(85.4), mm(3.4), mm(3.2), up=False)


def _lower_channel(bm):
    """The barrel lies in the open top, so that the slots can be seen through."""
    mesh.box(bm, (-mm(12.6), Y(660), Z(94.5)), (mm(12.6), Y(511), Z(76)))


def _upper_cuts(bm):
    ak.notches(bm, _slots(), Z(79.6), mm(3.4), mm(3.2))


def _cap(bm):
    """The steel cap on the front of the wood, and the clamp and pin that hold it to the barrel."""
    ak.guard(bm, wood(CAP), 4)
    turned(bm, [(Y(683), mm(9.6)), (Y(682.2), mm(10.4)), (Y(667.8), mm(10.4))], BORE_Z, 20)
    mesh.slab(bm, pts(CLAMP), -mm(6.4), mm(6.4), mm(1.0), steps=1)
    across(bm, P(677.4, 90.0), mm(2.2), -mm(8.2), mm(8.2), 10, mm(0.4))


def _ferrules(bm):
    for table in FERRULES:
        ak.guard(bm, wood(table), 4)


def _grip(bm):
    ak.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in GRIP], square=3.1, count=24)


def build():
    steel, timber = shading.STEEL, shading.WOOD
    made("HandguardLower", _guard(LOWER), timber, 0.3, angle=179, sharp=42, segments=1, first=(_lower_channel,), cut=_lower_cuts)
    made("HandguardUpper", _guard(UPPER), timber, 0.3, angle=179, sharp=45, segments=1, cut=_upper_cuts)
    crease(made("HandguardRing", _guard(RING), steel, 0.2, angle=179, segments=1), 35)
    crease(made("HandguardCap", _cap, steel, 0.2, angle=179, segments=1), 35)
    crease(made("UpperFerrules", _ferrules, steel, 0.2, angle=179, segments=1), 35)
    crease(made("Grip", _grip, shading.GRIP, 0.3, angle=179, segments=1), 60)
    made("GripMount", lambda bm: mesh.slab(bm, pts(MOUNT), -mm(14.8), mm(14.8), mm(0.8), steps=1), steel, 0.3, segments=1)
