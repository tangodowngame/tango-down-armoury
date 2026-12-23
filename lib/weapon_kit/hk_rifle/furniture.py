import bisect
import math

from .. import mesh
from ..mesh import mm_ as mm
from . import TURNED, placed, points

FORE_STEPS = (3, 1, 1, 1, 3)
CLIP = (846.0, 125.0)
_LAY = mesh.Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))

# half widths of the stock: under the crown, at the belly, over the toe line
HALVES = [(1541, 13.0, 18.2, 15.5), (1560, 12.8, 17.8, 14.8), (1585, 12.8, 17.0, 13.8),
          (1620, 13.6, 16.6, 13.2), (1700, 14.6, 17.4, 13.4), (1850, 15.8, 19.2, 14.4),
          (1966, 16.6, 20.4, 15.2)]
COLS = (1544, 1550, 1558, 1566, 1575, 1585, 1596, 1610, 1628, 1650, 1700, 1850, 1937, 1964)
STOCK_STEPS = (5, 3, 4)
SEAM = [(112, 1950), (130, 1954), (150, 1955.5), (180, 1954), (230, 1950), (290, 1947),
        (336, 1943)]
HEEL = [(112, 1968), (114, 1975), (117, 1981), (121, 1990), (127, 1997), (134, 1998.5), (150, 1994.5),
        (175, 1989), (200, 1986), (225, 1984), (250, 1983), (275, 1983.5), (300, 1985),
        (315, 1986), (328, 1983), (332, 1978), (335, 1970)]
BOW = mm(3.6)
PAD_GROW = mm(1.35)
SLING = (1742.0, 1815.0, 177.0, 229.0)
SLING_BAR = 1795.0
RIVETS = ((1916.0, 188.0), (1911.0, 254.0))


def at(table, x, k=1):
    xs = [p[0] for p in table]
    i = max(1, min(len(table) - 1, bisect.bisect_left(xs, x)))
    a, b = table[i - 1], table[i]
    return a[k] + (b[k] - a[k]) * min(1.0, max(0.0, (x - a[0]) / (b[0] - a[0])))


def _ring(y, side, steps):
    """A closed ring from the right-hand corners, bottom to top, mirrored to the left."""
    poly = side + [(-x, z, r) for x, z, r in reversed(side)]
    loop = mesh.fillet(poly, 0.0, steps=list(steps) + list(reversed(steps)))
    return [(x, y, z) for x, z in loop]


class Forend:
    """The slim plastic forend, in the gun's own picture. `floor` and `half` are tables of
    (col, row) and (col, half width in mm); below `belt` it is drawn in by `depth` mm, which
    fades out over the cols of `fade`."""

    def __init__(self, f, front, rear, top, belt, floor, half, fade, depth, cols):
        self.f, self.front, self.rear = f, front, rear
        self.top, self.belt, self.floor, self.half = top, belt, floor, half
        self.fade, self.depth, self.cols = fade, depth, cols

    def half_at(self, col):
        return mm(at(self.half, col))

    def floor_at(self, col):
        return self.f.Z(at(self.floor, col))

    def _side(self, col, inset=0.0):
        top, floor = self.f.Z(self.top) - inset, self.floor_at(col) + inset
        belt = self.f.Z(self.belt)
        w = self.half_at(col) - inset
        t = min(1.0, max(0.0, (col - self.fade[0]) / (self.fade[1] - self.fade[0])))
        cut = mm(0.25) + mm(self.depth) * (1 - t * t * (3 - 2 * t))
        low = w - cut
        return [(low - mm(1.6), floor, mm(9)), (low, belt - mm(4.5), mm(2.5)),
                (w, belt, mm(2.5)), (w + mm(0.4), (belt + top) / 2, mm(60)),
                (w - mm(1.6), top, mm(5.5))]

    def build(self, bm):
        step = placed((0, 0), (0, 0)).px(1) / self.f.px(1)

        def ring(col, inset=0.0, side=None):
            return _ring(self.f.Y(col), self._side(col if side is None else side, inset), FORE_STEPS)
        rings = [ring(self.front, mm(2.6)), ring(self.front + 0.8 * step, mm(1.2), self.front)]
        rings += [ring(c) for c in self.cols]
        rings += [ring(self.rear - 2 * step, mm(0.6), self.rear), ring(self.rear, mm(2.0))]
        mesh.loft(bm, rings)

    def vents(self, bm, vent, bolts):
        """The oval vent and the bolt holes along the floor."""
        floor = self.floor_at(vent[0])
        y0, y1 = self.f.Y(vent[0]), self.f.Y(vent[1])
        slot = [(-mm(3), y0, mm(2.9)), (mm(3), y0, mm(2.9)), (mm(3), y1, mm(2.9)),
                (-mm(3), y1, mm(2.9))]
        with mesh.transformed(bm, _LAY):
            mesh.prism(bm, mesh.fillet(slot, 0.0, 4), floor - mm(8), floor + mm(4))
        for col in bolts:
            y, z = self.f.Y(col), self.floor_at(col)
            mesh.cylinder(bm, (0, y, z - mm(3)), (0, y, z + mm(3)), mm(3.0), 14)


