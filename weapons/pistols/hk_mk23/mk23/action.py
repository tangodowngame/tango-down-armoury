"""Hammer, trigger, safety, decocking lever, slide stop, magazine catch and pins."""
import math

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, fine_cut, fuse
from weapon_kit.pistol.relief import spline

from . import frame, shading
from .frame import FRAME_HALF, P, RELIEF, Y, Z, made, mm, outline

HAMMER_HALF = 4.3
# the hammer's head, drawn at rest, and its neck down to the pin
HEAD = spline(((663, 60), (668, 54), (675, 51.2), (682, 52.2), (687.5, 56.5), (691, 64), (690.6, 71.5), (686.5, 77.5), (680.5, 81.3), (674.5, 82.8)), 2)
NECK = ((667, 92), (657, 108), (648, 122), (645, 133), (638, 139), (629, 138.5), (622, 131), (622, 121), (629, 110), (641, 94), (651, 77))
HAMMER_RIBS = tuple(-52 + 15 * k for k in range(9))
HEAD_AT = (676.5, 66.5)

# the trigger, down its front and back up behind
TRIGGER = [(409.5, 160)] + spline(((411.5, 167), (413.8, 176), (414.6, 186), (413.4, 196), (409.4, 205), (402.4, 213), (394, 218.8), (387.6, 221.6)), 1) + \
    spline(((388.4, 223.4), (396, 222), (405, 217.6), (413.6, 210.6), (420.5, 201.4), (425, 191), (426.8, 179), (427, 166)), 1) + \
    [(427.6, 146), (424, 135), (417.5, 134), (411, 140)]
TRIGGER_HALF = 3.9

STOP_PLATE = ((368, 118, 3), (375.5, 111, 1.2), (404, 111.6, 0.6), (437, 116, 0.6), (505, 121.5, 0.8), (505, 139.3, 0.8), (381, 139.3, 5.2), (367.5, 132, 5))
STOP_IN, STOP_OUT, STOP_PAD_OUT = 13.8, 16.5, 18.4
# the pad's section, from its ribbed top edge to its foot: (row, how far out in mm)
STOP_PAD = ((121.0, 16.2), (121.0, 16.9), (126.6, 18.4), (138.6, 18.4), (139.0, 16.2))
STOP_LUG = ((472.5, 111.9), (477.5, 121), (463, 121))

LEVER_BAR = ((534.6, 114.6, 1.6), (577, 126.2, 0.8), (597, 131.5, 0), (606, 137, 3), (609, 147, 4), (603, 160.6, 3), (593, 162, 1.5), (530.6, 132.6, 1.2))
LEVER_IN, LEVER_OUT, LEVER_PAD_OUT = 14.1, 16.6, 18.4
LEVER_PAD = ((535.4, 115.8), (576.4, 127.0), (569.4, 147.8), (531.4, 131.8))
LEVER_RIBS = 7

SAFETY_PLATE = ((611.8, 126, 1.0), (655, 126, 3), (667, 127.5, 4), (674.6, 134, 3), (674, 142.5, 4), (661, 150.8, 4), (611.8, 150.8, 0.8))
SAFETY_IN, SAFETY_OUT = 15.5, 18.0
# the thumb shelf's section: (row, how far out in mm)
SHELF = ((125.4, 17.4), (125.4, 18.6), (127.4, 19.3), (130, 19.55), (132.6, 19.3), (135, 18.3), (135.6, 17.4))
SHELF_ENDS = ((612.6, 0.55), (614.4, 1.0), (638, 1.0), (645, 0.75), (650, 0.15))

# the magazine catch, a paddle under the back of the trigger guard on each side
CATCH = ((451.4, 236.3, 0.6), (467.6, 233.3, 0), (482.4, 230.9, 0.5), (484, 238, 0), (485.6, 241.5, 0.6), (481.6, 249.2, 0.8), (475.5, 248.6, 0), (467, 245.4, 0),
         (459, 244.6, 0), (452, 245.6, 0.6))
CATCH_HALF = 13.4


def _around(at, angle, r):
    a = math.radians(angle)
    return at[0] + r * math.cos(a), at[1] - r * math.sin(a)


