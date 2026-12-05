import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, studied
from .frame import mm
from .shape import along

UNDER = mm(3.5)
DEPTH = mm(1.3)
GAP = mm(0.2)
SCREW_DOME = mm(0.7)
SLOT_W, SLOT_DEEP = mm(0.9), mm(0.6)


def _plan(y0, half, extra):
    yc = y0 + mm(studied.TANG_SCREW_BACK)
    r = half + extra
    out = [(y0 - mm(0.5), r), (yc, r)]
    for a in (30, 55, 75):
        t = math.radians(a)
        out.append((yc + r * math.sin(t), r * math.cos(t)))
    return out


def _loft(bm, top, y0, half, extra, z_lo, z_hi):
    rings = []
    for y, w in _plan(y0, half, extra):
        z = along(top, y)
        lo, hi = z - UNDER - z_lo, z - UNDER + z_hi
        rings.append([(w, y, lo), (w, y, hi), (-w, y, hi), (-w, y, lo)])
    mesh.loft(bm, rings)


def inlet(top):
    def build(bm):
        _loft(bm, top, frame.RECEIVER_REAR_Y, mm(studied.TANG_HALF), GAP, DEPTH,
              mm(6.0))
    return build


def build(prefix, collection, stock, top, material):
    y0 = frame.RECEIVER_REAR_Y
    half = mm(studied.TANG_HALF)

    def strip(bm):
        _loft(bm, top, y0, half, 0.0, DEPTH + mm(0.3), 0.0)

    tang = part(prefix + "_StockTang", collection, strip, material, parent=stock)
    finish(tang, mm(0.2), segments=1)
    yc = y0 + mm(studied.TANG_SCREW_BACK)
    zc = along(top, yc) - UNDER
    r = mm(studied.TANG_SCREW_R)

    def head(bm):
        prof = [(0.0, r), (mm(0.4), r), (mm(0.4) + SCREW_DOME * 0.6, r * 0.75),
                (mm(0.4) + SCREW_DOME, 0.0)]
        mesh.lathe(bm, prof, (0.0, yc, zc - mm(0.4)), (0, 0, 1), 16)

    def slot(bm):
        z = zc + SCREW_DOME
        with mesh.transformed(bm, mesh.about((0, yc, z), (0, 0, 1), 30.0)):
            mesh.box(bm, (-SLOT_W / 2, yc - r - mm(1.0), z - SLOT_DEEP),
                     (SLOT_W / 2, yc + r + mm(1.0), z + mm(2.0)))

    screw = part(prefix + "_TangScrew", collection, head, material, parent=tang,
                 origin=(0.0, yc, zc))
    finish(screw, mm(0.15), segments=1, cut=slot)
    return tang
