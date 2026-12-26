"""Two risers clamped to the receiver's rail, each with a bar on top that a ring of the shared scope grips."""
from attachments.scope_3x9 import SCOPE
from weapon_kit import mesh
from weapon_kit.shapes import crease

from . import frame, shading
from .frame import RAIL_TOP, SCOPE_AT, Z, made, mm

LONG = SCOPE.ring_width
OUT = 13.6
SECTION = [(OUT - 0.8, -4.75), (OUT, -4.0), (OUT, 2.8), (9.4, 7.0), (9.4, 12.2), (8.9, 12.7)]
INNER = [(-9.2, -4.75), (-9.2, -4.4), (-11.0, -3.0), (-11.0, 0.12), (11.0, 0.12), (11.0, -3.0), (9.2, -4.4), (9.2, -4.75)]


def _risers(bm):
    sec = SECTION + [(-x, v) for x, v in reversed(SECTION)] + INNER
    for side in (-1, 1):
        y = SCOPE_AT[1] + side * mm(SCOPE.ring_spacing / 2)
        a, b = y - mm(LONG / 2), y + mm(LONG / 2)
        mesh.extrude_y(bm, [(mm(x), RAIL_TOP + mm(v)) for x, v in sec], a, b)
        # the clamp's screw on the right and its ribbed nut on the left
        z = RAIL_TOP + mm(-0.6)
        mesh.lathe(bm, [(-mm(1), mm(3.0)), (mm(1.2), mm(3.0)), (mm(1.6), mm(2.6))], (-mm(OUT), y, z), (-1, 0, 0), 14)
        mesh.lathe(bm, [(-mm(1), mm(4.0)), (mm(0.8), mm(4.0)), (mm(1.2), mm(6.0)), (mm(5.0), mm(6.0)), (mm(5.8), mm(5.2)), (mm(5.8), mm(2.4)), (mm(5.0), mm(2.2)), (mm(5.0), 0.0)],
                   (mm(OUT), y, z), (1, 0, 0), 20)


def build():
    mount = crease(made.into(frame.SCOPE)("ScopeRisers", _risers, shading.STEEL, 0.2, SCOPE_AT, 179, segments=1), 32)
    SCOPE.place(frame.SCOPE, frame.PREFIX, SCOPE_AT, parent=mount)
