"""The polymer housing in one piece: fore-end, receiver, trigger guard and grip, with the channels the stock, bolt,
cocking rod and magazine run in."""
from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, lerp_line, side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, px, through

# (row, half width in mm) up the side, ahead of the slanted step and behind it
LEDGE = 257.5
FRONT_SIDE = [(257.5, 19.6), (257.0, 19.6), (215.6, 19.6), (215.2, 16.4), (177.0, 16.4), (176.4, 19.2), (171, 19.0), (130.5, 15.6),
              (114.5, 15.25), (113.2, 15.2), (101.5, 14.7)]
REAR_SIDE = [(257.5, 20.2), (257.0, 21.0), (215.6, 20.45), (215.2, 20.44), (177.0, 19.6), (176.4, 19.58), (171, 19.4), (130.5, 17.6),
             (114.5, 17.0), (113.2, 15.2), (101.5, 14.7)]
NOSE_FOOT = ((13.5, 0.0), (15.5, 1.2), (19.0, 14.0), (19.6, 18.0))  # (half width, rows above the bottom line)
FOOT = ((-3.8, 0.0), (-1.4, 1.0), (-0.3, 3.5), (0.0, 8.0))  # the same, from the side's half width
SEAM = [(101.5, 263.5), (113, 261), (130.5, 258), (171, 246.5), (177, 243), (215, 233.5), (257, 219), (270, 217), (288, 216)]
STEP = [(114.5, 808.5), (130.5, 798.5), (171, 774), (177, 770), (205, 755.5), (215.6, 748), (222, 745), (330, 745)]
REAR_SEAM = [(113, 1204), (171, 1207.4), (328, 1204)]
BOTTOM = [(556, 288), (578, 294.6), (728, 295), (736, 297), (743, 300.2), (750, 305.8), (757, 312.4), (763, 318.8), (770, 323.4), (780, 326.4), (792, 327.7),
          (805, 328)]

LUG = [(214, 281, 0), (229, 288.5, 0), (246, 293.5, 0), (257, 301.5, 0), (265, 313, 0), (269, 326, 0), (278, 350, 0), (294, 363, 0), (314, 368, 0), (333, 363, 0),
       (343, 350, 0), (345, 336, 0), (345, 281, 0)]
RIB = [(330, 284, 0), (369, 284, 0), (369, 313, 0.6), (362, 328, 0.6), (340, 334, 0)]

FRONT_STRAP = [(777.4, 320), (777.4, 330), (777.4, 342), (777.2, 370), (776.6, 400), (775.6, 440), (775, 480), (775, 520), (775, 555), (773.6, 572), (770.4, 584),
               (766.4, 593), (764.2, 600), (764, 606), (766.4, 611), (771, 613.6)]
BACK_STRAP = [(990, 320), (979, 329), (961, 333.2), (948.6, 341), (941, 351), (937.4, 364), (938.6, 382), (943, 406), (948, 435), (952, 466), (954, 500),
              (953.6, 535), (951.4, 565), (949, 590), (947, 606), (944, 611), (938, 613.6)]
GRIP_ROWS = (320, 330, 333.4, 339, 347, 358, 372, 394, 420, 456, 500, 548, 570, 584, 594, 602, 608.6, 613.6)
FOOT_CUT = [(811.5, 597, 0.4), (931.4, 597, 0.4), (931.4, 620, 0), (798, 620, 0), (802.6, 612.5, 0)]

GUARD = [(577, 284), (580, 296), (591.5, 330), (602, 363), (604.4, 370), (608, 377.2), (613, 383.6), (619, 388.2), (626.6, 391.2), (636, 392), (690, 392), (770, 392), (784, 392), (784, 318), (756, 296),
         (720, 284)]
OPENING = [(608, 295.6), (600.6, 298.6), (596.2, 305.4), (595.4, 315), (598, 328), (604.4, 350), (610, 367), (614, 374.6), (620.8, 379.8), (630, 381.4), (660, 381.4),
           (700, 381.4), (727, 381.4), (740, 379.4), (751, 372), (760, 360), (765.2, 345), (766.4, 333), (763.4, 319.2)]
