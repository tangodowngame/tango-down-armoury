import bpy

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

TRIGGER_PIN = (1360, 640)
SELECTOR = (1200, 592)
TRIGGER = [(1350, 660), (1372, 700), (1376, 750), (1360, 800), (1330, 832)]


def _trigger(bm):
    mesh.slab(bm, mesh.strip([P(c, r) for c, r in TRIGGER], [mm(5.0), mm(5.0), mm(4.5),
                                                             mm(4.0), mm(3.5)]),
              -mm(3.0), mm(3.0), mm(1.2))


def _selector(bm):
    y, z = P(*SELECTOR)
    x0 = frame.LOWER_HALF
    mesh.cylinder(bm, (-x0 - mm(1.0), y, z), (x0 + mm(1.5), y, z), mm(4.0), 16)
    with mesh.transformed(bm, mesh.about((0, y, z), (1, 0, 0), 0.0)):
        mesh.slab(bm, mesh.strip([(y, z), (y - mm(17.0), z + mm(1.0))], mm(5.5)),
                  x0 + mm(1.0), x0 + mm(3.2), mm(0.9))


def build():
    lower = bpy.data.objects["M4_Lower"]
    t = part("M4_Trigger", "Base", _trigger, "M4_Steel",
             origin=(0.0, Y(TRIGGER_PIN[0]), Z(TRIGGER_PIN[1])), parent=lower)
    finish(t, mm(0.4), segments=1)
    s = part("M4_Selector", "Base", _selector, "M4_Steel",
             origin=(0.0, Y(SELECTOR[0]), Z(SELECTOR[1])), parent=lower)
    finish(s, mm(0.4), segments=1)
    return t, s
