from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm, px
from .shading import material

MAG = material("MagSteel")
HALF = mm(9.0)

FRONT = [(570, 286), (568, 305), (565, 340), (561, 380), (552, 420), (544, 450),
         (535, 480), (521, 520), (505, 560), (485, 600), (464, 640), (446, 672), (441, 683)]
REAR = [(722, 286), (722, 305), (721, 340), (718, 360), (715, 380), (708, 420),
        (702, 450), (694, 480), (683, 520), (669, 560), (654, 600), (637, 640),
        (618, 680), (598, 716), (590, 735), (582, 752)]
FLOOR = ((436, 691), (577, 762))
FLOOR_THICK = px(12)
FLOOR_HALF = mm(10.2)
RIB_SHARE = 0.36
RIB_R = mm(1.6)


def _outline():
    body = [P(c, r) for c, r in FRONT] + [P(c, r) for c, r in REAR[::-1]]
    return mesh.fillet(body, mm(1.0))


def _body(bm):
    mesh.slab(bm, _outline(), -HALF, HALF, mm(1.0), steps=2)
    (c0, r0), (c1, r1) = FLOOR
    a, b = P(c0, r0), P(c1, r1)
    nrm = (-(b[1] - a[1]), b[0] - a[0])
    ln = (nrm[0] ** 2 + nrm[1] ** 2) ** 0.5
    up = (nrm[0] / ln * FLOOR_THICK, nrm[1] / ln * FLOOR_THICK)
    if up[1] < 0:
        up = (-up[0], -up[1])
    plate = [a, b, (b[0] + up[0], b[1] + up[1]), (a[0] + up[0], a[1] + up[1])]
    mesh.slab(bm, mesh.fillet(plate, mm(1.0)), -FLOOR_HALF, FLOOR_HALF, mm(0.6), steps=1)
    fr = mesh.resample([P(c, r) for c, r in FRONT], 14)
    rr = mesh.resample([P(c, r) for c, r in REAR], 14)
    path = [(f[0] + (r[0] - f[0]) * RIB_SHARE, f[1] + (r[1] - f[1]) * RIB_SHARE)
            for f, r in zip(fr[2:-2], rr[2:-2])]
    for side in (1, -1):
        mesh.sweep(bm, [(side * (HALF - RIB_R * 0.5), y, z) for y, z in path], RIB_R, 8)


def build():
    m = part("VZ61_Mag20", "Mag_20", _body, MAG, origin=frame.MAG_CATCH)
    finish(m, mm(0.4))
    return m
