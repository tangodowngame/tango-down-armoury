"""The walnut: the thumbhole grip and butt in one piece, the cheek piece that wraps over the receiver on to its
left side, and the fore-end in two halves. Outlines are traced; widths are judged."""
import math

from mathutils import Vector

from weapon_kit import mesh, shapes
from weapon_kit.shapes import lerp_line, smooth

from . import frame, shading
from .frame import P, Y, Z, made, mm

# column, row, corner radius, edge radius (mm), clockwise from the top at the back
STOCK = [(71.4, 240.0, 0.8, 2.2), (502.6, 240.0, 0.8, 2.6), (502.6, 299.0, 2.0, 6.5), (492.4, 307.4, 7, 9.5), (484.4, 321.5, 8, 12.0), (481.6, 342.0, 20, 13.5), (478.4, 359.0, 20, 13.5), (471.0, 381.0, 12, 13.0),
         (468.8, 393.0, 8, 9.0), (473.2, 406.0, 1.6, 5.0), (466.0, 411.7, 1.6, 5.0), (430.0, 411.0, 40, 6.0), (392.0, 407.6, 20, 6.0), (379.4, 403.0, 2.6, 7.5), (375.0, 384.0, 12, 12.5), (368.0, 363.0, 25, 13.5),
         (357.0, 341.5, 25, 12.0), (343.0, 322.5, 25, 9.0), (325.0, 308.0, 25, 6.0), (300.0, 297.0, 25, 4.0), (270.0, 290.6, 25, 4.0), (245.0, 291.6, 18, 4.0), (224.0, 300.0, 18, 5.0), (205.0, 311.0, 25, 7.0),
         (184.0, 321.4, 14, 8.0), (170.0, 319.0, 14, 8.0), (155.0, 313.0, 12, 8.0), (141.0, 319.0, 12, 8.0), (127.0, 328.2, 8, 8.0), (116.0, 323.4, 8, 8.0), (108.0, 311.0, 12, 6.0), (96.0, 300.6, 6, 4.0),
         (74.0, 299.4, 1.6, 3.0), (71.2, 270.0, 60, 2.4)]
HOLE = [(366.0, 267.4, 7, 6.5), (400.0, 264.6, 40, 5.0), (447.0, 263.2, 12, 6.0), (455.0, 285.0, 12, 7.0), (427.0, 318.0, 60, 7.5), (406.5, 340.0, 11, 8.0), (385.0, 319.0, 60, 7.5), (359.0, 288.0, 11, 7.0)]
DISH, DISH_REACH = 3.6, mm(16.0)
CROWN, CROWN_REACH = 1.7, mm(24.0)  # how much thinner the grip is by its edges than in the middle
# half its width in mm down the butt and down the grip, by row
BUTT_HALF = [(240, 22.4), (262, 22.4), (285, 21.6), (305, 19.8), (330, 17.0)]
GRIP_HALF = [(240, 22.4), (256, 22.3), (275, 21.6), (295, 20.4), (315, 19.6), (340, 19.3), (412, 19.3)]
GRIP_FROM = (318.0, 372.0)

RIGHT_IN, LEFT_IN = frame.REAR_PLATE - 0.5, frame.REAR_PLATE - 0.6
# the cheek piece from behind: x in mm (left positive) and row
CHEEK = [(-RIGHT_IN, 150.6), (-22.0, 148.8), (-24.6, 146.6), (-26.0, 142.6), (-26.2, 136.0), (-25.2, 129.4), (-22.6, 124.0), (-18.0, 120.6), (-11.0, 119.2), (0.0, 118.8), (14.0, 119.0), (23.0, 120.6),
         (29.4, 124.6), (33.6, 131.0), (36.2, 140.0), (37.6, 155.0), (38.2, 178.0), (37.8, 198.0), (36.0, 213.0), (32.4, 225.0), (27.4, 233.6), (22.6, 237.6), (LEFT_IN, 237.6), (LEFT_IN, 150.6)]
