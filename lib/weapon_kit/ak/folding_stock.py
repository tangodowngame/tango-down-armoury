"""The solid plastic stock of the hundred series, which folds to the left on a pin at the receiver's rear
corner: its body with the long groove, the ribbed butt plate and its button, the hinge, and the latch that
shows in the receiver. Read off a side picture of an AK-103 in that picture's columns and rows, so a gun
gives a frame of the same scale that puts them where its own stock is."""
import math

from mathutils import Matrix, Vector

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import across, lerp_line, side_slab, stud
from .furniture import Stock

TOP = [(464.8, 109.4), (415, 109), (400, 111), (380, 113.8), (350, 118), (335, 119.2), (322, 118.8), (310, 116.6), (300, 113.6),
       (292, 111), (284, 109.6), (60, 108.2), (0, 108.2)]
FOOT = [(464.8, 186.4), (400, 197.6), (350, 205.6), (300, 214.4), (270, 220.4), (250, 226.4), (200, 242.8), (150, 259.4), (100, 276),
        (75, 282.6), (55, 288), (40, 290.8), (0, 291)]
# column, half width, squareness, how much narrower the comb is
SHAPE = [(464.8, 17.4, 8.0, 0.0), (432, 17.4, 8.0, 0.0), (414, 17.1, 5.0, 0.0), (390, 16.4, 3.4, 0.02), (335, 15.6, 2.8, 0.05),
         (285, 16.2, 2.7, 0.12), (150, 17.4, 2.7, 0.18), (20, 18.0, 2.9, 0.18)]
STATIONS = (464.8, 414, 398, 376, 352, 335, 320, 308, 298, 290, 280, 240, 200, 150, 100, 72, 50, 34)
# row, column: where the butt plate meets the stock, and its back
SEAM = [(108, 17.6), (130, 20.2), (150, 22.4), (175, 24.6), (200, 26.4), (225, 26.0), (250, 24.4), (275, 21.8), (291, 20.0)]
BACK = [(108, 10.4), (113, 8.4), (122, 8.0), (135, 9.4), (150, 11.6), (165, 14.2), (180, 16.0), (200, 17.2), (225, 17.0), (240, 15.8),
        (255, 13.6), (268, 11.4), (280, 10.0), (287, 10.4), (291, 12.4)]
RIB_ROWS = [128 + 8.4 * k for k in range(9)] + [240.6 + 8.4 * k for k in range(5)]
BUTTON_ROW = 220.6

GROOVE = ((94, 194), (280, 163))
GROOVE_R, GROOVE_DEEP = mm(6.0), mm(2.0)
SLIT = [(86, 257.4, 1.6), (127, 250.4, 1.6), (127, 257.4, 1.6), (86, 264.4, 1.6)]
CUP = (424, 151)
CUP_R = mm(6.4)
TONGUE_HOLE = ((-14.6, 134.0), (-4.4, 160.0))
TONGUE = ((-12.6, 138.0), (-6.4, 156.0))

# the opening in the receiver's right side that the stock's latch shows in
LATCH = [(471, 137, 1), (512, 136, 4.9), (512, 156, 4.9), (472, 157.6, 1)]
LATCH_INNER = [(472.2, 138.4, 0.8), (510.8, 137.4, 4.2), (510.8, 154.6, 4.2), (473.2, 156.2, 0.8)]
LATCH_HOLE = (502, 145.4)
RELEASE = (503.4, 147)
KNUCKLE = mm(4.2)


