import math

from attachments import cco
from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import mm

COLLECTION = "Sight_M68"
SADDLE_TOP = mm(136.0)
AXIS_Z = SADDLE_TOP + cco.FOOT
KEY_Y = (mm(-148.0), mm(-63.0))
FRONT_Y = (KEY_Y[0] + KEY_Y[1]) / 2 - cco.LENGTH / 2
HOLE_Y = mm(-84.0)
BAR_UNDER = mm(117.6)


def _mount(bm):
    sec = [(-mm(4.0), mm(121.0)), (mm(4.0), mm(121.0)), (mm(7.0), mm(123.6)),
           (mm(7.0), mm(131.0)), (mm(12.0), mm(131.0)), (mm(12.0), mm(136.0)),
           (-mm(12.0), mm(136.0)), (-mm(12.0), mm(131.0)), (-mm(7.0), mm(131.0)),
           (-mm(7.0), mm(123.6))]
    mesh.extrude_y(bm, sec, KEY_Y[0], KEY_Y[1])


def _knob(bm):
    mesh.cylinder(bm, (0, HOLE_Y, mm(122.0)), (0, HOLE_Y, BAR_UNDER - mm(2.0)), mm(2.8), 10)
    n = 20

    def ring(z, r, knurl=False):
        return [(r * (0.95 if knurl and i % 2 else 1.0) * math.cos(2 * math.pi * i / n),
                 HOLE_Y + r * (0.95 if knurl and i % 2 else 1.0) * math.sin(2 * math.pi * i / n),
                 z) for i in range(n)]
    top = BAR_UNDER - mm(1.0)
    mesh.loft(bm, [ring(top, mm(6.0)), ring(top - mm(0.8), mm(8.0), True),
                   ring(top - mm(6.5), mm(8.0), True), ring(top - mm(7.5), mm(6.5))])


def build():
    m = part("M4_M68Mount", COLLECTION, _mount, "M4_Anodised",
             origin=(0.0, (KEY_Y[0] + KEY_Y[1]) / 2, mm(121.0)))
    finish(m, mm(0.5), segments=1, angle=40)
    k = part("M4_M68Knob", COLLECTION, _knob, "M4_Anodised", parent=m,
             origin=(0.0, HOLE_Y, BAR_UNDER))
    finish(k, mm(0.3), segments=1, angle=60)
    k.modifiers.remove(k.modifiers["Bevel"])
    cco.place(COLLECTION, "M4", (0.0, FRONT_Y, AXIS_Z), parent=m)
    return m


def line_of_sight_above_bore():
    return AXIS_Z - frame.BORE_Z
