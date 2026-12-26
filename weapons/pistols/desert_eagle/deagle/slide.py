"""The slide: a deep rear half with recessed panels between thin raised ribs, and two arms that run
forward along the barrel. It carries the bolt, the rear sight and the safety."""
import math

import bpy

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, fine_cut, fuse, sights
from weapon_kit.pistol.curve import curve

from . import barrel, frame, shading
from .creases import crease
from .frame import FACE_COL, MM, P, SLIDE_FOOT, SLIDE_HALF, Y, Z, made, mm

HALF, FOOT = SLIDE_HALF, SLIDE_FOOT
FLAT_ROW, HUMP_ROW = 32.4, 23.4
ARM_TOP, ARM_TOP_HALF, ARM_EDGE, ARM_FRONT = 81.4, 12.95, 101.0, 89.7
# the curve up from the arms to the front face: (column, row of the side's top edge, half width and row of the edge inside it)
SWEEP = ((412.0, 101.0, 12.95, 81.4), (416.4, 99.2, 13.0, 81.0), (420.4, 95.6, 13.1, 80.0), (424.2, 90.4, 13.3, 77.4), (427.6, 83.6, 13.5, 72.6), (430.4, 75.4, 13.8, 65.0),
         (432.2, 66.8, 13.3, 56.0))
# the bevel along the top in front: half width at two rows, and the slanting end of it
BEVEL = ((15.9, 72.0), (11.3, 31.0))
BEVEL_END = 517.0
HUMP_HALF = 10.6
HUMP = ((FACE_COL, 1.0), (540.0, 1.0), (543.4, 0.86), (547, 0.6), (551, 0.32), (555, 0.12), (560, -0.06))
REAR = ((625.6, 0), (625.6, 32.0), (637.0, 43.6), (650.0, 57.4), (668.4, 134.6), (668.4, 180), (760, 180), (760, 0))

# the panels between the ribs: their edges at the slide's foot, and the slope they lean at
LEAN = 0.2555
RIB, PANEL_DEEP = 2.8, 1.35
PANEL_FIRST, PANEL_LAST, PANELS = 459.6, 648.8, 14
BEVELLED = 6  # the first few stop at the bevel, the next runs out over the top
# above the safety there are no ribs, only one flat as deep as the panels
UPPER = ((622.0, 84.0), (603.0, 88.6), (582.0, 93.0), (560.0, 96.6))
PANEL_HALF = HALF - PANEL_DEEP

SAFETY_ROOM = ((549, 45.6), (560, 45.6), (575, 45.6), (590, 45.6), (606, 45.4), (615, 46.8), (623, 52), (628, 60), (629.2, 69), (626.4, 77.6), (620.4, 84.2), (612, 88), (603, 89.4),
               (588, 92.8), (574, 95.8), (560, 98.4), (552.6, 98.2), (546.4, 92.6), (543.0, 83), (541.8, 70), (542.6, 57), (545, 48.6))
SAFETY_FLOOR = 12.9

CAVITY, CAVITY_ROW = 9.7, 90.0
RAIL_ROOM, RAIL_ROW = 11.55, 127.0
HAMMER_ROOM, HAMMER_ROW, HAMMER_COL = 4.95, 87.0, 470.0
STOP_NOTCH = ((318.0, 361.0), 131.0)
ARM_HALF = 11.6
BRIDGE = (91.4, 118.0, 108.0, 129.0)
ROD_AT, ROD_R = (6.2, 119.0), 1.9

DOVETAIL = ((588.4, 38.6), (592.4, 32.0), (592.4, 20), (613.2, 20), (613.2, 32.0), (616.4, 38.6))
SIGHT_BASE = ((589.2, 38.2), (592.8, 32.0), (612.8, 32.0), (615.8, 38.2))
SIGHT = ((583.4, 31.4), (586.4, 27.8), (590, 23.6), (595, 18.4), (600, 14.0), (604.4, 10.8), (607.6, 9.5), (618.4, 9.5), (618.4, 31.4))
SIGHT_HALF, NOTCH_HALF, NOTCH_ROW = 8.2, 1.65, 17.4


def _bevelled(row):
    """Half the slide's width at a row in front, bevel and all."""
    (x0, r0), (x1, r1) = BEVEL
    return min(HALF, x1 + (row - r1) * (x0 - x1) / (r0 - r1))


def _section(col, edge, in_half, in_row, top=()):
    half = [(HALF, FOOT), (HALF, max(edge, 72.0)), (_bevelled(edge) if edge > 50 else HALF, edge), (in_half, in_row), *(top or ((8.0, in_row), (0.0, in_row)))]
    ring = half + [(-x, r) for x, r in reversed(half[:-1])]
    return [(mm(x), Y(col), Z(r)) for x, r in ring]


