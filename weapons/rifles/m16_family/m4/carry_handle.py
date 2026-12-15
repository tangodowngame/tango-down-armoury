from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, mm

OUTLINE = [(1005, 296), (1962, 296), (1955, 262), (1940, 130), (1910, 95), (1265, 62),
           (1240, 66), (1110, 70), (1080, 150), (1040, 250), (1005, 282)]
WINDOW = [(1320, 150), (1850, 165), (1918, 228), (1320, 228)]


def _handle(bm):
    mesh.slab(bm, [P(c, r) for c, r in OUTLINE], -mm(9.5), mm(9.5), mm(2.0))
    mesh.slab(bm, [P(1080, 240), P(1700, 240), P(1700, 300), P(1080, 300)], -mm(15.0),
              mm(15.0), mm(1.5))


def _window(bm):
    mesh.prism(bm, [P(c, r) for c, r in WINDOW], -mm(20), mm(20))


def _knobs(bm):
    for c in (1270, 1570):
        y, z = P(c, 268)
        mesh.cylinder(bm, (mm(15), y, z), (mm(24), y, z), mm(7.0), 16)
    y, z = P(1170, 70)
    mesh.cylinder(bm, (-mm(10), y, z), (-mm(17), y, z), mm(6.5), 16)
    y, z = P(1170, 80)
    mesh.cylinder(bm, (0, y + mm(2), z), (0, y - mm(2), z), mm(4.0), 12)
    y, z = P(1170, 95)
    mesh.cylinder(bm, (-mm(9.5), y, z), (mm(9.5), y, z), mm(9.0), 20)


def build():
    h = part("M4_CarryHandle", "Sight_CarryHandle", _handle, "M4_Anodised",
             origin=(0.0, Y(1640), frame.RAIL_TOP_Z))
    finish(h, mm(0.6), segments=1, cut=_window)
    k = part("M4_CarryHandleKnobs", "Sight_CarryHandle", _knobs, "M4_Steel", parent=h)
    finish(k, mm(0.3), segments=1)
    return h