class FoldingStock:
    """`picture` is the frame, `receiver` the receiver's half width, `hinge` a point (x, y, z) on the pin
    and `lean` how far the pin leans back at the top. `lugs` are how far above and below that point the
    receiver's lugs begin and end, and `ahead` how many columns the pin stands forward of the AK-103's.
    `droop` turns the stock down at the butt, in degrees, and `length` stretches it, before it is put on
    the pin. `ribs` is how far the butt plate's ribs stand out, `hole` the radius of the latch's."""

    def __init__(self, picture, receiver, hinge, lean, lugs=(mm(7.4), mm(15.2)), ahead=0.0, droop=0.0, length=1.0, sides=(1, -1), groove=GROOVE,
                 ribs=mm(1.2), hole=mm(2.8)):
        self.picture, self.receiver, self.hinge, self.lugs, self.ahead = picture, receiver, hinge, lugs, ahead
        self.axis = (0.0, math.sin(lean), math.cos(lean))
        self.droop, self.length, self.sides = droop, length, sides
        self.groove, self.ribs, self.hole = groove, ribs, hole
        P, Y, Z = picture.P, picture.Y, picture.Z
        self.form = Stock([P(*p) for p in TOP], [P(*p) for p in FOOT], [(Y(c), mm(h), n, k) for c, h, n, k in SHAPE], 0.0, 32)
        self.P, self.Y, self.Z = P, Y, Z

    def pts(self, points):
        return [(*self.P(c, r), mm(k)) for c, r, k in points]

    def drooped(self, build):
        """The part's shape stretched and turned with the stock."""
        if not self.droop and self.length == 1.0:
            return build

        def turned(bm):
            at = (0.0, *self.P(464.8, 147))
            stretch = Matrix.Translation(at) @ Matrix.Diagonal((1.0, self.length, 1.0, 1.0)) @ Matrix.Translation(at).inverted()
            with mesh.transformed(bm, mesh.about(at, (1, 0, 0), self.droop) @ stretch):
                build(bm)
        return turned

    def rows(self, table, z):
        return self.Y(lerp_line(table, self.picture.grip_row - z / self.picture.px(1)))

    def body(self, bm):
        rings = [self.form.ring(self.Y(c)) for c in STATIONS]
        rings.append([(x, self.rows(SEAM, z), z) for x, _, z in self.form.ring(self.Y(20))])
        mesh.loft(bm, rings)

    def side_at(self, y, z):
        """How far the stock's side stands from the middle."""
        ring = sorted((p for p in self.form.ring(y) if p[0] >= -1e-6), key=lambda p: p[2])
        for a, b in zip(ring, ring[1:]):
            if a[2] <= z <= b[2] and b[2] > a[2]:
                return a[0] + (b[0] - a[0]) * (z - a[2]) / (b[2] - a[2])
        return 0.0

    def body_cuts(self, bm):
        r, deep = GROOVE_R, GROOVE_DEEP
        P, Y, Z = self.P, self.Y, self.Z
        for s in self.sides:
            a, b = (Vector((s * (self.side_at(*P(*p)) + r - deep), *P(*p))) for p in self.groove)
            n = (b - a).length
            ends = [(r * (1 - math.cos(t)), r * math.sin(t)) for t in (math.radians(d) for d in (0, 28, 50, 70, 90))]
            profile = [(t, q) for t, q in ends] + [(n - t, q) for t, q in reversed(ends)]
            mesh.lathe(bm, profile, a, (b - a).normalized(), 28)
        mesh.prism(bm, mesh.fillet(self.pts(SLIT), 0.0, 3), -mm(30), mm(30))
        across(bm, P(*CUP), CUP_R, -mm(13.6), -mm(24), 20)
        (x0, r0), (x1, r1) = TONGUE_HOLE
        mesh.box(bm, (mm(x0), Y(470), Z(r1)), (mm(x1), Y(446), Z(r0)))

    def plate(self, bm):
        """Follows the stock's end, its back hollowed to the shoulder and closed with strips from side to side."""
        ring = self.form.ring(self.Y(20))
        low, high = min(p[2] for p in ring), max(p[2] for p in ring)
        middle = (low + high) / 2

        def grown(by, back):
            k = by / mm(18.0)
            out = []
            for x, _, z in ring:
                t = z + by * (z - middle) / (high - middle)
                out.append((x * (1 + k), back(max(low, min(high, t))), t))
            return out
        seam, rear = (lambda z: self.rows(SEAM, z)), (lambda z: self.rows(BACK, z))
        rings = [grown(-mm(0.5), seam), grown(mm(0.3), lambda z: seam(z) + mm(0.7)), grown(mm(0.3), lambda z: rear(z) - mm(2.6)),
                 grown(-mm(0.5), lambda z: rear(z) - mm(0.8)), grown(-mm(2.4), rear)]
        vs = mesh.loft(bm, rings, cap=False)
        n = len(vs[0])
        for loop in (vs[0], vs[-1]):
            for k in range(n // 2):
                a, b, c, d = (loop[(n // 4 + i) % n] for i in (k, k + 1, -k - 1, -k))
                corners = list(dict.fromkeys((a, b, c, d)))
                if len(corners) > 2:
                    mesh._face(bm, corners)

    def plate_ribs(self, bm):
        for row in RIB_ROWS:
            z = self.Z(row)
            half = self.side_at(self.Y(20), z) - mm(4.4)
            y, h, out = self.rows(BACK, z), mm(1.4), self.ribs
            mesh.prism(bm, [(y - mm(1.4), z - h), (y + out, z - h * 0.6), (y + out, z + h * 0.6), (y - mm(1.4), z + h)], -half, half)

    def button(self, bm):
        y, z = self.rows(BACK, self.Z(BUTTON_ROW)), self.Z(BUTTON_ROW)
        mesh.lathe(bm, [(-mm(2), mm(6.3)), (mm(2.4), mm(6.3)), (mm(3.6), mm(5.4)), (mm(4.3), mm(3.4))], (0, y, z), (0, 1, 0), 16)

    def along(self, t):
        return Vector(self.hinge) + Vector(self.axis) * t

    def lug_plate(self, bm):
        """The hinge plate on the receiver, its two lugs and the pin through them."""
        half, k = self.receiver, self.ahead
        side_slab(bm, 1, self.pts([(476 + k, 114, 0), (510 + k, 114, 3), (514 + k, 126, 3), (514 + k, 168, 3), (510 + k, 178, 3), (476 + k, 178, 0)]),
                  half - mm(0.8), half + mm(1.4), mm(0.4))
        a, b = self.lugs
        front, back = self.Y(490 + k), self.Y(468.4 + k)
        for s in (1, -1):
            lo, hi = sorted((s * a, s * b))
            ends = [self.along(t) for t in (lo, hi)]
            mesh.lathe(bm, [(lo, KNUCKLE), (hi, KNUCKLE)], self.hinge, self.axis, 18)
            outline = [(back, ends[0].z), (back, ends[1].z), (front, ends[1].z), (front, ends[0].z)]
            mesh.prism(bm, outline, half - mm(1.9), self.hinge[0] + mm(2.6))
        for t, u in ((b, 1), (-b, -1)):
            mesh.lathe(bm, [(-mm(1), mm(2.4)), (mm(0.8), mm(2.4)), (mm(1.4), mm(1.6))], self.along(t), Vector(self.axis) * u, 12)
        for at in ((504 + k, 122), (504 + k, 170)):
            stud(bm, 1, half + mm(1.4), self.P(*at), mm(3.0), mm(1.25), 10)

    def knuckle(self, bm):
        """The stock's half of the hinge."""
        a = self.lugs[0] - mm(0.4)
        mesh.lathe(bm, [(-a, KNUCKLE), (a, KNUCKLE)], self.hinge, self.axis, 18)
        if self.ahead:
            # a strap back past the receiver's corner to the stock
            side_slab(bm, 1, self.pts([(460.6 + self.ahead, 137, 0), (460.6 + self.ahead, 157, 0), (447, 157, 2), (447, 137, 2)]),
                      self.receiver + mm(0.7), self.hinge[0] + mm(2.8), mm(0.6))
            side_slab(bm, 1, self.pts([(460.6, 139, 0), (460.6, 155, 0), (449, 155, 0), (449, 139, 0)]), mm(16.4), self.receiver + mm(1.4))
        else:
            side_slab(bm, 1, self.pts([(460.6, 137, 0), (460.6, 157, 0), (447, 157, 2), (447, 137, 2)]), mm(16.4),
                      self.hinge[0] + mm(2.8), mm(0.6))

    def release_at(self):
        return self.P(RELEASE[0] + self.ahead, RELEASE[1])

    def release(self, bm):
        """The button that lets the stock go."""
        x = self.receiver + mm(1.4)
        mesh.lathe(bm, [(-mm(1), mm(4.2)), (mm(1.8), mm(4.2)), (mm(2.4), mm(3.5)), (mm(2.6), mm(1.6))], (x, *self.release_at()), (1, 0, 0), 16)

    def tongue(self, bm):
        (x0, r0), (x1, r1) = TONGUE
        mesh.box(bm, (mm(x0), self.Y(468), self.Z(r1)), (mm(x1), self.Y(455), self.Z(r0)))

    def latch_opening(self, bm):
        """Cutter for the opening in the receiver."""
        half = self.receiver
        side_slab(bm, -1, self.pts(LATCH), half - mm(3.2), half + mm(4), segs=5)
        across(bm, self.P(*LATCH_HOLE), mm(4.1), -mm(9), -mm(16), 12)

    def latch(self, bm):
        side_slab(bm, -1, self.pts(LATCH_INNER), mm(13), self.receiver - mm(1.2), mm(0.4), segs=5)

    def latch_cuts(self, bm):
        across(bm, self.P(*LATCH_HOLE), self.hole, -mm(12), -mm(22), 14)