CATCH_NOTCH = [(734.2, 382.9), (741, 380.9), (752, 377.3), (770, 377.3), (770, 400), (734.2, 400)]
CATCH_WEB = mm(2.2)  # half the web left standing between the catch's two pads
GUARD_HALF = mm(6.6)

PORT = [(771, 218.7, 1.2), (998.4, 218.7, 1.6), (998.4, 257.6, 1.6), (780.6, 257.6, 1.2)]
DEFLECTOR = [(998.6, 216, 1), (1029, 216, 2), (1029, 267.5, 2), (1016, 267.5, 1), (998.6, 254, 1)]
RECESS = [(757, 257.5), (764, 252.4), (776, 243.4), (790, 234), (804, 226.4), (818, 220.8), (832, 217.4), (846, 216.2), (870, 216), (892, 216.2), (900, 217.6),
          (905.6, 222), (910, 230), (914.6, 243), (918, 257.5)]
RECESS_FLOOR = (mm(20.2), mm(19.4))  # at its foot and at its top
SEE_THROUGH = ((328, 375, 112, 130.4), (415.4, 476, 112, 130.4))
DARK_SLOTS = ((282.6, 327, 229, 246.4), (395, 443, 229, 246.4))
REAR_SLOT = (971, 1008, 187.6, 207)
SCREW_POCKET = (344.6, 382.4, 247, 273.6)
SCREW = P(368, 259)
SMALL_HOLES = ((931, 225), (1068, 225))
HALF_MOON = P(396, 178)
CATCH_PLATE = [(617, 267, 0.8), (693, 267, 0), (707, 275, 4.2), (707, 301, 0), (617, 301, 0)]
CATCH_FLOOR = mm(17.0)
REAR_PINS = ((P(1180, 157), mm(18.9)), (P(1178, 300), mm(20.1)))

# dark holes whose rims are left without a bevel: cols and rows
PLAIN = tuple((a - 3, b + 3, c - 3, d + 3) for a, b, c, d in (*SEE_THROUGH, *DARK_SLOTS, (383, 409, 165, 191), (926, 936, 220, 230), (1063, 1073, 220, 230)))

SMALL_PINS = ((frame.TRIGGER, mm(19.4), px(4.6)), (P(1067, 288), frame.LOWER_HALF - mm(0.2), px(4.4)), (frame.CATCH, GUARD_HALF, px(4.4)))
CHANNEL_X = mm(11.2)
ROOM_X, ROOM_ROWS = mm(11.6), (105.4, 135)
ROD_ROW, ROD_R = 114.0, mm(2.5)
BAR_X, BAR_ROWS = (mm(9.6), mm(14.8)), (178.6, 215.2)
BAR_WAY = (436, 1215)
BOLT_WAY = (772, 1213)
BOLT_ROWS, BOLT_HALF = (221.6, 258.2), mm(17.5)
STRIP_ENDS = [(178, 243.4), (215, 233.6)]
STRIP_SIDE = [(214.9, 18.5), (212, 18.85), (204.5, 19.05), (196.5, 19.12), (188.5, 19.05), (180.6, 18.85), (177.6, 18.5)]


def _ring(cols, side, foot, bottom):
    """One closed ring from the right-hand bottom corner; `cols(row)` shears it."""
    line = [(x, bottom - up) for x, up in foot] + [(x, r) for r, x in side]
    left = [(mm(x), Y(cols(r)), Z(r)) for x, r in line]
    return left + [(-x, y, z) for x, y, z in reversed(left)]


def _foot(half, t):
    wide = [(half + x, up) for x, up in FOOT]
    return [(a + (b - a) * t, u + (v - u) * t) for (a, u), (b, v) in zip(NOSE_FOOT, wide)]