def clip_seat(bm, f, x):
    c, r = CLIP
    seat = points(f, [(c - 20, r - 17, 1), (c + 20, r - 17, 1), (c + 20, r + 17, 1),
                      (c - 20, r + 17, 1)])
    mesh.slab(bm, seat, x - mm(2.6), x + mm(6), mm(0.4), steps=1)


def clip(bm, f, x):
    """The sling stud's spring plate let into the forend's left side, at half width x."""
    c, r = CLIP
    plate = points(f, [(c - 16, r - 15, 1), (c + 6, r - 15, 3), (c + 14, r, 4),
                       (c + 6, r + 15, 3), (c - 16, r + 15, 1)])
    mesh.slab(bm, plate, x - mm(3.4), x + mm(0.6), mm(0.7), steps=1)
    y, z = f.P(c - 3, r - 2)
    mesh.lathe(bm, [(0, 0), (0, mm(5.0)), (mm(4.4), mm(5.0)), (mm(5.0), mm(4.4)),
                    (mm(5.0), mm(3.2)), (mm(3.0), mm(2.8)), (mm(3.0), 0)],
               (x - mm(0.5), y, z), (1, 0, 0), 14)


class Stock:
    """The fixed stock. `top` and `floor` are its side view in the G3's picture; a rifle's
    differs from the next only where it meets the end cap."""

    def __init__(self, f, top, floor):
        self.f, self.top, self.floor = f, top, floor

    def _side(self, col, grow=0.0):
        top, floor = self.f.Z(at(self.top, col)) + grow, self.f.Z(at(self.floor, col)) - grow
        ht, hb, hf = (mm(at(HALVES, col, k)) + grow for k in (1, 2, 3))
        belly = top - (top - floor) * 0.40
        return [(hf, floor, mm(11)), (hb, belly, mm(45)), (ht, top, mm(13.5))]

    def _ring(self, col, grow=0.0, at_col=None):
        return _ring(self.f.Y(col if at_col is None else at_col), self._side(col, grow),
                     STOCK_STEPS)

    def half_at(self, col, z, grow=0.0):
        pts = sorted((pz, x) for x, _, pz in self._ring(col, grow) if x > 0)
        return at(pts, z)

    def cap_edge(self, z):
        """The half width the end cap's rear edge comes out to."""
        return self.half_at(COLS[0], z, mm(0.9))

    def body(self, bm):
        first = COLS[0]
        rings = [self._ring(first, -mm(1.8), first - 8.0), self._ring(first, -mm(0.6), first - 2.0)]
        rings += [self._ring(c) for c in COLS]
        mesh.loft(bm, rings)

    def cuts(self, bm):
        """The left-hand sling opening: a shallow seat round a deep square pocket."""
        c0, c1, r0, r1 = SLING
        x = self.half_at((c0 + c1) / 2, self.f.Z(r0))
        seat = points(self.f, [(c0, r0 - 6, 1.5), (c1 + 6, r0 - 6, 1.5), (c1 + 6, r1 + 7, 1.5),
                               (c0, r1 + 7, 1.5)])
        mesh.slab(bm, seat, x - mm(3.0), x + mm(8), mm(0.8), steps=1)
        pocket = points(self.f, [(c0, r0, 1.5), (c1, r0, 1.5), (c1, r1, 1.5), (c0, r1, 1.5)])
        mesh.slab(bm, pocket, x - mm(17), x + mm(6), mm(1.0), steps=1)
        for at_rivet in RIVETS:
            y, z = self.f.P(*at_rivet)
            for side in (1, -1):
                mesh.cylinder(bm, (side * mm(8), y, z), (side * mm(30), y, z), mm(6.6), 14)

    def butt(self, bm):
        """Level rings up the pad: the heel's hollow in side view comes from HEEL, the hollow
        across it from BOW."""
        f, col = self.f, COLS[-1]
        top = f.Z(at(self.top, col)) + PAD_GROW
        floor = f.Z(at(self.floor, col)) - PAD_GROW
        zs = [floor + mm(d) for d in (0.0, 0.5, 1.6, 3.4, 6.0, 9.5)]
        n = 9
        zs += [floor + mm(9.5) + (top - floor - mm(20)) * k / n for k in range(1, n)]
        zs += [top - mm(d) for d in (10.5, 7.5, 5.0, 3.0, 1.5, 0.5, 0.0)]
        rings = []
        for z in zs:
            row = f.grip_row - z / f.px(1)
            level = min(max(z, floor + mm(0.02)), top - mm(0.02))
            h = max(mm(2.0), self.half_at(col, level, PAD_GROW))
            front, rear = f.Y(at(SEAM, row)), f.Y(at(HEEL, row)) + mm(0.9)
            r = min(mm(4.5), h * 0.6)
            across = []
            for k in range(4):
                a = math.pi / 2 * k / 3
                across.append((h - r + r * math.cos(a), rear - r + r * math.sin(a)))
            across.append(((h - r) * 0.5, rear))
            right = [(h, front)] + across
            ring = right + [(0.0, rear)] + [(-x, y) for x, y in reversed(right)]
            rings.append([(x, y - (BOW * (1 - min(1.0, abs(x) / h) ** 2) * min(1.0, h / mm(14))
                                   if y > rear - r * 1.01 else 0.0), z) for x, y in ring])
        mesh.loft(bm, rings)

    def fittings(self, bm):
        c0, c1, r0, r1 = SLING
        Y, Z = self.f.Y, self.f.Z
        x = self.half_at((c0 + c1) / 2, Z(r0)) - mm(7.5)
        mesh.cylinder(bm, (x, Y(SLING_BAR), Z(r0 - 4)), (x, Y(SLING_BAR), Z(r1 + 4)), mm(1.7), 10)
        for col, row in RIVETS:
            y, z = self.f.P(col, row)
            x = self.half_at(col, z)
            for side in (1, -1):
                mesh.lathe(bm, [(-mm(9), 0), (-mm(9), mm(5.6)), (-mm(1.5), mm(5.6)),
                                (-mm(1.5), mm(8.2)), (mm(1.0), mm(8.2)), (mm(1.8), mm(7.4)),
                                (mm(1.8), mm(5.6)), (mm(0.6), mm(4.7)), (-mm(8), mm(4.5)),
                                (-mm(8), 0)],
                           (side * x, y, z), (side, 0, 0), 12)

    def make(self, make, furniture, butt, steel):
        make("Stock", self.body, furniture, 0.6, segments=1, cut=self.cuts)
        make("ButtPlate", self.butt, butt, 0.2, segments=1)
        make("StockFittings", self.fittings, steel, 0.25, angle=TURNED)
