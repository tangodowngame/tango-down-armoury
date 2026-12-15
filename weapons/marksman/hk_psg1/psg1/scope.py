from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, shading
from .frame import Y, Z, mm, px

SEGS = 24
TUBE_R = mm(13.0)
TURRET_R = mm(14.0)
EYE, OBJECTIVE = 216.0, 589.0


def _r(points, r):
    return [(p[0], p[1], r) for p in points]


def _t(col):
    return px(col - EYE)


def _scope(bm):
    lens_eye, lens_obj = mm(15.0), mm(20.5)
    profile = [(mm(5.0), lens_eye), (0.0, lens_eye), (0.0, mm(19.5)), (_t(249), mm(19.5)),
               (_t(250), mm(18.5)), (_t(289), mm(18.5)), (_t(338), TUBE_R), (_t(480), TUBE_R),
               (_t(525), mm(23.0)), (_t(OBJECTIVE), mm(23.5)), (_t(OBJECTIVE), lens_obj + mm(1)),
               (_t(OBJECTIVE) - mm(6.0), lens_obj)]
    with mesh.material(0):
        mesh.lathe(bm, profile, (0.0, Y(EYE), frame.SCOPE_Z), (0, -1, 0), SEGS)
    for f in bm.faces:
        if len(f.verts) == SEGS:
            f.material_index = 1
    y = Y(frame.TURRET_COL)
    with mesh.material(0):
        mesh.cylinder(bm, (0.0, y + mm(14.5), frame.SCOPE_Z), (0.0, y - mm(14.5), frame.SCOPE_Z),
                      mm(15.5), SEGS)
        mesh.cylinder(bm, (0.0, y, frame.SCOPE_Z + mm(10)), (0.0, y, Z(4.0)), TURRET_R, SEGS)
        reach = Z(4.0) - frame.SCOPE_Z
        mesh.cylinder(bm, (-mm(10), y, frame.SCOPE_Z), (-reach, y, frame.SCOPE_Z), TURRET_R,
                      SEGS)


def _mount(bm):
    zs = frame.SCOPE_Z
    sink = mm(1.0)
    saddle = _r([(Y(333), Z(47)), (Y(462), Z(47)), (Y(462), Z(56)), (Y(333), Z(56))], mm(2.0))
    mesh.slab(bm, saddle, -mm(12.0), mm(12.0), mm(1.0), steps=1)
    for c0, c1 in ((336.0, 350.0), (446.0, 460.0)):
        mesh.cylinder(bm, (0.0, Y(c0), zs), (0.0, Y(c1), zs), TUBE_R + mm(3.0), SEGS,
                      r_in=TUBE_R + mm(0.6))
        mesh.box(bm, (-mm(9), Y(c1) + mm(2.0), Z(47) - sink),
                 (mm(9), Y(c0) - mm(2.0), zs - TUBE_R - mm(1.5)))
    half = frame.RECEIVER_TOP_HALF + mm(2.5)
    for c0, c1 in ((352.0, 364.0), (427.0, 440.0)):
        mesh.box(bm, (-half, Y(c1), frame.RECEIVER_NECK_Z + mm(1.0)),
                 (half, Y(c0), Z(56) + sink))
    mesh.box(bm, (-mm(10), Y(429), Z(frame.RAIL_TOP_ROW) + mm(0.5)), (mm(10), Y(362), Z(52)))


def build():
    scope = part("PSG1_Scope", "Scope", _scope, [shading.ANODISED, shading.LENS])
    finish(scope, mm(0.6), angle=frame.BEVEL_ANGLE)
    mount = part("PSG1_Mount", "Scope", _mount, shading.STEEL)
    finish(mount, mm(0.6), angle=frame.BEVEL_ANGLE)