def _shell(bm):
    def bottom(col):
        return lerp_line(BOTTOM, col)

    def seam(row):
        return lerp_line(SEAM, row)

    def step(row):
        return lerp_line(STEP, row)
    rings = [_ring(seam, FRONT_SIDE, NOSE_FOOT, 288)]
    for col, t in ((300, 0.0), (556, 0.0), (578, 0.6), (600, 1.0), (728, 1.0), (736, 1.0)):
        rings.append(_ring(lambda row, c=col: c, FRONT_SIDE, _foot(19.6, t), bottom(col)))
    rings.append(_ring(step, FRONT_SIDE, _foot(19.6, 1.0), bottom(745)))
    for col in (745.8, 750, 757, 763, 770, 780, 792, 805):
        rings.append(_ring(lambda row, c=col: step(row) + c - 745, REAR_SIDE, _foot(20.2, 1.0), bottom(col)))
    rings.append(_ring(lambda row: 1195, REAR_SIDE, _foot(20.2, 1.0), 328))
    top = REAR_SIDE[:-1] + [(106, 14.7)]
    rings.append(_ring(lambda row: lerp_line(REAR_SEAM, row), top, _foot(20.2, 1.0), 328))
    mesh.loft(bm, rings)


def _grip(bm):
    front, back = frame.by_row(FRONT_STRAP), frame.by_row(BACK_STRAP)
    rings = []
    for row in GRIP_ROWS:
        inset = max(0.0, row - 606) ** 1.6 * mm(0.09)
        h = frame.GRIP_HALF - inset
        y0, y1, z = Y(front(row)), Y(back(row)), Z(row)
        outline = [(h, y0, mm(8.0)), (h, y1, mm(10.5)), (-h, y1, mm(10.5)), (-h, y0, mm(8.0))]
        rings.append([(x, y, z) for x, y in mesh.fillet(outline, 0.0, steps=(3, 4, 4, 3))])
    mesh.loft(bm, rings)


def _receiver(bm):
    _shell(bm)
    _grip(bm)
    mesh.slab(bm, pts([(c, r, 0) for c, r in GUARD]), -GUARD_HALF, GUARD_HALF, mm(1.5), steps=2)
    mesh.slab(bm, pts(LUG), -mm(9.0), mm(9.0), mm(1.2), steps=1)
    mesh.slab(bm, pts(RIB), -mm(2.8), mm(2.8), mm(0.6), steps=1)
    side_slab(bm, -1, pts(DEFLECTOR), mm(19), mm(24.6), mm(1.4), steps=1)
    for s in (1, -1):
        with mesh.material(1):
            for (y, z), x, r in SMALL_PINS:
                mesh.lathe(bm, [(-mm(2), 0), (-mm(2), r), (mm(0.4), r), (mm(0.6), r * 0.7), (mm(0.6), 0)], (s * x, y, z), (s, 0, 0), 12)
        (y, z), x = REAR_PINS[0]
        mesh.lathe(bm, [(-mm(3), 0), (-mm(3), px(17.6)), (mm(0.3), px(17.6)), (mm(0.9), px(15.4)), (mm(0.9), 0)], (s * x, y, z), (s, 0, 0), 18)


def _oval(bm, box, x0, x1, steps=4):
    c0, c1, r0, r1 = box
    r = px(r1 - r0) / 2 * 0.999
    line = [(*P(c, w), r) for c, w in ((c0, r1), (c1, r1), (c1, r0), (c0, r0))]
    mesh.prism(bm, mesh.fillet(line, 0.0, segs=steps), x0, x1)


def _box(bm, c0, c1, r0, r1, x0, x1):
    mesh.box(bm, (x0, Y(c0), Z(r1)), (x1, Y(c1), Z(r0)))


WELL_FRONT, WELL_REAR = 780.4, 931.5
WELL = ((640, -8.0), (585, -1.0), (548, 0.0), (250, 0.0))  # it opens forwards at the foot, where the magazine starts to curve


