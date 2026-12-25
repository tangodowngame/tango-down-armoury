"""Hammer, trigger, safety, slide stop, magazine catch and pins."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse

from . import frame, relief, shading
from .frame import P, made, mm, outline, spline

RING_AT, RING_OUT, RING_IN, HAMMER_HALF = (1795.0, 121.5), 49.0, 34.0, 3.5
NECK_REAR = ((1822, 165), (1808, 175), (1798, 187), (1791, 204), (1789, 228), (1793, 255), (1793, 278), (1782, 299),
             (1758, 311), (1728, 312), (1702, 302), (1691, 280), (1697, 255), (1718, 235), (1738, 213), (1746, 188), (1747, 160))
TEETH = tuple(149.5 - 17 * i for i in range(9))

# the trigger, down its front and back up behind: (col, row)
TRIGGER = [(989, 467)] + spline(((993, 486), (1000, 500), (1007, 524), (1009, 548), (1006, 573), (996, 603), (980, 626),
                  (958, 644), (936, 655), (917, 662)), 1) + \
    spline(((919, 669), (937, 670.5), (957, 667), (985, 654), (1010, 630), (1028, 600), (1037, 571), (1039, 543), (1041, 516),
            (1049, 497), (1063, 481), (1079, 465)), 1) + \
    [(1083, 440), (1080, 385), (1068, 358), (1048, 350), (1028, 358), (1018, 385), (1016, 460)]
TRIGGER_HALF = 3.8

STOP_PLATE = ((1040, 250, 0.4), (1148, 250, 0.8), (1159, 236.5, 0.8), (1262, 236.5, 1.0), (1287, 252, 2.5), (1307, 322, 0.8), (1298, 336, 1.0),
              (1064, 338, 3.5), (1040, 318, 5), (1023, 268, 1.2))
STOP_PAD = ((1172, 269, 0.4), (1282, 272, 0.4), (1299, 331, 1.2), (1184, 335, 0.5))
STOP_GROOVES = (277, 285, 293, 301)
STOP_LUG = ((1222, 258), (1280, 258), (1280, 292), (1222, 292))

SAFETY_PLATE = ((1396, 284, 1.0), (1434, 264, 6), (1467, 250.5, 1.5), (1592, 253, 3.5), (1618, 270, 4), (1632, 292, 4), (1636, 313, 5), (1632, 336, 4), (1620, 358, 4),
                (1600, 377, 3.5), (1424, 375, 2.4), (1405, 358, 2.0))
# the pad's section: (row, how far out in mm)
SAFETY_PAD = ((268, 14.2), (268, 15.4), (285, 16.6), (293, 17.6), (306, 18.0), (324, 18.0), (337, 17.6), (346, 16.6), (364, 15.4), (364, 14.2))
SAFETY_GROOVES = (273, 280, 351, 358)
SAFETY_ENDS = ((1407, 0.55), (1412, 1.0), (1508, 1.0), (1541, 0.12))

PLATE_OUT = mm(15.1)
SKIN = frame.FRAME_HALF


def _on_ring(angle, r):
    a = math.radians(angle)
    return RING_AT[0] + r * math.cos(a), RING_AT[1] - r * math.sin(a)


def _hammer(bm):
    top = [_on_ring(180, 48), _on_ring(164, 47)]
    for a in TEETH:
        top += [_on_ring(a, 51), _on_ring(a - 8.5, 45)]
    rim = top[:-1] + [_on_ring(a, RING_OUT) for a in (0, -13, -26, -39)] + [*NECK_REAR]
    hole = [_on_ring(18 * k, RING_IN) for k in range(20)]
    relief.both(bm, [relief.Edge(relief.inset([(*p, HAMMER_HALF, 0.3, 0.3) for p in rim]), 1),
                     relief.Edge(relief.inset([(*p, HAMMER_HALF, 0.25, 0.25) for p in hole], -1.0), 1)], ())


def _trigger(bm):
    points = [(c, r, TRIGGER_HALF, 0.5 if r > 655 else 0.8, 0.8 if r > 655 else 1.1) for c, r in TRIGGER]
    relief.both(bm, [relief.Edge(relief.inset(points), 2)], ())


def _stop_plate(bm):
    controls.side_slab(bm, outline(STOP_PLATE), 1, SKIN - mm(0.25), PLATE_OUT, mm(0.5), steps=1)


def _stop_pad(bm):
    controls.side_slab(bm, outline(STOP_PAD), 1, SKIN + mm(1), mm(17.9), mm(1.1), steps=2)


def _stop_lug(bm):
    """The end that catches the slide, inside the frame."""
    mesh.prism(bm, [P(*p) for p in STOP_LUG], mm(11.55), SKIN + mm(1))


def _ribs(rows, x, c0, c1, half=mm(0.32), deep=mm(0.5)):
    def build(bm):
        for row in rows:
            rings = []
            for col in (c0, c1):
                y, z = P(col, row)
                rings.append([(x + mm(1.0), y, z + half), (x + mm(1.0), y, z - half), (x - deep, y, z - half * 0.4),
                              (x - deep, y, z + half * 0.4)])
            mesh.loft(bm, rings)
    return build


def _safety_plate(bm):
    controls.side_slab(bm, outline(SAFETY_PLATE), 1, SKIN - mm(0.25), PLATE_OUT, mm(0.5), steps=1)


def _safety_pad(bm):
    base = mm(14.2)
    rings = []
    for col, share in SAFETY_ENDS:
        ring = []
        for row, x in SAFETY_PAD:
            lean = (row - 315) * (0.16 if col < 1450 else 0.32)
            ring.append((base + (mm(x) - base) * share, *P(col + lean, row)))
        rings.append(ring)
    mesh.loft(bm, rings)


def _pins(bm):
    """The slide stop's and the safety's ends on the right, the trigger pin and the hammer pin's peg."""
    x = SKIN
    controls.dome(bm, frame.SLIDE_STOP_PIN, -1, x - mm(1.6), x + mm(0.7), mm(2.2), mm(0.4), 10)
    controls.dome(bm, frame.SAFETY_PIN, -1, x - mm(1.6), x + mm(0.6), mm(2.4), mm(0.35), 10)
    for side in (1, -1):
        y, z = frame.TRIGGER_PIN
        mesh.lathe(bm, [(0.0, mm(1.55)), (mm(1.4), mm(1.55)), (mm(1.4), mm(0.95)), (mm(0.95), mm(0.95)), (mm(0.95), 0.0)],
                   (side * mm(9.6), y, z), (side, 0, 0), 10)
        controls.slotted_screw(bm, frame.HAMMER_PEG, side, mm(8.4), mm(9.9), mm(2.05), 88.0, mm(0.75), segs=6)