def _hammer(bm):
    points = [(*p, HAMMER_HALF, 0.5, 0.5) for p in HEAD] + [(*p, HAMMER_HALF, 0.3, 0.3) for p in NECK]
    RELIEF.both(bm, [RELIEF.edge(points, 1)])


def _hammer_ribs(bm):
    for a in HAMMER_RIBS:
        (y0, z0), (y1, z1), (y2, z2) = (P(*_around(HEAD_AT, a + d, r)) for d, r in ((-3.4, 18), (3.4, 18), (0, 12.6)))
        mesh.prism(bm, [(y0, z0), (y1, z1), (y2, z2)], -mm(8), mm(8))


def _trigger(bm):
    points = [(c, r, TRIGGER_HALF, 0.5 if r > 216 else 0.9, 0.6 if r > 216 else 1.0) for c, r in TRIGGER]
    RELIEF.both(bm, [RELIEF.edge(points, 2)])


def _slab(points, x0, x1, r, side=1, steps=2):
    return lambda bm: controls.side_slab(bm, outline(points), side, mm(x0), mm(x1), mm(r), steps=steps, segs=3)


def _stop_pad(bm):
    mesh.loft(bm, [[(mm(16.2 + (x - 16.2) * share), *P(col, row)) for row, x in STOP_PAD]
                   for col, share in ((436, 0.05), (450.5, 1.0), (503.6, 1.0), (504.6, 0.7))])


def _stop_head(bm):
    controls.dome(bm, frame.SLIDE_STOP_PIN, 1, mm(15), mm(17.7), mm(2.75), mm(0.5), 18)


def _stop_lug(bm):
    """The tooth that catches the slide's notch."""
    mesh.prism(bm, [P(*p) for p in STOP_LUG], mm(11.0), mm(14.4))


def _stop_ribs(bm):
    for k in range(3):
        row, x = 122.4 + 1.6 * k, 17.25 + 0.43 * k
        y0, y1 = Y(446), Y(510)
        z = Z(row)
        foot = z + mm(0.12 * (k % 2))  # the middle groove leans, so that no two close flanks lie parallel
        mesh.loft(bm, [[(mm(x + 1.0), y, z + mm(0.65)), (mm(x + 1.1), y, z - mm(0.15)), (mm(x - 0.42), y, foot)] for y in (y0, y1)])


def _lever_pad(bm):
    foot = [P(*p) for p in LEVER_PAD]
    top = mesh.offset(foot, mm(0.5))
    mesh.loft(bm, [[(mm(x), *p) for p in ring] for x, ring in ((LEVER_OUT - 0.4, foot), (LEVER_PAD_OUT - 0.4, foot), (LEVER_PAD_OUT, top))])