def _hollows(bm):
    """The rooms inside and the shallow places on the skin. The cuts come in three turns, since cutters that overlap
    each other leave walls standing."""
    r0, r1 = (Z(r) for r in ROOM_ROWS)
    # narrower behind the first slot, so that no wall is one face with two slots in it
    mesh.loft(bm, [[(-x, Y(c), r1), (x, Y(c), r1), (x, Y(c), r0), (-x, Y(c), r0)] for c, x in
                   ((290, ROOM_X), (393, ROOM_X), (397, ROOM_X - mm(0.5)), (1000, ROOM_X - mm(0.5)))])
    _box(bm, 266, 1196.6, 90, 104, -mm(12.5), mm(12.5))  # the rail lies in it
    _box(bm, *BOLT_WAY, BOLT_ROWS[0] - 1, BOLT_ROWS[1] + 1.3, -BOLT_HALF - mm(0.4), BOLT_HALF + mm(0.4))
    mesh.prism(bm, through(OPENING) + [P(c, r) for c, r in reversed(BOTTOM[2:8])], -mm(9), mm(9))
    mesh.prism(bm, mesh.fillet(pts(FOOT_CUT), 0.0, segs=2), -mm(30), mm(30))
    # room for the front grip's back when it is folded
    _box(bm, 376, 561, 277, 300, -CHANNEL_X, CHANNEL_X)
    for s in (1, -1):  # past the rib
        _box(bm, 348, 376, 277, 300, *sorted((s * mm(3.2), s * CHANNEL_X)))
    # the selector's hollow: its floor meets the lower half of the side and leans in towards the top
    line = through(RECESS)
    line += [(line[-1][0], Z(262)), (line[0][0], Z(262))]
    if mesh.area(line) < 0:
        line.reverse()
    lean = (RECESS_FLOOR[1] - RECESS_FLOOR[0]) / (Z(216) - Z(LEDGE))
    mesh.loft(bm, [[(RECESS_FLOOR[0] + max(0.0, z - Z(LEDGE)) * lean, y, z) for y, z in line], [(mm(30), y, z) for y, z in line]])
    for s in (1, -1):
        _oval(bm, SCREW_POCKET, *sorted((s * mm(17.0), s * mm(30))), steps=4)
        mesh.prism(bm, mesh.fillet(pts(CATCH_PLATE), 0.0, segs=3), *sorted((s * CATCH_FLOOR, s * mm(30))))


def _ways(bm):
    """The ways for the bars, barrel, rod and magazine, and the openings into the rooms."""
    y, z = P(990, ROD_ROW)
    mesh.cylinder(bm, (0, y, z), (0, Y(1225), z), ROD_R + mm(0.5), 16)
    mesh.cylinder(bm, (0, Y(200), frame.BORE_Z), (0, Y(780), frame.BORE_Z), mm(9.0), 20)
    mesh.prism(bm, mesh.fillet(pts(PORT), 0.0, segs=3), -mm(30), -mm(12))
    slot = [(703, 276), (769, 276), (769, 323), (761.6, 323), (761.6, 340), (703, 340)]
    mesh.prism(bm, [P(c, r) for c, r in slot], -mm(4.4), mm(4.4))
    _box(bm, 749.6, 770, 389, 400, -mm(9), mm(9))
    line = [(mm(10.6), Y(WELL_FRONT), mm(5.4)), (mm(10.6), Y(WELL_REAR), mm(1)), (-mm(10.6), Y(WELL_REAR), mm(1)), (-mm(10.6), Y(WELL_FRONT), mm(5.4))]
    loop = mesh.fillet(line, 0.0, steps=(4, 1, 1, 4))
    mesh.loft(bm, [[(x, y + px(shift), Z(row)) for x, y in loop] for row, shift in WELL])
    for s in (1, -1):
        _box(bm, *BAR_WAY, BAR_ROWS[0] - 2, BAR_ROWS[1] + 1.6, *sorted((s * (BAR_X[0] - mm(0.4)), s * (BAR_X[1] + mm(0.3)))))
        mesh.prism(bm, [P(c, r) for c, r in CATCH_NOTCH], *sorted((s * CATCH_WEB, s * mm(9))))
        across(bm, HALF_MOON, px(13), s * mm(12), s * mm(30), 20)


def _holes(bm):
    _oval(bm, REAR_SLOT, -mm(30), -mm(16.6), steps=4)  # on the left it is only an outline
    for s in (1, -1):
        for box in SEE_THROUGH:
            _oval(bm, box, *sorted((s * mm(9), s * mm(30))))
        for box in DARK_SLOTS:
            _oval(bm, box, *sorted((s * mm(5), s * mm(30))))
        for at in SMALL_HOLES:
            across(bm, P(*at), px(4.6), s * mm(18.7), s * mm(30), 12)
        (y, z), x = REAR_PINS[1]
        across(bm, (y, z), px(17.0), s * (x - mm(0.8)), s * mm(30), 18)


