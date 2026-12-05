import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import mm

COLLECTION = "Sight_M68"
RISER = mm(9.8)
SADDLE_TOP = mm(136.0)
AXIS_Z = mm(152.0) + RISER
LENGTH = mm(130.0)
KEY_Y = (mm(-148.0), mm(-63.0))
FRONT_Y = (KEY_Y[0] + KEY_Y[1]) / 2 - LENGTH / 2
HOLE_Y = mm(-84.0)
BAR_UNDER = mm(117.6)
RING_T = (mm(84.0), mm(108.0))
SEGS = 24


def _body(bm):
    c = (0.0, FRONT_Y, AXIS_Z)
    ax = (0, 1, 0)
    prof = [(mm(5.0), mm(16.5)), (0, mm(16.5)), (0, mm(21.0)), (mm(1.5), mm(22.0)),
            (mm(28.0), mm(22.0)), (mm(34.0), mm(15.5)), (mm(46.0), mm(15.5)),
            (mm(48.0), mm(18.0)), (mm(82.0), mm(18.0)), (mm(84.0), mm(15.5)),
            (mm(108.0), mm(15.5)), (mm(112.0), mm(18.5)), (mm(128.5), mm(19.0)),
            (LENGTH, mm(18.0)), (LENGTH, mm(14.0)), (mm(126.0), mm(14.0))]
    mesh.lathe(bm, prof, c, ax, SEGS)
    y = FRONT_Y + mm(60.0)
    for axis in ((0, 0, 1), (-1, 0, 0)):
        mesh.lathe(bm, [(0, mm(8.5)), (mm(25.0), mm(8.5)), (mm(26.0), mm(7.5)), (mm(26.0), 0)],
                   (0.0, y, AXIS_Z), axis, 16)
    y = FRONT_Y + mm(77.0)
    a = math.radians(30.0)
    rib = [(0, mm(10.0)), (mm(19.0), mm(10.0))]
    for k in range(3):
        t = mm(20.0 + k * 3.6)
        rib += [(t, mm(11.5)), (t + mm(1.8), mm(11.0))]
    rib += [(mm(31.0), mm(11.0)), (mm(31.0), 0)]
    mesh.lathe(bm, rib, (0.0, y, AXIS_Z), (math.sin(a), 0, math.cos(a)), 16)
    with mesh.material(1):
        mesh.lathe(bm, [(0, mm(16.3)), (-mm(0.3), 0)], (0, FRONT_Y + mm(4.7), AXIS_Z),
                   (0, 1, 0), SEGS)
        mesh.lathe(bm, [(0, mm(13.8)), (mm(0.3), 0)], (0, FRONT_Y + mm(126.1), AXIS_Z),
                   (0, 1, 0), SEGS)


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


def _riser(bm):
    t0, t1 = RING_T
    y0 = max(FRONT_Y + t0 - mm(2.0), KEY_Y[0])
    y1 = min(FRONT_Y + t1 + mm(2.0), KEY_Y[1])
    foot = AXIS_Z - mm(17.0)
    sec = [(-mm(10.5), SADDLE_TOP - mm(0.5)), (mm(10.5), SADDLE_TOP - mm(0.5)),
           (mm(10.5), foot - mm(1.0)), (mm(9.0), foot + mm(1.0)), (-mm(9.0), foot + mm(1.0)),
           (-mm(10.5), foot - mm(1.0))]
    mesh.extrude_y(bm, sec, y0, y1)
    mesh.lathe(bm, [(0, mm(15.6)), (0, mm(19.0)), (t1 - t0, mm(19.0)), (t1 - t0, mm(15.6))],
               (0.0, FRONT_Y + t0, AXIS_Z), (0, 1, 0), SEGS, closed=True)
    mesh.box(bm, (-mm(23.5), FRONT_Y + t0 + mm(4.0), AXIS_Z - mm(19.0)),
             (-mm(15.0), FRONT_Y + t1 - mm(4.0), AXIS_Z - mm(9.0)))
    for y in (y0 + mm(6.0), y1 - mm(6.0)):
        z = SADDLE_TOP + mm(4.5)
        mesh.cylinder(bm, (mm(10.0), y, z), (mm(11.6), y, z), mm(2.8), 10)


def build():
    m = part("M4_M68Mount", COLLECTION, _mount, "M4_Anodised",
             origin=(0.0, (KEY_Y[0] + KEY_Y[1]) / 2, mm(121.0)))
    finish(m, mm(0.5), segments=1, angle=40)
    r = part("M4_M68Riser", COLLECTION, _riser, "M4_Anodised", parent=m,
             origin=(0.0, (KEY_Y[0] + KEY_Y[1]) / 2, SADDLE_TOP))
    finish(r, mm(0.4), segments=1, angle=40)
    k = part("M4_M68Knob", COLLECTION, _knob, "M4_Anodised", parent=m,
             origin=(0.0, HOLE_Y, BAR_UNDER))
    finish(k, mm(0.3), segments=1, angle=60)
    k.modifiers.remove(k.modifiers["Bevel"])
    s = part("M4_SightM68", COLLECTION, _body, ["M4_Anodised", "M4_Lens"], parent=m,
             origin=(0.0, FRONT_Y + LENGTH / 2, AXIS_Z))
    finish(s, mm(0.4), segments=1, angle=60)
    return m


def line_of_sight_above_bore():
    return AXIS_Z - frame.BORE_Z
