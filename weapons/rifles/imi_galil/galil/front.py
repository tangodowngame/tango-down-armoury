"""The two front ends: the SAR's short barrel in its plastic guard, and the ARM's long one in wood."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.shapes import crease, lerp_line, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, P, Y, Z, line, made, mm, pts

BORE = mm(2.85)
TUBE_R = mm(9.4)
SCREW_R = mm(3.7)
WEB = [(857.4, 78, 0), (857.4, 65.6, 2), (862, 62.6, 1), (863.6, 52, 0), (877.4, 52, 0), (877.4, 62.6, 3), (892.4, 71.4, 2), (892.4, 78, 0)]
HEAD = [(863.4, 55, 0), (863.4, 37.6, 0.8), (882.4, 37.6, 6.9), (890.8, 37.6, 6.9), (890.8, 54.4, 6.9), (878, 54.4, 1.5), (876, 55, 0)]
HEAD_HALF = mm(9.0)
SCREW = P(882.6, 46.0)
RAIL = [(838.4, 86, 0), (898.2, 86, 0), (898.2, 95, 0.8), (838.4, 95, 0.8)]
LUG = [(850.2, 92, 0), (850.2, 102.6, 1.4), (846.6, 105.6, 1), (837.6, 105.6, 0), (837.6, 109.6, 1.2), (830, 109.6, 1.2), (830, 98.6, 2.6), (835, 95.4, 1.6),
       (838.6, 95.4, 0), (838.6, 92, 0)]
SIGHT = [(861.4, 39, 0), (861.4, 32.4, 1), (857.6, 30.4, 0.6), (854.2, 30.4, 0.6), (854.2, 22.6, 1.4), (858.2, 20.8, 1.2), (863, 21.6, 0), (880.4, 21.6, 0),
         (880.4, 39, 0)]
LEAF = [(855.6, 28, 0), (859, 28, 0), (859, 39.6, 0.4), (855.6, 39.6, 0.4)]
HOOD_ROW, HOOD_R, HOOD_IN = 13.2, mm(9.5), mm(7.7)


class Front:
    """Everything ahead of the receiver. `ahead` is how far forward of the SAR's the gas block stands."""

    def __init__(self, tag, collection, ahead, muzzle):
        self.tag, self.make, self.ahead, self.muzzle = tag, made.into(collection), ahead, muzzle

    def part(self, name, *args, **kw):
        return self.make(name + self.tag, *args, **kw)

    def moved(self, bm):
        return mesh.transformed(bm, Matrix.Translation((0.0, -self.ahead, 0.0)))

    def _block(self, bm):
        with self.moved(bm):
            turned(bm, line([(898.4, 9.5), (897.4, 10.4), (839.4, 10.4), (838.4, 9.6)]), BORE_Z, 28)
            mesh.slab(bm, pts(WEB), -mm(6.6), mm(6.6), mm(1.6), steps=2, segs=3)
            mesh.slab(bm, pts(HEAD), -HEAD_HALF, HEAD_HALF, mm(1.0), steps=1, segs=5)
            mesh.slab(bm, pts(RAIL), -mm(5.6), mm(5.6), mm(0.6), steps=1)
            mesh.slab(bm, pts(LUG), -mm(4.4), mm(4.4), mm(0.7), steps=1)
            for s in (1, -1):
                for c in (852.6, 888.2):
                    side_slab(bm, s, pts([(c - 3.4, 87.6, 0.6), (c + 3.4, 87.6, 0.6), (c + 3.4, 94.4, 0.6), (c - 3.4, 94.4, 0.6)]), mm(5), mm(7.4), mm(0.6))

    def _block_cuts(self, bm):
        with self.moved(bm):
            for s in (1, -1):
                for c in (852.6, 888.2):
                    mesh.cylinder(bm, (s * mm(6.4), *P(c, 91)), (s * mm(9), *P(c, 91)), mm(1.5), 10)
                mesh.cylinder(bm, (s * mm(8.0), *P(871, 45.8)), (s * mm(12), *P(871, 45.8)), mm(1.3), 10)
            mesh.cylinder(bm, (-mm(9), *P(834.4, 104.6)), (mm(9), *P(834.4, 104.6)), mm(1.4), 10)

    def _sight(self, bm):
        with self.moved(bm):
            mesh.slab(bm, pts(SIGHT), -mm(5.8), mm(5.8), mm(0.6), steps=1)
            mesh.slab(bm, pts(LEAF), -mm(3.6), mm(3.6), mm(0.4), steps=1)
            before = set(bm.verts)
            turned(bm, [(0.0, HOOD_IN), (0.0, HOOD_R - mm(0.5)), (mm(0.05), HOOD_R), (mm(0.95), HOOD_R), (mm(1.0), HOOD_R - mm(0.5)), (mm(1.0), HOOD_IN)],
                   Z(HOOD_ROW), 28, closed=True)
            for v in bm.verts:
                if v not in before:
                    # the hood's back leans, its front only a little
                    down = (v.co.z - Z(HOOD_ROW)) / HOOD_R
                    v.co.y = Y(883.2 + 0.9 * down) + (v.co.y / mm(1.0)) * (Y(864.4 + 2.6 * down) - Y(883.2 + 0.9 * down))
            mesh.lathe(bm, [(0, mm(2.6)), (mm(2.0), mm(2.4)), (mm(2.8), mm(1.2)), (Z(13.6) - Z(24), mm(0.95))], (0, Y(873), Z(24)), (0, 0, 1), 12)
            for s in (1, -1):
                mesh.lathe(bm, [(-mm(1), mm(1.6)), (mm(1.1), mm(1.6)), (mm(1.4), mm(1.2)), (mm(1.4), 0)], (s * mm(5.6), *P(857.8, 25.4)), (s, 0, 0), 12)

    def _screw(self, bm):
        with self.moved(bm):
            for s in (1, -1):
                mesh.lathe(bm, [(-mm(1), mm(6.0)), (mm(1.8), mm(6.0)), (mm(2.3), mm(5.5)), (mm(2.3), 0)], (s * HEAD_HALF, *SCREW), (s, 0, 0), 20)

    def _screw_cuts(self, bm):
        with self.moved(bm):
            for s in (1, -1):
                y, z = SCREW
                d = mm(5)
                slot = mesh.strip([(y - d, z + d), (y + d, z - d)], mm(1.3))
                side_slab(bm, s, [(*p, 0.0) for p in slot], HEAD_HALF + mm(1.2), HEAD_HALF + mm(4))

    def _barrel(self, bm):
        end = self.muzzle + frame.BARREL_END
        y0, y1 = Y(898.4) - self.ahead, Y(838.4) - self.ahead
        ak.barrel(bm, BORE_Z, [(end, mm(6.85)), ((y0 + y1) / 2, mm(6.85)), ((y0 + y1) / 2 + mm(1), mm(8.1)), (Y(819.4), mm(8.1)), (Y(819.0), mm(9.7)),
                               (Y(806), mm(9.7)), (Y(805), mm(8.6)), (frame.BREECH_Y, mm(8.6))], bore=BORE, segs=28)

    def _tube(self, bm):
        seam = Y(self.SEAM)
        turned(bm, [(Y(864.0) - self.ahead, TUBE_R - mm(0.2)), (seam, TUBE_R - mm(0.2)), (seam + mm(0.4), TUBE_R), (Y(612), TUBE_R)], GAS_Z, 28)

    def _tube_cuts(self, bm):
        ak.vents(bm, GAS_Z, TUBE_R, [Y(c) for c in self.VENTS], tilt=57.0, hole=mm(1.35))

    def _hider(self, bm):
        m = self.muzzle
        turned(bm, [(m + mm(d), mm(r)) for d, r in ((0, 5.6), (0, 8.6), (0.5, 9.6), (1.8, 10.5), (18.4, 10.6), (19.0, 10.3), (19.8, 10.3), (20.2, 11.3),
                                                    (26.8, 11.3), (27.4, 10.5), (44.4, 10.5), (46.4, 9.4), (48.2, 8.7), (48.2, 5.6))], BORE_Z, 28, closed=True)

    def _hider_cuts(self, bm):
        """Three pairs of vents at the front, and the seat of the spring that holds a grenade."""
        for a in (0, 120, 240):
            with mesh.transformed(bm, mesh.about((0, 0, BORE_Z), (0, 1, 0), a)):
                for d, r in ((5.4, 2.2), (11.4, 2.5)):
                    mesh.cylinder(bm, (0, self.muzzle + mm(d), BORE_Z + mm(4)), (0, self.muzzle + mm(d), BORE_Z + mm(14)), mm(r), 12)
        mesh.box(bm, (-mm(20), self.muzzle + mm(31.6), BORE_Z + mm(1.8)), (-mm(8.8), self.muzzle + mm(39.4), BORE_Z + mm(20)))

    def _fittings(self, bm):
        """The steel collars the guard is held between, and the lever over the front one."""
        for ring in self.REAR, self.FRONT:
            mesh.loft(bm, [self.section(c, g, row) for c, g, row in ring])
        mesh.slab(bm, pts([(806, 75, 0), (806, 64.8, 0.6), (819.8, 64.8, 1), (819.8, 75, 0)]), -mm(4.6), mm(4.6), mm(0.6), steps=1)
        for s in (1, -1):
            mesh.lathe(bm, [(-mm(1), mm(2.3)), (mm(0.7), mm(2.3)), (mm(1.1), mm(1.9)), (mm(1.1), 0)], (s * mm(4.6), *P(815.4, 69)), (s, 0, 0), 12)

    def _fittings_cuts(self, bm):
        turned(bm, [(Y(812), TUBE_R + mm(0.3)), (Y(598), TUBE_R + mm(0.3))], GAS_Z, 28)
        turned(bm, [(Y(807.4), mm(9.2)), (Y(602), mm(9.2))], BORE_Z, 24)

    def _guard_hollow(self, bm):
        turned(bm, [(Y(820), TUBE_R + mm(0.45)), (Y(610), TUBE_R + mm(0.45))], GAS_Z, 28)
        turned(bm, [(Y(820), mm(9.2)), (Y(610), mm(9.2))], BORE_Z, 24)

    def _screw_holes(self, bm):
        for s in (1, -1):
            for c, r in self.SCREWS:
                x = self.half(c)
                mesh.cylinder(bm, (s * (x - mm(3.2)), *P(c, r)), (s * (x + mm(4)), *P(c, r)), SCREW_R + mm(0.45), 14)

    def _screws(self, bm):
        for s in (1, -1):
            for c, r in self.SCREWS:
                x = self.half(c) - mm(4)
                mesh.lathe(bm, [(0, SCREW_R), (mm(2.9), SCREW_R), (mm(3.3), SCREW_R - mm(0.5)), (mm(3.3), 0)], (s * x, *P(c, r)), (s, 0, 0), 12)

    def _screw_slots(self, bm):
        for s in (1, -1):
            for k, (c, r) in enumerate(self.SCREWS):
                x, (y, z) = self.half(c) - mm(4), P(c, r)
                a = 0.5 + 0.9 * k
                d = mm(5) * math.cos(a), mm(5) * math.sin(a)
                slot = mesh.strip([(y - d[0], z - d[1]), (y + d[0], z + d[1])], mm(1.0))
                side_slab(bm, s, [(*p, 0.0) for p in slot], x + mm(2.0), x + mm(6))

    def build(self):
        steel, bare = shading.STEEL, shading.BARREL
        crease(self.part("Barrel", self._barrel, bare, 0.1, angle=179, segments=1), 30)
        self.part("GasTube", self._tube, steel, 0.1, angle=179, sharp=32, segments=1, cut=self._tube_cuts)
        self.part("GasBlock", self._block, steel, 0.1, angle=179, sharp=34, segments=1, cut=self._block_cuts)
        crease(self.part("FrontSight", self._sight, steel, 0.1, angle=179, segments=1), 34)
        self.part("FrontSightScrew", self._screw, shading.CARRIER, 0.1, angle=179, sharp=34, segments=1, cut=self._screw_cuts)
        self.part("FlashHider", self._hider, bare, 0.1, angle=179, sharp=34, segments=1, cut=self._hider_cuts)
        self.part("GuardCollars", self._fittings, steel, 0.1, angle=179, sharp=34, segments=1, cut=self._fittings_cuts)
        self.part("GuardScrews", self._screws, steel, 0.1, angle=179, sharp=34, segments=1, cut=self._screw_slots)
        self.part("Handguard", self._guard, self.MATERIAL, 0.1, angle=179, sharp=40, segments=1, first=(self._guard_hollow, *self.firsts()),
                  cut=self._guard_cuts)

    def firsts(self):
        return ()