def _catch(bm):
    """The button on the left and its plain end on the right; the magazine passes between them."""
    y, z = frame.MAG_BUTTON
    r = mm(3.5)
    mesh.lathe(bm, [(0.0, r), (mm(2.5), r), (mm(3.0), r - mm(0.5)), (mm(3.0), 0.0)], (mm(10.4), y, z), (1, 0, 0), 16)
    mesh.lathe(bm, [(0.0, r), (mm(1.6), r), (mm(2.0), r - mm(0.4)), (mm(2.0), 0.0)], (-mm(9.8), y, z), (-1, 0, 0), 12)


def _catch_grooves(bm):
    x, lean = mm(13.4), 0.24
    y, z = frame.MAG_BUTTON
    for k in range(-2, 2):
        d = mm(1.05) * k - mm(0.1)
        rings = []
        for h in (mm(4.5), -mm(4.5)):
            c = y + d - h * lean
            rings.append([(x + mm(0.3), c - mm(0.36), z + h), (x + mm(0.3), c + mm(0.36), z + h), (x - mm(0.45), c, z + h)])
        mesh.loft(bm, rings)


def build():
    steel = shading.STEEL
    made("Hammer", _hammer, steel, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    made("Trigger", _trigger, shading.BRIGHT, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    stop = made("SlideStop", fuse(_stop_plate, _stop_pad, _stop_lug), steel, 0.2, (0.0, *frame.SLIDE_STOP_PIN), angle=TURNED,
                segments=1)
    fine_cut(stop, _ribs(STOP_GROOVES, mm(17.9), 1150, 1320))
    safety = made("Safety", fuse(_safety_plate, _safety_pad), steel, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    fine_cut(safety, _ribs(SAFETY_GROOVES, mm(16.0), 1380, 1560, deep=mm(0.55)))
    made("Pins", _pins, steel, 0.2, angle=TURNED, segments=1)
    button = made("MagazineCatch", _catch, steel, 0.2, frame.MAG_CATCH, angle=TURNED, segments=1)
    fine_cut(button, _catch_grooves)