def _body(bm):
    rings = [_section(ARM_FRONT, ARM_EDGE, ARM_TOP_HALF, ARM_TOP)] + [_section(*s) for s in SWEEP]
    rear = (FLAT_ROW + 0.5, HALF - 0.2, FLAT_ROW)
    mesh.loft(bm, rings + [_section(FACE_COL, *rear), _section(690, *rear)])


def _hump(bm):
    rise = (FLAT_ROW - HUMP_ROW) / MM
    r = (HUMP_HALF ** 2 + rise ** 2) / (2 * rise)
    a0 = math.asin(HUMP_HALF / r)
    rings = []
    for col, k in HUMP:
        arc = [(r * math.sin(a), rise * k - r * (1 - math.cos(a)) * max(k, 0.05)) for a in (a0 - 2 * a0 * i / 10 for i in range(11))]
        ring = [(HUMP_HALF, -1.6), *arc, (-HUMP_HALF, -1.6)]
        rings.append([(mm(x), Y(col), Z(FLAT_ROW) + mm(z)) for x, z in ring])
    mesh.loft(bm, rings)


def _bevel(side):
    (x0, r0), (x1, r1) = BEVEL
    k = (x0 - x1) / (r0 - r1)

    def at(row):
        return x1 + (row - r1) * k, row

    def build(bm):
        ring = [at(16.0), at(84.0), (24.0, 84.0), (24.0, 16.0)]
        mesh.loft(bm, [[(side * mm(x), Y(c), Z(r)) for x, r in ring] for c in (405.0,)] +
                  [[(side * mm(x), Y(BEVEL_END + (r - r1) * LEAN), Z(r)) for x, r in ring]])
    return build


def _rear(bm):
    mesh.prism(bm, [P(*p) for p in REAR], -mm(25), mm(25))


def _both(shape):
    def build(bm):
        for side in (1, -1):
            shape(bm, side)
    return build


@_both
def _panels(bm, side):
    step = (PANEL_LAST - PANEL_FIRST + RIB) / PANELS
    for i in range(PANELS):
        c0 = PANEL_FIRST + step * i
        c1 = c0 + step - RIB
        rows = (FOOT + 3, 57.0 if i < BEVELLED else 20.0 if i == BEVELLED else 78.0)
        pts = [P(c + (r - FOOT) * LEAN, r) for c, r in ((c0, rows[0]), (c1, rows[0]), (c1, rows[1]), (c0, rows[1]))]
        mesh.prism(bm, pts, *sorted((side * mm(PANEL_HALF), side * mm(25))))


@_both
def _upper(bm, side):
    left = PANEL_FIRST + (PANEL_LAST - PANEL_FIRST + RIB) / PANELS * (BEVELLED + 1)
    line = [(c + (r - FOOT) * LEAN, r) for c, r in ((left, 97.4), (left, 20.0), (PANEL_LAST + 40, 20.0), (PANEL_LAST + 40, 37.0), (PANEL_LAST, 41.0), (PANEL_LAST, 80.6))]
    mesh.prism(bm, [P(*p) for p in (*line, *UPPER)], *sorted((side * mm(PANEL_HALF), side * mm(25))))


@_both
def _safety_room(bm, side):
    mesh.prism(bm, [P(*p) for p in curve([*SAFETY_ROOM, SAFETY_ROOM[0]], 0.16)[:-1]], *sorted((side * mm(SAFETY_FLOOR), side * mm(25))))


def _arms(bm):
    """The room between the arms for the barrel, and the way through for the frame's rails: all but the
    bridge that joins the arms in front."""
    c0, c1, r0, r1 = BRIDGE
    end = FACE_COL + 0.3
    mesh.prism(bm, [P(*p) for p in ((c0 - 9, 60), (end, 60), (end, 160), (c0 - 9, 160), (c0 - 9, r1), (c1, r1), (c1, r0), (c0 - 9, r0))], -mm(ARM_HALF), mm(ARM_HALF))


def _tube_room(bm):
    mesh.cylinder(bm, (0, Y(60), frame.BORE_Z), (0, Y(FACE_COL), frame.BORE_Z), mm(barrel.TUBE + 0.15), 48)


def _cavity(bm):
    mesh.box(bm, (-mm(CAVITY), Y(FACE_COL - 2), Z(160)), (mm(CAVITY), Y(640), Z(CAVITY_ROW)))


def _rail_room(bm):
    mesh.box(bm, (-mm(RAIL_ROOM), Y(FACE_COL - 2), Z(160)), (mm(RAIL_ROOM), Y(700), Z(RAIL_ROW)))