CHEEK_COLS = (73.0, 381.4)
FAIR = [(376.0, 122.4, 15.6), (381.0, 120.2, 17.0), (386.0, 122.9, 16.4), (391.0, 126.1, 15.4), (395.5, 128.6, 14.0), (398.5, 130.2, 12.0)]  # column, top row, half width
CAP = (104.5, 10.0)

# the fore-end: its ends lean, so each is a line of (row, column); the upper half's top steps up at the receiver
SEAM = (245.7, 247.1)
UPPER_TOP = [(636.0, 228.2), (750.0, 227.4), (756.0, 225.6), (763.0, 223.0), (770.0, 222.0), (818.0, 221.2), (825.0, 218.8), (832.0, 213.4), (836.0, 208.6), (839.0, 206.8), (1290.0, 206.8)]
UPPER_REAR, UPPER_FRONT = [(206.8, 648.7), (245.7, 626.0)], [(206.8, 1275.4), (245.7, 1287.4)]
LOWER_FOOT = [(615.0, 290.2), (1290.0, 293.0)]
LOWER_REAR = [(247.1, 625.4), (258.0, 619.4), (266.0, 615.8), (272.0, 614.6), (278.0, 615.0), (283.0, 618.6), (290.2, 626.8), (293.0, 630.0)]
LOWER_FRONT = [(247.1, 1287.8), (258.0, 1291.4), (266.0, 1293.2), (274.0, 1293.6), (281.0, 1292.4), (286.0, 1289.4), (293.0, 1282.4)]
FORE_HALF = [(206, 21.6), (216, 22.9), (227, 23.8), (247, 24.6), (254, 24.9), (262, 24.7), (270, 23.9), (278, 22.6), (286, 20.8), (293, 18.8)]
FORE_HOLES = (831.0, 1083.0)