def _lever_ribs(bm):
    a, b, c, d = LEVER_PAD
    for k in range(LEVER_RIBS):
        t = (k + 0.9) / (LEVER_RIBS + 0.8)
        (y0, z0), (y1, z1) = (P(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in ((a, d), (b, c)))
        dy, dz = y1 - y0, z1 - z0
        n = math.hypot(dy, dz)
        u, v = (dy / n, dz / n), (-dz / n, dy / n)
        rings = []
        for y, z, e in ((y0, z0, -1), (y1, z1, 1)):
            y, z = y + u[0] * e * mm(2), z + u[1] * e * mm(2)
            rings.append([(mm(x), y + v[0] * h, z + v[1] * h) for x, h in ((LEVER_PAD_OUT + 0.4, mm(0.52)), (LEVER_PAD_OUT + 0.4, -mm(0.52)),
                                                                           (LEVER_PAD_OUT - 0.48 - 0.26 * (k % 2), 0.0))])
        mesh.loft(bm, rings)


def _hub(at, side, x0, x1, r):
    def build(bm):
        controls.dome(bm, at, side, mm(x0), mm(x1), mm(r), mm(0.4), 14)
    return build


def _shelf(side):
    def build(bm):
        base = 17.4
        mesh.loft(bm, [[(side * mm(base + (x - base) * share), *P(col, 130.5 + (row - 130.5) * (0.75 + 0.25 * share))) for row, x in SHELF]
                       for col, share in SHELF_ENDS])
    return build


def _facets(bm):
    """The plate's lower rear corner, planed off."""
    for s in (1, -1):
        a, b, c = P(646, 153.5), P(680, 134), P(684, 156)
        for_out = [(s * mm(SAFETY_OUT + 0.2), *a), (s * mm(SAFETY_OUT + 0.2), *b), (s * mm(SAFETY_OUT + 0.2), *c)]
        mesh.loft(bm, [[(s * mm(21), *p) for p in (a, b, c)], for_out, [(s * mm(SAFETY_OUT), *a), (s * mm(SAFETY_OUT), *b),
                                                                       (s * mm(SAFETY_OUT - 3.2), *c)]])


def _sweep(bm):
    """The plate's front is thinned from behind, so that it swings over the end of the decocking lever."""
    y0, y1, y2 = Y(608), Y(622), Y(637)
    for s in (1, -1):
        plan = ((13, y0), (16.95, y0), (16.95, y1), (SAFETY_IN - 0.05, y2), (13, y2))
        mesh.loft(bm, [[(s * mm(x), y, Z(row)) for x, y in plan] for row in (156, 124)])


def _safety(side):
    return (_slab(SAFETY_PLATE, SAFETY_IN, SAFETY_OUT, 0.45, side), _shelf(side), _hub(frame.SAFETY_PIN, side, FRAME_HALF - 1.4, 17.3, 1.95))


def _catch(bm):
    mesh.slab(bm, outline(CATCH), -mm(CATCH_HALF), mm(CATCH_HALF), mm(0.7), steps=2, segs=2)


def _pins(bm):
    controls.dome(bm, frame.SLIDE_STOP_PIN, -1, mm(FRAME_HALF - 1.6), mm(FRAME_HALF + 1.1), mm(2.6), mm(0.6), 14)
    y, z = frame.CATCH_PIN
    for s in (1, -1):
        controls.dome(bm, P(675.3, 399.7), s, mm(13.4), mm(16.0), mm(1.2), mm(0.4), 10)
        with mesh.material(1):
            mesh.lathe(bm, [(0.0, mm(1.4)), (mm(1.35), mm(1.4)), (mm(1.35), mm(0.9)), (mm(0.8), 0.0)],
                       (s * mm(9.2), y, z), (s, 0, 0), 12)


def build():
    steel, polymer = shading.STEEL, shading.FRAME
    hammer = made("Hammer", _hammer, steel, 0.2, (0.0, *frame.HAMMER_PIN), angle=TURNED, segments=1)
    fine_cut(hammer, _hammer_ribs)
    made("Trigger", _trigger, polymer, 0.2, (0.0, *frame.TRIGGER_PIN), angle=TURNED, segments=1)
    plate = _slab(STOP_PLATE, STOP_IN, STOP_OUT, 0.45)
    stop = made("SlideStop", fuse(plate, _stop_pad, _stop_head, _stop_lug), steel, 0.2, (0.0, *frame.SLIDE_STOP_PIN), angle=TURNED, segments=1)
    fine_cut(stop, _stop_ribs)
    lever = made("Decocker", fuse(_slab(LEVER_BAR, LEVER_IN, LEVER_OUT, 0.45), _lever_pad, _hub(frame.DECOCKER_PIN, 1, 12.6, 15.5, 2.0)), steel, 0.2,
                 (0.0, *frame.DECOCKER_PIN), angle=TURNED, segments=1)
    fine_cut(lever, _lever_ribs)
    safety = made("Safety", fuse(*_safety(1), *_safety(-1)), steel, 0.2, (0.0, *frame.SAFETY_PIN), angle=TURNED, segments=1)
    for cut in (_facets, _sweep):
        fine_cut(safety, cut)
    made("MagazineCatch", _catch, polymer, 0.2, (0.0, *frame.CATCH_PIN), angle=TURNED, segments=1)
    made("Pins", _pins, [steel, shading.PIN], 0.2, angle=TURNED, segments=1)