def _strips(bm):
    for s in (1, -1):
        rings = []
        for end, drop in ((0.0, 0.7), (13.0, 0.0), (None, 0.0)):
            ring = []
            for row, x in [(214.9, 16.55)] + STRIP_SIDE + [(177.6, 16.55)]:
                col = lerp_line(STEP, row) - 0.8 if end is None else lerp_line(STRIP_ENDS, row) + end
                ring.append((s * mm(x - (drop if x > 17 else 0.0)), Y(col), Z(row)))
            rings.append(ring)
        mesh.loft(bm, rings)


STRIP_NOTCHES = {1: ((517, 560, 174, 184), (527, 538.6, 208.6, 220)),
                 -1: ((720, 730, 174, 184), (624, 634, 174, 184), (531, 541, 174, 184))}


def _strip_cuts(bm):
    for s, boxes in STRIP_NOTCHES.items():
        for box in boxes:
            _box(bm, *box, *sorted((s * mm(16.2), s * mm(30))))


def _loops(bm):
    """The sling loops: a flat bar bowed out from each side, open along the gun."""
    for s in (1, -1):
        for (c0, c1), line in (((275, 298), ((13.6, 115.4), (20.6, 115.8), (24.2, 124.5), (24.2, 146), (18.2, 178))),
                               ((1124, 1148), ((13.6, 110.6), (20.4, 110.8), (24.2, 118.6), (24.2, 136), (18.4, 161)))):
            path = mesh.fillet([(mm(x), Z(r)) for x, r in line], mm(6), segs=4, closed=False)
            band = [(s * x, z) for x, z in mesh.strip(path, mm(2.6))]
            lean = 3.0 * (1 if c0 < 500 else 0)
            before = set(bm.verts)
            mesh.extrude_y(bm, band, Y(c0), Y(c1))
            for v in bm.verts:
                if v not in before:
                    t = (Z(112) - v.co.z) / px(66)
                    middle = Y((c0 + c1) / 2)
                    v.co.y = middle + (v.co.y - middle) * (1 - 0.22 * t) + px(lean) * t


def _bolt(bm):
    h, (top, foot) = BOLT_HALF, BOLT_ROWS
    y0, y1 = Y(795), Y(990)
    line = [(h, Z(foot), mm(1.6)), (h, Z(top), mm(1.6)), (-h, Z(top), mm(1.6)), (-h, Z(foot), mm(1.6))]
    mesh.extrude_y(bm, mesh.fillet(line, 0.0, segs=2), y0, y1)


def _bolt_cuts(bm):
    y, z = P(915, 226.5)
    mesh.cylinder(bm, (-mm(20), y, z), (-mm(13), y, z), mm(2.4), 14)
    mesh.cylinder(bm, (0, Y(785), frame.BORE_Z), (0, Y(799), frame.BORE_Z), mm(4.3), 16)


def _pins(bm):
    for s in (1, -1):
        for (y, z), x in REAR_PINS:
            r = px(10.6)
            mesh.lathe(bm, [(-mm(0.6), r), (mm(1.2), r), (mm(2.0), r - mm(0.8)), (mm(2.0), mm(1.8)), (mm(0.4), 0)],
                       (s * x, y, z), (s, 0, 0), 14)
        y, z = SCREW
        mesh.lathe(bm, [(-mm(0.2), mm(2.9)), (mm(1.2), mm(2.9)), (mm(1.6), mm(2.5)), (mm(1.6), mm(1.4)), (mm(0.6), 0)],
                   (s * mm(17.2), y, z), (s, 0, 0), 14)


def build():
    made("Receiver", _receiver, [shading.POLYMER, shading.PIN], 0.35, merge=mm(0.12), segments=1, first=(_hollows, _ways), cut=_holes)
    made("Strips", _strips, shading.STRIP, 0.25, segments=1, cut=_strip_cuts)
    made("SlingLoops", _loops, shading.POLYMER, 0.4, segments=1)
    made("Bolt", _bolt, shading.BOLT, 0.2, (0.0, Y(795), frame.BORE_Z), segments=1, cut=_bolt_cuts)
    crease(made("Pins", _pins, shading.PIN, 0.2, segments=1, angle=TURNED), 35)