def _hammer_room(bm):
    mesh.box(bm, (-mm(HAMMER_ROOM), Y(HAMMER_COL), Z(160)), (mm(HAMMER_ROOM), Y(700), Z(HAMMER_ROW)))


def _hammer_slot(bm):
    mesh.prism(bm, [P(*p) for p in ((640, 100), (640, 54), (700, 40), (700, 100))], -mm(HAMMER_ROOM), mm(HAMMER_ROOM))


def _stop_notch(bm):
    (c0, c1), row = STOP_NOTCH
    mesh.box(bm, (mm(10), Y(c0), Z(150)), (mm(25), Y(c1), Z(row)))


def _rod_holes(bm):
    x, row = ROD_AT
    for s in (1, -1):
        mesh.cylinder(bm, (s * mm(x), Y(80), Z(row)), (s * mm(x), Y(125), Z(row)), mm(ROD_R + 0.25), 12)


def _nose_pocket(bm):
    """Room in the slide's front for the shoulder behind the barrel's block."""
    half, r0, r1 = barrel.SHOULDER
    mesh.box(bm, (-mm(half + 0.2), Y(80), Z(r1 + 0.6)), (mm(half + 0.2), Y(barrel.SHOULDER_END + 0.7), Z(r0 - 0.6)))


def _dovetail(bm):
    mesh.prism(bm, [P(*p) for p in DOVETAIL], -mm(25), mm(25))


def _bolt(bm):
    """The front of the rotating bolt, with its lugs standing out from the slide's face."""
    face = Y(frame.BREECH_COL) + mm(0.15)
    z = frame.BORE_Z
    mesh.lathe(bm, [(0.0, mm(5.9)), (mm(0.25), mm(6.8)), (mm(0.25), mm(7.6)), (mm(0.8), mm(8.15)), (Y(FACE_COL + 6) - face, mm(8.15))], (0, face, z), (0, 1, 0), 20)


def _bolt_lugs(bm):
    y0, y1 = Y(frame.BREECH_COL) + mm(1.0), Y(frame.FACE_COL - 1.6)
    for k in range(3):
        mesh.extrude_y(bm, [(mm(x), frame.BORE_Z + mm(z)) for x, z in barrel.lug(k)], y0, y1)


def _pin_hole(bm):
    mesh.cylinder(bm, (0, Y(410), frame.BORE_Z), (0, Y(frame.BREECH_COL + 4), frame.BORE_Z), mm(1.0), 8)


def _piston(bm):
    mesh.lathe(bm, [(0.0, mm(3.6)), (mm(0.6), mm(4.2)), (Y(96) - Y(78), mm(4.2))], (0, Y(78), Z(117)), (0, 1, 0), 14)


def _sight_base(bm):
    mesh.prism(bm, [P(*p) for p in SIGHT_BASE], -mm(PANEL_HALF - 0.3), mm(PANEL_HALF - 0.3))


def _sight(bm):
    mesh.prism(bm, [P(*p) for p in SIGHT], -mm(SIGHT_HALF), mm(SIGHT_HALF))


def _notch(bm):
    sights.notch(bm, Y(570), Y(640), Z(NOTCH_ROW), mm(NOTCH_HALF), Z(-10))


def _smooth(at):
    """The slide is flats that meet at slight angles: only its hump and the sweep up from the arms run smooth."""
    curved = (at.y > Y(434) and at.z > Z(FLAT_ROW - 0.2)) or (Y(411.8) < at.y < Y(432.9) and at.z > Z(101.2))
    return 38 if curved else 8


def build():
    slide = made("Slide", fuse(_body, _hump), shading.SLIDE, 0.3, angle=50, segments=1, merge=mm(0.04), first=(_bevel(1), _bevel(-1)), cut=_rear)
    for cut in (_arms, _tube_room, _cavity, _rail_room, _hammer_room, _hammer_slot, _stop_notch, _nose_pocket, _rod_holes, _dovetail, _panels, _upper, _safety_room):
        fine_cut(slide, cut)
    crease(slide, _smooth)
    attach(made("Bolt", fuse(_bolt, _bolt_lugs), shading.BOLT, 0.25, (0.0, Y(frame.BREECH_COL), frame.BORE_Z), angle=TURNED, sharp=35, segments=1, cut=_pin_hole), slide)
    attach(made("Piston", _piston, shading.BOLT, 0.2, angle=TURNED, segments=1), slide)
    attach(made("RearSight", fuse(_sight_base, _sight), shading.SIGHT, 0.25, angle=40, segments=1, cut=_notch), slide)
    return bpy.data.objects[slide.name]