class Short(Front):
    """Black plastic: flat sides with a ribbed panel, swelling into a deep heel at the back."""

    MATERIAL = None
    SEAM, VENTS = 833.4, (806.8, 816.8, 826.8)
    SCREWS = ((651.6, 63.4), (651.6, 78.6), (783.4, 66.0), (783.4, 81.2))
    FOOT = [(612, 114.0), (626, 116.4), (633, 120.4), (640, 124.0), (645, 125.6), (651, 125.4), (658, 122.8), (668, 120.8), (690, 119.8), (795, 119.6), (820, 117)]
    KNEE = [(612, 104), (640, 109), (655, 108), (680, 102), (700, 97.6), (820, 96.6)]
    WIDE = [(612, 22.6), (640, 23.0), (700, 22.6), (796, 22.0), (820, 22.0)]
    STATIONS = ((625.6, 0.4), (626.4, 0.0), (633, 0), (640, 0), (645, 0), (651, 0), (658, 0), (668, 0), (682, 0), (700, 0), (740, 0), (790, 0), (795.4, 0.5), (797.8, 2.0), (799, 4.4))
    REAR = [(614.4, 0.6, None), (615.2, 1.3, None), (624.2, 1.3, None), (625.0, 0.6, None)]
    FRONT = [(799.4, -3.6, 104.6), (800.2, -3.0, 105.6), (806.8, -3.0, 105.6), (807.8, -3.6, 104.6)]
    TOP = 52.6
    PANEL = [(660.6, 40, 0), (666.6, 80, 0.4), (658.4, 82, 0.4), (658.4, 94.0, 0.4), (773, 94.0, 0.4), (773, 40, 0)]
    FINE = [(60.4 + 2.78 * k, 669.6, 763.6) for k in range(7)] + [(60.4 + 2.78 * k, 661.4, 770.6) for k in range(7, 12)]

    def half(self, c):
        return mm(lerp_line(self.WIDE, c))

    def section(self, c, grow=0.0, foot=None):
        g = mm(grow)
        h, top = self.half(c) + g, Z(self.TOP)
        bottom, knee = Z(foot or lerp_line(self.FOOT, c)) - g, Z(lerp_line(self.KNEE, c))
        side = [(mm(8), top), (h - mm(3.0), top), (h - mm(1.2), top - mm(0.7)), (h, top - mm(2.8)), (h, knee)]
        for k in range(1, 7):
            a = math.pi / 2 * k / 6
            side.append((h * max(0.0, math.cos(a)) ** 0.62, knee + (bottom - knee) * math.sin(a) ** 0.80))
        side.append((0.0, bottom))
        side[-2] = (h * 0.42, bottom)
        ring = side + [(-x, z) for x, z in reversed(side[:-1])]
        return [(x, Y(c), z) for x, z in ring]

    def _guard(self, bm):
        mesh.loft(bm, [self.section(c, -i) for c, i in self.STATIONS])

    def _panel(self, bm):
        for s in (1, -1):
            side_slab(bm, s, pts(self.PANEL), mm(21.4), mm(40))

    def firsts(self):
        return (self._panel,)

    def _guard_cuts(self, bm):
        self._screw_holes(bm)
        for s in (1, -1):
            for r, c0, c1 in self.FINE:
                z = Z(r)
                x0, x1 = s * mm(20.4), s * mm(23)
                w0, w1 = mm(0.35), mm(1.15)
                tri = [(x0, z - w0), (x0, z + w0), (x1, z + w1), (x1, z - w1)]
                mesh.extrude_y(bm, tri if s > 0 else tri[::-1], Y(c1), Y(c0))


