"""The wood: the stock cut off behind the pistol grip's curve and rounded into a handle, and the fore-end."""
import math

from weapon_kit import mesh
from weapon_kit.grip import ring
from weapon_kit.mesh import Vector

from . import action, barrels, frame, shading
from .frame import KNUCKLE, PIN, P, line, made, mm

# (top col, row), (bottom col, row), half width in mm, squareness: from the action back round the grip
HANDLE = [((330, 28.9), (328, 68.4), 22.0, 4.6), ((312, 33.6), (312, 71.6), 21.7, 4.2), ((298, 37.0), (299, 74.6), 21.0, 3.5),
          ((285, 42.0), (287, 77.6), 20.2, 3.0), ((272, 47.2), (275, 80.6), 19.5, 2.7), ((258, 51.9), (262, 84.4), 19.0, 2.5),
          ((245, 56.4), (250, 88.6), 18.7, 2.4), ((234, 60.2), (239, 92.9), 18.5, 2.35), ((225, 62.8), (229, 97.3), 18.3, 2.3),
          ((218, 64.5), (220.5, 102.4), 18.2, 2.3), ((213, 65.6), (212.6, 109.1), 18.1, 2.3), ((209.5, 66.2), (205.7, 116.9), 18.1, 2.3),
          ((207, 66.6), (199.8, 124.9), 18.1, 2.3), ((205, 66.8), (194.9, 132.6), 18.0, 2.3), ((203.6, 66.9), (191.6, 136.9), 17.9, 2.3),
          ((202.2, 67.1), (187.4, 138.9), 17.8, 2.3), ((200.8, 67.3), (181.6, 138.7), 17.6, 2.3)]
AROUND = 36
ROUND, CROWN = mm(9.5), mm(1.6)
# the raised flat behind the action, drawn out to a point
PANEL_LOWER = [(317.4, 66.6), (304, 68.5), (291, 68.0), (280, 65.2), (269.0, 60.4)]
PANEL_UPPER = [(269.0, 60.4), (278, 52.8), (288, 46.0), (299, 40.4), (308, 37.6), (314, 36.8)]
PANEL = mm(23.0)

# (col, top row, floor row, half width in mm, squareness of the belly)
FOREND = [(400.9, 40.4, 62.9, 22.4, 4.6), (406, 39.2, 62.4, 22.7, 4.0), (412, 37.4, 61.9, 23.4, 3.5), (420, 34.8, 61.2, 24.5, 3.1),
          (430, 32.8, 60.3, 25.5, 2.8), (440, 32.0, 59.4, 25.9, 2.6), (470, 31.8, 56.7, 25.8, 2.4), (505, 31.5, 53.7, 25.4, 2.4),
          (540, 31.2, 50.8, 24.9, 2.4), (570, 31.0, 48.4, 24.3, 2.5), (590, 31.0, 47.0, 23.8, 2.6), (603.5, 31.0, 46.0, 23.4, 2.6)]
WOOD_END = [(591.5, 28), (591.5, 32.2), (594.5, 36.0), (598.5, 40.2), (603.0, 45.0), (604.5, 47.5)]


def behind(top, foot):
    """The direction square to the saw's line, away from the gun."""
    down = (foot - top).normalized()
    back = Vector((-down.y, down.x))
    return back if back.x > 0 else -back


