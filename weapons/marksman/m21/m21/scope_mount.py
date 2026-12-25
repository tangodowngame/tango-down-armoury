"""The mount that hangs the telescope on the receiver's left side: a plate held by one large thumb
knob, a neck over the action, and a rail for the shared scope's rings. All of it, and the scope, is in
the scope's own collection."""
import math

from attachments.scope_3x9 import SCOPE
from weapon_kit import mesh
from weapon_kit.shapes import side_slab

from . import frame, shading
from .frame import BORE_Z, LEFT, P, SCOPE_AT, Y, made, mm, pts

RAIL_COLS, RAIL_HALF, RAIL_LOW = (1727.0, 2233.0), 9.2, 26.4
NECK_COLS = (1911.0, 2176.0)
INNER, OUTER = LEFT + mm(0.4), LEFT + mm(6.6)
KNOB_AT, KNOB_R, KNOB = P(2058, 160), mm(15.2), mm(12.0)
PLATE = [(1917, 214.5, 3), (1917, 100, 2), (1938, 84, 2), (2196, 84, 2), (2232, 104, 4), (2232, 214.5, 3)]


def _mount(bm):
    side_slab(bm, 1, pts(PLATE), INNER, OUTER, mm(1.0), steps=2)
    o, i = OUTER * 1000, INNER * 1000
    neck = [(o - 1.2, 11), (o - 1.2, 19.0), (o - 2.0, 23.0), (o - 5.0, 27.4), (o - 10.0, 30.0), (o - 14, 30.6), (-6.0, 30.6), (-6.0, RAIL_LOW), (8.0, RAIL_LOW),
            (12.4, 25.0), (i - 1.0, 21.6), (i + 1.2, 17.6), (i + 1.2, 11)]
    mesh.extrude_y(bm, [(mm(x), BORE_Z + mm(z)) for x, z in neck], Y(NECK_COLS[1]), Y(NECK_COLS[0]))
    h, top, low = RAIL_HALF, 35.0, RAIL_LOW
    sec = [(h, low + 0.8), (h, 29.6), (h - 1.3, 30.4), (h - 1.3, 31.6), (h, 32.4), (h, top - 0.6), (h - 0.6, top)]
    ring = sec + [(-x, z) for x, z in reversed(sec)] + [(-h + 0.8, low), (h - 0.8, low)]
    mesh.extrude_y(bm, [(mm(x), BORE_Z + mm(z)) for x, z in ring], Y(RAIL_COLS[1]), Y(RAIL_COLS[0]))
    for c, r in ((1948, 126), (2200, 130)):
        mesh.lathe(bm, [(-mm(1), mm(3.2)), (mm(1.0), mm(3.2)), (mm(1.4), mm(2.8)), (mm(1.4), mm(1.7)), (mm(0.5), mm(1.5)), (mm(0.2), 0.0)], (OUTER, *P(c, r)), (1, 0, 0), 12)


def _mount_cut(bm):
    """The plate's front end is thinner, to pass outside the handguard."""
    mesh.box(bm, (mm(10), Y(2260), P(0, 230)[1]), (mm(19.9), Y(2206), P(0, 98)[1]))


def _knob(bm):
    r, n = KNOB_R, KNOB
    mesh.lathe(bm, [(-mm(1.5), mm(8)), (mm(0.4), mm(8)), (mm(0.4), r - mm(0.8)), (mm(1.2), r), (n - mm(3.0), r), (n - mm(1.6), r - mm(1.2)),
                    (n - mm(0.2), mm(7.5)), (n, 0.0)], (OUTER, *KNOB_AT), (1, 0, 0), 28)


def _slot(bm):
    a, (y, z) = math.radians(18), KNOB_AT
    d, w = (math.cos(a) * mm(8.2), math.sin(a) * mm(8.2)), (-math.sin(a) * mm(1.0), math.cos(a) * mm(1.0))
    line = [(y + d[0] * i + w[0] * j, z + d[1] * i + w[1] * j) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    mesh.prism(bm, line, OUTER + KNOB - mm(2.0), OUTER + KNOB + mm(3))


def build():
    make = made.into(frame.SCOPE)
    mount = make("ScopeMount", _mount, shading.MOUNT, 0.2, SCOPE_AT, 179, sharp=32, segments=1, cut=_mount_cut)
    make("MountKnob", _knob, shading.KNOB, 0.2, (OUTER, *KNOB_AT), 179, sharp=32, segments=1, parent=mount, cut=_slot)
    SCOPE.place(frame.SCOPE, frame.PREFIX, SCOPE_AT, parent=mount)