class Long(Front):
    """Wood: deeper and wider, squared, with four long hollows down each side."""

    SEAM, VENTS = 870.0, (841.4, 851.0, 860.6)
    SCREWS = ((653.3, 69.4), (653.3, 85.2), (784.8, 71.4), (784.8, 86.8))
    FOOT = [(612, 130.0), (626, 130.6), (634, 130.4), (644, 129.0), (660, 128.4), (820, 127.6)]
    STATIONS = ((625.8, 0.8), (626.8, 0.0), (634, 0), (644, 0), (660, 0), (720, 0), (797.4, 0), (798.8, 0.7))
    REAR = [(614.4, 0.2, None), (615.2, 0.8, None), (624.2, 0.8, None), (625.0, 0.2, None)]
    FRONT = [(799.4, -5.0, 105.0), (800.2, -4.4, 105.8), (806.8, -4.4, 105.8), (807.8, -5.0, 105.0)]
    FLUTES = (75.6, 87.2, 98.8, 111.0)
    FLUTE = (669.0, 769.6)
    HALF, TOP = mm(25.6), 56.6

    def half(self, c):
        return self.HALF

    def section(self, c, grow=0.0, foot=None):
        g = mm(grow)
        return mesh.rounded_rect(Y(c), self.HALF + g, Z(foot or lerp_line(self.FOOT, c)) - g, Z(self.TOP) + g, mm(9.0), mm(3.0), corner=6)

    def _guard(self, bm):
        mesh.loft(bm, [self.section(c, -i) for c, i in self.STATIONS])

    def _guard_cuts(self, bm):
        self._screw_holes(bm)
        r, deep = mm(3.6), mm(2.1)
        y0, y1 = Y(self.FLUTE[1]), Y(self.FLUTE[0])
        for s in (1, -1):
            for row in self.FLUTES:
                ends = [(y0, r - deep), (y0 + mm(1.2), r - deep * 0.55), (y0 + mm(3.6), r - deep * 0.12), (y0 + mm(6), r)]
                turned(bm, ends + [(y1 + y0 - y, k) for y, k in reversed(ends)], Z(row), 18, x=s * (self.HALF - deep + r))


SHORT = Short("", frame.FRONT_SAR, 0.0, frame.MUZZLE_SAR)
LONG = Long("ARM", frame.FRONT_ARM, frame.BLOCK_AHEAD, frame.MUZZLE_ARM)
Short.MATERIAL, Long.MATERIAL = shading.POLYMER, shading.WOOD


def build():
    SHORT.build()
    LONG.build()