def _handle(bm):
    tops, feet = (action.curve(line([s[k] for s in HANDLE]), None) for k in (0, 1))
    shape = action.curve([s[2:] for s in HANDLE], None)
    # nearly straight under the raised flats, so half as many there
    rings = [ring(b, t, mm(h), square=n, egg=0.05, count=AROUND) for k, (t, b, (h, n)) in enumerate(zip(tops, feet, shape)) if k > 8 or not k % 2]
    t, b, h, n = HANDLE[-1]
    t, b = Vector(P(*t)), Vector(P(*b))
    down, back = (b - t).normalized(), behind(t, b)
    for a in (math.radians(k) for k in (15, 30, 45, 60, 75, 90)):
        inset, out = ROUND * (1 - math.cos(a)), ROUND * math.sin(a)
        rings.append(ring(b - down * inset + back * out, t + down * inset + back * out, mm(h) - inset, square=2.3, egg=0.05, count=AROUND))
    inset = ROUND + (mm(h) - ROUND) * 0.5
    rings.append(ring(b - down * (ROUND + mm(9)) + back * (ROUND + CROWN * 0.75), t + down * (ROUND + mm(9)) + back * (ROUND + CROWN * 0.75),
                      mm(h) - inset, square=2.2, egg=0.05, count=AROUND))
    loops = mesh.loft(bm, rings, cap=False)
    mesh._face(bm, loops[0])
    y, z = (t + b) / 2 + back * (ROUND + CROWN)
    # a line of points down the middle, so that no face fans out from one
    end = loops[-1]
    n = len(end)
    spine = [bm.verts.new((0.0, *(Vector((v.co.y, v.co.z)) + Vector((w.co.y, w.co.z))) / 2 + back * CROWN * 0.25))
             for v, w in ((end[k], end[-k]) for k in range(1, n // 2))]
    chain = [end[0], *spine, end[n // 2]]
    for k in range(n // 2):
        a, b_ = chain[k], chain[k + 1]
        for u, v in ((end[k], end[k + 1]), (end[-k], end[-k - 1])):
            face = [q for i, q in enumerate((a, u, v, b_)) if q not in (a, u, v, b_)[:i]]
            mesh._face(bm, face)
    front = [p for p in action.joint(-mm(4)) if P(316, 37.2)[1] > p[1] > P(318, 65.4)[1]]
    outline = [*front, *action.curve(line(PANEL_LOWER), 11)[:-1], *action.curve(line(PANEL_UPPER), 13)]
    mesh.slab(bm, outline, -PANEL, PANEL, mm(1.6), steps=2)


def _handle_cut(bm):
    front = P(345, 40)[0]
    mesh.prism(bm, [*action.joint(mm(0.25)), (front, P(345, 100)[1]), (front, P(345, 0)[1])], -mm(60), mm(60))


def _section(c, t, f, h, square, out=0.0):
    """Upright sides above and a rounded belly below."""
    y, top, floor = P(c, 40)[0], P(c, t)[1], P(c, f)[1]
    h, wall, n = mm(h) + out, top - mm(2.4), 26
    ring = [(h - mm(1.0), y, top), (h, y, top - mm(1.0))]
    for k in range(n + 1):
        u, v = math.cos(math.pi * k / n), abs(math.sin(math.pi * k / n))
        ring.append((math.copysign(abs(u) ** (2 / square), u) * h, y, wall - v ** (2 / square) * (wall - floor)))
    return ring + [(-h, y, top - mm(1.0)), (mm(1.0) - h, y, top)]


def _forend(bm):
    mesh.loft(bm, [_section(*s) for s in FOREND])


def _bed(bm):
    """Room for the barrels, and for the round front of the action."""
    for side in (1, -1):
        barrels.tube(bm, side, [(-10, 13.0), (62, 12.8), (100, 12.0), (150, 11.55), (200, 11.2), (250, 10.9), (300, 10.7)], 44, mm(0.2))


def _knuckle(bm, r=KNUCKLE + mm(0.3)):
    mesh.cylinder(bm, (-mm(60), *PIN), (mm(60), *PIN), r, 72)


def _front(bm):
    front = P(630, 40)[0]
    mesh.prism(bm, [*line(WOOD_END), (front, P(630, 60)[1]), (front, P(630, 10)[1])], -mm(60), mm(60))


def _iron(bm):
    """The steel that turns round the action's front and carries the line of its sides on to the wood."""
    mesh.loft(bm, [mesh.rounded_rect(P(c, 40)[0], frame.HALF, P(c, f)[1], P(c, 41.45)[1], action.FLOOR_R, mm(0.5), 5)
                   for c, f in ((385.5, 63.45), (400.7, 62.05))])


def _tip(bm):
    mesh.loft(bm, [_section(*FOREND[-2][:3], 23.0, 2.6)] + [_section(*FOREND[-1][:3], 22.7, 2.6)])


def _tip_cut(bm):
    back = P(560, 40)[0]
    mesh.prism(bm, [*[(y - mm(0.2), z) for y, z in line(WOOD_END)], (back, P(560, 60)[1]), (back, P(560, 10)[1])], -mm(60), mm(60))


def _latch(bm):
    """The long steel plate let into the underside, round at both ends, with the slot for its catch."""
    rows = [(459, 57.6), (470, 56.7), (505, 53.7), (540, 50.8), (543.6, 50.5)]
    y0, y1, r = P(543.6, 50)[0], P(459, 50)[0], mm(5.2)
    turns = [math.radians(a) for a in (8, 30, 60, 90)]
    ys = [y0 + r * (1 - math.cos(a)) for a in turns] + [y1 - r * (1 - math.cos(a)) for a in reversed(turns)]
    rings = []
    for y, a in zip(ys, turns + turns[::-1]):
        col, h = frame.GRIP_COL - y / frame.px(1), r * math.sin(a)
        z = P(col, action.row_at(rows, col))[1]
        c = min(mm(0.6), h * 0.4)
        rings.append([(x, y, z + dz) for x, dz in ((-h, mm(4)), (h, mm(4)), (h, -mm(0.8)), (h - c, -mm(1.3)), (c - h, -mm(1.3)), (-h, -mm(0.8)))])
    mesh.loft(bm, rings)


def _latch_cut(bm):
    y0, y1 = P(531, 50)[0], P(470, 50)[0]
    mesh.box(bm, (-mm(2.0), y0, P(500, 60)[1]), (mm(2.0), y1, P(531, 51.0)[1] + mm(1.0)))


def build(barrel_ob):
    made("Handle", _handle, shading.WOOD, 0.3, merge=mm(0.08), sharp=40, cut=_handle_cut)
    made("Forend", _forend, shading.WOOD, 0.3, (0.0, *PIN), merge=mm(0.08), sharp=40, parent=barrel_ob, first=(_bed, _knuckle), cut=_front)
    made("ForendIron", _iron, shading.ACTION, 0.25, (0.0, *PIN), segments=1, parent=barrel_ob, cut=_knuckle)
    made("ForendTip", _tip, shading.DARK, 0.3, (0.0, *PIN), merge=mm(0.08), sharp=40, parent=barrel_ob, first=(_bed,), cut=_tip_cut)
    made("ForendLatch", _latch, shading.DARK, 0.2, (0.0, *PIN), segments=1, parent=barrel_ob, cut=_latch_cut)
