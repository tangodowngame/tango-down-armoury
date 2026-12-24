"""The pump forend with its action bars. Origin: its rear edge, on the magazine tube's axis, so
that one move along +Y by frame.STROKE works the action."""
import math

from weapon_kit import mesh
from weapon_kit.shotgun import barrel as shotgun
from weapon_kit.shotgun.furniture import at, wrap_groove

from . import frame, shading, shield
from .frame import P, Y, Z, made, mm

REAR, FRONT = 705.0, 1003.0
TOP_ROW = 52.0
# (col, floor row, half width in mm)
STATIONS = [(705, 125, 27.4), (706, 128, 28.2), (709.5, 129, 28.6), (715, 125.4, 27.8),
            (722, 121.2, 26.9), (730, 119.6, 26.5), (836, 119.6, 26.5), (850, 122.6, 26.7),
            (868, 127.2, 27.2), (885, 130.8, 27.5), (912, 131.6, 27.6), (935, 130, 27.4),
            (965, 124.6, 27.0), (997, 124, 26.6), (1001.5, 122.6, 25.8), (1003, 119.5, 24.6)]
CORNER = mm(13.0)
EAR_COL = 716.0
CAVITY_HALF = mm(22.9)
LIP_HALF = mm(21.0)
CAVITY_FLOOR, CAVITY_FRONT = 113.8, 968.0
RIB_PITCH, RIB_FIRST = 13.39, 734.6
RIB_ENDS = (101, 104.5, 107.5, 109.5, 110, 110)
RIB_WIDTH, RIB_DEPTH = mm(2.4), mm(1.5)
WRAPS = 8
NOSE = [(958, 30), (964, TOP_ROW), (990, 68.5), (990.5, 90), (1002.5, 103.5), (1012, 103.5),
        (1012, 30)]
EYE = (976.5, 109.0)
BUTTON = (848.0, 881.0, mm(9.0))
BARS = (972.0, 557.0)
BAR_ROW, BAR_IN, BAR_T, BAR_H = 71.4, mm(12.2), mm(1.4), mm(3.0)


def _floor(col):
    return Z(at(STATIONS, col))


def _forend(bm):
    mesh.loft(bm, [mesh.rounded_rect(Y(c), mm(h), Z(r), Z(TOP_ROW), CORNER, mm(1.5), 5)
                   for c, r, h in STATIONS])
    with mesh.material(1):
        shotgun.action_bars(bm, Y(BARS[0]), Y(BARS[1]), Z(BAR_ROW), BAR_IN, BAR_T, BAR_H)
        _button(bm)


def _button(bm):
    """The mode button under the belly."""
    c0, c1, half = BUTTON
    y0, y1 = Y(c1), Y(c0)
    loop = mesh.fillet([(-half, y0), (half, y0), (half, y1), (-half, y1)], half * 0.98, 5)
    rows = []
    for inset, drop in ((0.0, -mm(4)), (0.0, mm(0.9)), (mm(0.8), mm(1.6))):
        pts = mesh.offset(loop, inset) if inset else loop
        rows.append([(x, y, _floor(frame.GRIP_COL - y / frame.px(1)) - drop) for x, y in pts])
    mesh.loft(bm, rows)


def _groove(bm, col, end_row=None):
    y0, y1 = Y(col) - RIB_WIDTH / 2, Y(col) + RIB_WIDTH / 2
    h, out = mm(at(STATIONS, col, 2)) - RIB_DEPTH, mm(34)
    top = Z(TOP_ROW) + mm(4)
    if end_row is not None:
        for x0, x1 in ((h, out), (-out, -h)):
            mesh.box(bm, (x0, y0, Z(end_row)), (x1, y1, top))
        return
    wrap_groove(bm, y0, y1, mm(at(STATIONS, col, 2)), _floor(col), CORNER, RIB_DEPTH, top)


def _forend_cuts(bm):
    floor, belt, over = Z(CAVITY_FLOOR), Z(71.0), Z(38)
    r = mm(5)
    arc = [(CAVITY_HALF - r + r * math.cos(a), floor + r + r * math.sin(a))
           for a in (-math.pi / 2 * k / 3 for k in range(4))]
    half = [(LIP_HALF, over), (LIP_HALF, belt + mm(0.8)), (CAVITY_HALF, belt)] + arc
    mesh.extrude_y(bm, half + [(-x, z) for x, z in reversed(half)], Y(CAVITY_FRONT), Y(REAR - 6))
    mesh.box(bm, (-LIP_HALF, Y(FRONT + 6), Z(66.6)), (LIP_HALF, Y(CAVITY_FRONT - 4), over))
    mesh.box(bm, (-mm(40), Y(EAR_COL), Z(70.6)), (mm(40), Y(REAR - 6), over))
    mesh.prism(bm, [P(*p) for p in NOSE], -mm(40), mm(40))
    mesh.cylinder(bm, (0, Y(FRONT + 6), frame.TUBE_Z), (0, Y(CAVITY_FRONT - 4), frame.TUBE_Z),
                  frame.TUBE_R + mm(0.6), 32)
    mesh.cylinder(bm, (0, Y(FRONT + 6), frame.TUBE_Z), (0, Y(989.5), frame.TUBE_Z), mm(14.9), 32)
    for i in range(WRAPS + len(RIB_ENDS)):
        _groove(bm, RIB_FIRST + RIB_PITCH * i, None if i < WRAPS else RIB_ENDS[i - WRAPS])
    y, z = P(*EYE)
    for x0, x1 in ((mm(17), mm(34)), (-mm(34), -mm(17))):
        mesh.cylinder(bm, (x0, y, z), (x1, y, z), mm(3.5), 14)


def build():
    assert shield.HALF < CAVITY_HALF and shield.HALF - shield.CHANNEL_DEPTH < LIP_HALF
    made("Forend", _forend, [shading.FURNITURE, shading.STEEL], 0.4,
         (0.0, Y(REAR), frame.TUBE_Z), merge=mm(0.15), sharp=35, segments=1,
         cut=_forend_cuts)
