"""The slide: a rounded polymer shell over its rear two thirds, and a plainer, narrower front."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, fine_cut, fuse, sights

from . import frame, shading
from .action import stud
from .frame import BORE_Z, BREECH_COL, FRONT_HALF, PARTING, RELIEF, SHELL_HALF, P, Y, Z, made, mm, outline
from .receiver import _crease

S = SHELL_HALF
FOOT = 69.0
TOP, FRONT_TOP, SHOULDER = 18.0, 22.0, 40.0
ROUND = 8.2  # how much narrower the shell's flat top is than its sides
# the shell's outline: (column, row, inner column, inner row, half width, drop)
SHELL_TOP = tuple((c, TOP, c + 1.5 * i, SHOULDER, S, ROUND) for i, c in enumerate((56, 110, 165, 220, 275)))
SHELL = ((334.6, TOP, 353.0, SHOULDER, S, ROUND), (354.6, 45, S, 0.35, 0.35), (353.6, 55, S, 0.35, 0.35), (351.6, 64, S, 0.35, 0.35), (350.2, FOOT, S, 0.3, 0.3),
         (270, FOOT, S, 0.3, 0.3), (170, FOOT, S, 0.3, 0.3), (90, FOOT, S, 0.3, 0.3), (12.6, FOOT, 25.4, 68.3, S, 4.8),
         (14.2, 60, 26.6, 60.6, S, 4.9), (16.8, 50, 28.4, 52.8, S, 5.1), (20, 40, 31, 46.6, S, 5.6), (23.4, 31.2, 34.4, 43, S, 6.4), (27, 25.2, 38.4, 41.3, S, 7.2),
         (31.4, 21.2, 43, 40.5, S, 7.8), (38, 18.7, 48, 40.1, S, 8.1))

# the front's half section: (half width in mm, row, column it ends at)
NOSE = ((6.4, FRONT_TOP, 490.6), (8.7, 27, 492.2), (13.5, 37.6, 493.5), (FRONT_HALF, 39.6, 493.7), (FRONT_HALF, 52, 493.9), (FRONT_HALF, FOOT, 493.0))
NOSE_BACK = 300

PORT = ((216, 5), (216, 41.4), (223.6, 48), (300.6, 48), (306, 42.8), (306.6, 37.6), (312.6, 30), (316.6, 18), (317.4, 5))
PORT_LEFT = 1.4
# the grip pad's room in the shell, and the pad in it: (column, row, corner radius in mm)
PAD_ROOM = ((29.6, 80, 0), (31.4, 56, 4), (34.6, 34, 5), (41, 24.4, 3.6), (140, 24.4, 8), (156, 32, 9), (166, 45.4, 7), (160.6, 80, 0))
PAD = ((30.6, 68.4, 0.4), (32.1, 56, 4), (35.4, 34.4, 5), (41.8, 25.4, 3), (139.4, 25.6, 7.6), (155, 33, 8.6), (164.6, 46, 6.6), (159.6, 68.4, 0.4))
PAD_FLOOR, PAD_OUT = 11.9, 13.7
PAD_PIN = P(131.6, 36.4)

BARREL_ROOM = mm(7.1)
CHAMBER_END = 432.0
MAG_ROOM = (84.0, 326.0, 51.0, mm(10.7))
SLOT_HALF, SLOT_ROW = mm(8.7), 65.2
MUZZLE_R = mm(5.75)

REAR_SIGHT = ((37.6, 18.6), (43.2, 13.4), (43, 8.4), (52, 9), (63, 9.9), (72, 11.4), (79, 13.7), (85, 17), (85, 20), (72.4, 24), (49, 24), (45, 20))
REAR_SIGHT_HALF = (6.6, 5.9)
NOTCH_HALF, NOTCH_ROW = mm(1.75), 14.2
SIGHT_HOLE = (P(60.2, 16.4), mm(1.75))
FRONT_SIGHT = ((446.5, 22.3, 0), (461, 16, 3), (474.6, 10.4, 3), (480, 8.7, 2.0), (485.8, 10.6, 2.0), (489.4, 16.4, 1.5), (489.8, 25, 0), (446.5, 25, 0))
FRONT_SIGHT_HALF = mm(1.6)


def _shell(bm):
    RELIEF.both(bm, [RELIEF.edge([*SHELL_TOP, *SHELL], 5)])


def _nose(bm):
    ring = [(x, r, c) for x, r, c in NOSE] + [(-x, r, c) for x, r, c in reversed(NOSE)]
    lip = 0.45
    rings = [[(mm(x), Y(NOSE_BACK), Z(r)) for x, r, _ in ring]]
    for along, inward in ((1.1, 0.0), (0.3, 0.13), (0.0, lip)):
        rings.append([(mm(x - math.copysign(inward, x)), Y(c - along), Z(r + (inward / 0.43 if r < 30 else 0))) for x, r, c in ring])
    mesh.loft(bm, rings)


def _port(bm):
    mesh.prism(bm, [P(*p) for p in PORT], -mm(24), -mm(PORT_LEFT))


def _barrel_room(bm):
    """Room for the chamber and barrel, closed again behind the muzzle."""
    r = BARREL_ROOM
    arch = [(r * math.cos(math.pi * k / 12), BORE_Z + r * math.sin(math.pi * k / 12)) for k in range(13)]
    mesh.extrude_y(bm, [(r, Z(82))] + arch + [(-r, Z(82))], Y(CHAMBER_END), Y(BREECH_COL - 9))


def _mag_room(bm):
    c0, c1, row, half = MAG_ROOM
    mesh.box(bm, (-half, Y(c1), Z(82)), (half, Y(c0), Z(row)))


def _slot(bm):
    """The open underside that rides on the frame's rib."""
    mesh.box(bm, (-SLOT_HALF, Y(520), Z(82)), (SLOT_HALF, Y(-20), Z(SLOT_ROW)))