class Outline:
    """An outline for `shapes.board` whose edges may be rounded further than its corners: the corners are moved
    first and filleted afterwards, so that nothing folds over. `side` is 1 for the wood's edge, -1 for a hole."""

    def __init__(self, line, side, longest, segs=4):
        self.corners = [P(*p[:2]) for p in line]
        self.radii = [mm(p[2]) for p in line]
        self.steps = mesh.fillet_steps(self.corners, segs)
        moved = mesh.offset(self.corners, side * mm(1))
        self.into = [(Vector(m) - Vector(p)) / mm(1) for p, m in zip(self.corners, moved)]
        turn = 1.0 if mesh.area(self.corners) > 0 else -1.0
        n, self.bulges = len(line), []
        for i in range(n):
            a, b, c = (Vector(self.corners[(i + k) % n]) for k in (-1, 0, 1))
            self.bulges.append((b - a).cross(c - b) * turn * side > 0)
        flat = self._fillet([0.0] * n)
        self.pieces = [max(1, math.ceil((Vector(b) - Vector(a)).length / mm(longest))) for a, b in zip(flat, flat[1:] + flat[:1])]
        edge, self.home = [], []
        for p, r, k in zip(line, self.radii, self.steps):
            count = k + 1 if r > 0 and k else 1
            self.home.append(len(edge) + count // 2)
            edge += [mm(p[3])] * count
        self.at = self._divide(flat)
        starts = [sum(self.pieces[:i]) for i in range(len(flat))]
        self.home = [starts[h] for h in self.home]
        self.edge = [u + (v - u) * k / m for u, v, m in zip(edge, edge[1:] + edge[:1], self.pieces) for k in range(m)]

    def _fillet(self, insets):
        poly = []
        for p, d, r, i, out, k in zip(self.corners, self.into, self.radii, insets, self.bulges, self.steps):
            q = Vector(p) + d * i
            poly.append((*q, 0.0 if r <= 0 or not k else max(r - i, mm(0.12)) if out else r + i))
        return mesh.fillet(poly, 0.0, steps=self.steps)

    def _divide(self, line):
        return [tuple(Vector(a).lerp(Vector(b), k / m)) for a, b, m in zip(line, line[1:] + line[:1], self.pieces) for k in range(m)]

    def ring(self, insets):
        return self._divide(self._fillet([insets[h] for h in self.home]))


def _pixels(y, z):
    f = frame.FRAME
    return f.grip_col - y / f.px(1), f.grip_row - z / f.px(1)


def _grid(line, step):
    cols, rows = [p[0] for p in line], [p[1] for p in line]
    k = step / frame.FRAME.mm_per_px
    c, out, odd = min(cols) + k / 2, [], 0
    while c < max(cols):
        r = min(rows) + k * (0.25 + 0.5 * odd)
        while r < max(rows):
            out.append(P(c, r))
            r += k
        c, odd = c + k * 0.87, 1 - odd
    return out


def _stock(bm):
    outer = Outline(STOCK, 1, 13, 9)
    hole = Outline(HOLE, -1, 9, 9)
    edge_line = hole.at

    def half(side, y, z):
        c, r = _pixels(y, z)
        t = smooth((c - GRIP_FROM[0]) / (GRIP_FROM[1] - GRIP_FROM[0]))
        wide = lerp_line(BUTT_HALF, r) * (1 - t) + lerp_line(GRIP_HALF, r) * t
        d = 0.0 if shapes.inside(edge_line, (y, z)) else shapes.edge_distance(edge_line, (y, z))
        near = t * smooth((r - 285.0) / 45.0)
        if near:
            wide -= CROWN * near * (1 - smooth(shapes.edge_distance(outer.at, (y, z)) / CROWN_REACH))
        keep = smooth((r - 241.0) / 21.0)  # the ledge along the top stays straight
        return mm(wide - DISH * keep * (1 - smooth(d / DISH_REACH)))

    middle = P(312.0, 0.0)[0]
    grid = [p for p in _grid(STOCK, 11.0) if p[0] > middle] + [p for p in _grid(STOCK, 5.6) if p[0] < middle - mm(3)]
    shapes.board(bm, outer, [hole], half, lambda side, y, z, r: r, grid, steps=5)


def _stock_well(bm):
    a, b = frame.WELL
    mesh.box(bm, (-mm(frame.WELL_HALF), Y(b), Z(356)), (mm(frame.WELL_HALF), Y(a), Z(230)))


def _stock_cuts(bm):
    # room for the magazine's catch, and for the butt's lower rod
    mesh.box(bm, (-mm(7.2), Y(frame.WELL[0] + 3), Z(330)), (mm(7.2), Y(217.0), Z(276)))
    mesh.cylinder(bm, (0, Y(60), Z(309.6)), (0, Y(141), Z(309.6)), mm(4.5), 16)


def _cheek(bm):
    c0, c1 = CHEEK_COLS
    line = [(mm(x), Z(r)) for x, r in CHEEK]
    rings = []
    for c, inset in ((c0, 2.6), (c0 + 1.0, 1.1), (c0 + 2.8, 0.25), (c0 + 5.2, 0.0), (c1 - 6.4, 0.0), (c1 - 3.2, 0.35), (c1 - 1.2, 1.3), (c1, 2.8)):
        moved = mesh.offset(line, mm(inset)) if inset else line
        rings.append([(x, Y(c), z) for x, z in moved])
    mesh.loft(bm, rings)
    rings = []
    for c, top, half in FAIR:
        z1, z0 = Z(top), Z(134.0)
        arc = [(mm(half) * math.copysign(abs(math.cos(a)) ** 0.62, math.cos(a)), z0 + (z1 - z0) * math.sin(a) ** 0.62) for a in (math.pi * k / 14 for k in range(15))]
        rings.append([(x, Y(c), z) for x, z in arc])
    mesh.loft(bm, rings)


def _cap(bm):
    """The black cap over the hole in the cheek piece's top."""
    c, r = CAP
    mesh.lathe(bm, [(-mm(3), mm(r - 0.4)), (mm(0.2), mm(r)), (mm(1.0), mm(r - 0.4)), (mm(1.9), mm(r - 2.6)), (mm(2.3), mm(r - 6)), (mm(2.4), 0.0)], (0, Y(c), Z(119.2)), (0, 0, 1), 28)


def _fore_section(top, foot, over, under, inset):
    """Half the section from its foot to its top, (x, row): `over` and `under` are the edges' roundings in mm."""
    k = frame.FRAME.mm_per_px
    out = []
    for corner, radius, turn in ((foot, under, -1), (top, over, 1)):
        for i in range(5):
            a = math.pi / 2 * (i / 4 if turn > 0 else 1 - i / 4)
            row = corner + turn * radius * (1 - math.sin(a)) / k
            out.append((lerp_line(FORE_HALF, row) - radius * (1 - math.cos(a)), row))
        if turn < 0:
            out += [(lerp_line(FORE_HALF, row), row) for row in (foot + (top - foot) * t for t in (0.3, 0.42, 0.56, 0.7, 0.84)) if foot - under / k > row + 1 and row - 1 > top + over / k]
    middle = (top + foot) / 2
    draw = 1 - inset / k / abs(foot - middle)
    return [(x - inset, middle + (r - middle) * draw) for x, r in out]


def _fore_half(bm, top, foot, rear, front, over, under, stations=()):
    """Rings along the fore-end, each leaning with whichever end it stands by; both ends are closed straight across."""
    rings = []
    ends = ((2.4, 0.0), (0.8, 0.45), (0.2, 1.3), (0.0, 2.8))  # inset, distance from the end in mm
    k = frame.FRAME.mm_per_px

    def ring(col_of, inset):
        side = []
        for i in range(len(_fore_section(top(700.0), foot(700.0), over, under, 0.0))):
            c = col_of(240.0)
            for _ in range(3):
                x, row = _fore_section(top(c), foot(c), over, under, inset)[i]
                c = col_of(row)
            side.append((mm(x), Y(c), Z(row)))
        rings.append(side + [(-x, y, z) for x, y, z in reversed(side)])

    for inset, back in ends:
        ring(lambda row: lerp_line(rear, row) + back / k, inset)
    for c in stations:
        ring(lambda row: c, 0.0)
    for inset, back in reversed(ends):
        ring(lambda row: lerp_line(front, row) - back / k, inset)
    vs = mesh.loft(bm, rings, cap=False)
    n = len(vs[0])
    for loop in (vs[0], vs[-1]):
        for i in range(n // 2 - 1):
            mesh._face(bm, (loop[i], loop[i + 1], loop[n - 2 - i], loop[n - 1 - i]))


def _forend(bm):
    _fore_half(bm, lambda c: lerp_line(UPPER_TOP, c), lambda c: SEAM[0], UPPER_REAR, UPPER_FRONT, 2.4, 0.9, [c for c, _ in UPPER_TOP[1:-1]])
    _fore_half(bm, lambda c: SEAM[1], lambda c: lerp_line(LOWER_FOOT, c), LOWER_REAR, LOWER_FRONT, 0.9, 6.4)
    # what closes the seam between the halves
    mesh.box(bm, (-mm(21), Y(1276), Z(252)), (mm(21), Y(640), Z(241)))


def _forend_cuts(bm):
    for c in FORE_HOLES:
        mesh.cylinder(bm, (0, Y(c), Z(300)), (0, Y(c), Z(281.0)), mm(4.4), 16)


def _forend_screws(bm):
    for c in FORE_HOLES:
        mesh.lathe(bm, [(-mm(3.4), mm(4.2)), (mm(1.6), mm(4.2)), (mm(2.0), mm(3.8)), (mm(2.0), mm(1.8)), (mm(0.6), mm(1.6)), (mm(0.6), 0.0)], (0, Y(c), Z(284.8)), (0, 0, -1), 14)


def build():
    made("Stock", _stock, shading.WOOD, 0.3, angle=179, sharp=46, segments=1, first=(_stock_well,), cut=_stock_cuts)
    shapes.crease(made("CheekPiece", _cheek, shading.WOOD, 0.3, angle=179, segments=1), 46)
    made("Forend", _forend, shading.WOOD, 0.3, angle=179, sharp=46, segments=1, cut=_forend_cuts)
    shapes.crease(made("CheekCap", _cap, shading.STEEL, 0.2, angle=179, segments=1), 34)
    shapes.crease(made("ForendScrews", _forend_screws, shading.SCREWS, 0.2, angle=179, segments=1), 34)
