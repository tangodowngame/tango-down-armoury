from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import P, Y, Z, mm

HOUSING = [(258, 108), (452, 108), (452, 161), (384, 162), (372, 150), (335, 139), (258, 139)]
GRIP = [(326, 138, 2), (351, 139, 2), (352, 158, 3), (382, 161, 3), (380, 168, 4),
        (374, 180, 8), (367, 195, 10), (361, 208, 10), (355, 222, 8), (348, 232, 6),
        (346, 247, 2), (292, 245, 2), (293, 230, 6), (300, 214, 10), (307, 198, 10),
        (317, 186, 8), (330, 174, 6), (339, 165, 4), (336, 154, 4), (329, 145, 3)]
GRIP_HALF = mm(17.0)
SHELF = [(258, 234, 8), (357, 244, 10), (361, 260, 8), (316, 270, 14), (260, 253, 8)]
SHELF_HALF = mm(27.0)
TRIGGER_PIVOT = (392.0, 162.0)
TRIGGER = [(388, 160), (398, 160), (404, 174), (408, 189), (402, 191), (396, 178), (389, 166)]
GUARD = [(380, 160), (380, 184), (392, 196), (425, 197), (440, 190), (446, 172), (447, 160)]
PADDLE = [(453, 133), (466, 133), (467, 162), (456, 163)]
SELECTOR_AT = (392.0, 128.0)


def _r(points, r):
    return [(p[0], p[1], r) for p in points]


def _px(pts):
    return [(*P(c, r), mm(k)) for c, r, k in pts]


def _housing(bm):
    mesh.slab(bm, _r([P(c, r) for c, r in HOUSING], mm(2.0)), -frame.HOUSING_HALF,
              frame.HOUSING_HALF, mm(2.0), steps=2)
    for col in (285.0, 311.0):
        y, z = P(col, 131)
        mesh.cylinder(bm, (-frame.HOUSING_HALF - mm(1.2), y, z),
                      (frame.HOUSING_HALF + mm(1.2), y, z), mm(3.5), 12)


def _grip(bm):
    mesh.slab(bm, _px(GRIP), -GRIP_HALF, GRIP_HALF, mm(4.0), steps=3)


def _shelf(bm):
    mesh.slab(bm, _px(SHELF), -SHELF_HALF, SHELF_HALF, mm(4.0), steps=2)
    mesh.cylinder(bm, (0.0, Y(318), Z(240)), (0.0, Y(318), Z(229)), mm(7.0), 12)


def _trigger(bm):
    mesh.slab(bm, _r([P(c, r) for c, r in TRIGGER], mm(1.0)), -mm(3.0), mm(3.0),
              mm(1.0), steps=1)


def _guard(bm):
    mesh.sweep(bm, [(0.0, *P(c, r)) for c, r in GUARD], mm(2.5), 8)


def _paddle(bm):
    mesh.slab(bm, _r([P(c, r) for c, r in PADDLE], mm(1.5)), -mm(10.0), mm(10.0),
              mm(1.0), steps=1)


def _selector(bm):
    y, z = P(*SELECTOR_AT)
    x = frame.HOUSING_HALF
    mesh.cylinder(bm, (x - mm(1), y, z), (x + mm(3), y, z), mm(5.0), 16)
    lever = mesh.strip([(y, z), P(SELECTOR_AT[0] - 20, SELECTOR_AT[1] - 9)], mm(5.0))
    mesh.slab(bm, lever, x + mm(1.5), x + mm(4.0), mm(0.6), steps=1)


def _finish(name, build, material, width, origin=(0.0, 0.0, 0.0)):
    finish(part(name, "Base", build, material, origin=origin), width, angle=frame.BEVEL_ANGLE)


def build():
    _finish("PSG1_TriggerHousing", _housing, shading.STEEL, mm(0.8))
    _finish("PSG1_Grip", _grip, shading.WALNUT, mm(1.0))
    _finish("PSG1_PalmShelf", _shelf, shading.FURNITURE, mm(1.0))
    _finish("PSG1_Trigger", _trigger, shading.STEEL, mm(0.4), (0.0, *P(*TRIGGER_PIVOT)))
    _finish("PSG1_TriggerGuard", _guard, shading.STEEL, mm(0.3))
    _finish("PSG1_MagRelease", _paddle, shading.STEEL, mm(0.4), (0.0, *P(459.0, 133.0)))
    _finish("PSG1_Selector", _selector, shading.STEEL, mm(0.3),
            (frame.HOUSING_HALF, *P(*SELECTOR_AT)))