def _muzzle(bm):
    y = Y(493.9)
    mesh.lathe(bm, [(-mm(2), MUZZLE_R + mm(2.4)), (mm(0.4), MUZZLE_R), (Y(420) - y, MUZZLE_R)], (0, y, BORE_Z), (0, 1, 0), 28)


def _rear_slot(bm):
    """The dark notch in the rear end, over the frame's rib."""
    mesh.box(bm, (-mm(3.9), Y(30), Z(67)), (mm(3.9), Y(0), Z(57)))


def _pad_rooms(bm):
    for s in (1, -1):
        mesh.prism(bm, mesh.fillet(outline(PAD_ROOM), 0.0, 4), *sorted((s * mm(PAD_FLOOR), s * mm(24))))


def _pads(bm):
    flat = outline(PAD)
    ring = mesh.fillet(flat, 0.0, 4)
    for s in (1, -1):
        mesh.loft(bm, [[(s * mm(x), *p) for p in (mesh.offset(ring, mm(inward)) if inward else ring)]
                       for x, inward in ((PAD_FLOOR, 0.0), (PAD_OUT - 0.8, 0.0), (PAD_OUT - 0.24, 0.22), (PAD_OUT, 0.75))])


def _pad_pins(bm):
    for s in (1, -1):
        stud(bm, s, PAD_PIN, PAD_OUT - 0.4, PAD_OUT + 0.55, 1.15, 10)


def _breech(bm):
    """The steel breech face behind the chamber."""
    r = BARREL_ROOM - mm(0.15)
    arch = [(r * math.cos(math.pi * k / 10), BORE_Z + r * math.sin(math.pi * k / 10)) for k in range(11)]
    mesh.extrude_y(bm, [(r, Z(51.3))] + arch + [(-r, Z(51.3))], Y(BREECH_COL), Y(BREECH_COL - 8.6))


def _extractor(bm):
    """The hook on the breech face's right side."""
    y = Y(BREECH_COL)
    mesh.box(bm, (-mm(6.6), y - mm(1.7), BORE_Z - mm(1.4)), (-mm(5.9), y + mm(1.0), BORE_Z + mm(1.4)))


def _pin_hole(bm):
    mesh.cylinder(bm, (0, Y(BREECH_COL + 6), BORE_Z), (0, Y(BREECH_COL - 3), BORE_Z), mm(0.95), 8)


def _rear_sight(bm):
    foot, top = REAR_SIGHT_HALF

    def half(row):
        return mm(foot + (top - foot) * min(1.0, max(0.0, (18 - row) / 9.6)))
    mesh.loft(bm, [[(s * half(r), *P(c, r)) for c, r in REAR_SIGHT] for s in (1, -1)])


def _notch(bm):
    sights.notch(bm, Y(95), Y(30), Z(NOTCH_ROW), NOTCH_HALF, Z(-10))


def _front_sight(bm):
    sights.block(bm, outline(FRONT_SIGHT), FRONT_SIGHT_HALF, mm(0.25))


def _sight_room(bm):
    """Hidden under the rear sight, wider than its holes so that the two never share a surface."""
    (y, z), r = SIGHT_HOLE
    x = mm(REAR_SIGHT_HALF[0])
    mesh.cylinder(bm, (-x, y, z), (x, y, z), r + mm(1.15), 14)


def _sight_holes(x):
    def build(bm):
        (y, z), r = SIGHT_HOLE
        for s in (1, -1):
            mesh.cylinder(bm, (s * mm(x), y, z), (s * mm(24), y, z), r, 14)
    return build


def build():
    slide = made("Slide", fuse(_shell, _nose), shading.SLIDE, 0.25, angle=TURNED, segments=1)
    for cut in (_pad_rooms, _barrel_room, _mag_room, _slot, _muzzle, _port, _rear_slot, _sight_room, _sight_holes(6.5)):
        fine_cut(slide, cut)
    _crease(slide.data, 30)
    pads = made("GripPads", _pads, shading.PAD, 0.2, angle=TURNED, segments=1)
    pins = made("SlidePins", _pad_pins, shading.STEEL, 0.1, angle=TURNED, segments=1)
    breech = made("Breech", fuse(_breech, _extractor), shading.BARREL, 0.2, segments=1, cut=_pin_hole)
    rear = made("RearSight", _rear_sight, shading.SIGHT, 0.3, angle=35, segments=1, cut=_notch)
    fine_cut(rear, _sight_holes(4.6))
    front = made("FrontSight", _front_sight, shading.SIGHT, 0.2, angle=60, segments=1)
    for part in (pads, pins, breech, rear, front):
        attach(part, slide)
