"""The two front ends: the SG 552's short one, and the SG 551's longer barrel and handguard."""
import math

from mathutils import Matrix

from weapon_kit import mesh
from weapon_kit.shapes import across, crease, lerp_line, side_slab, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, K, S, SPLIT_Z as SPLIT, Y, Z, made, mm, pts

BORE_R, BARREL_R = mm(2.85), mm(7.1)
TUBE_R = mm(8.6)
WALL = mm(2.6)
HOOD_Z = Z(24.7)
POST_Y = Y(1252)
# half the gas block's section: a collar round the gas tube with the barrel's below it, mm
BLOCK = [(0, 38.0), (5.4, 37.0), (10.2, 34.2), (13.7, 29.4), (14.9, 23.4), (14.1, 17.4), (12.0, 12.2), (10.9, 6.0),
         (10.9, -6.6), (9.0, -11.6), (5.0, -14.2), (0, -14.8)]


def _whole(half):
    return half + [(-x, z) for x, z in reversed(half) if x > 1e-9]


def _loft(bm, stations):
    """stations: (y, half section)"""
    mesh.loft(bm, [[(x, y, z) for x, z in _whole(h)] for y, h in stations])


class Front:

    def __init__(self, tag, collection, back):
        self.tag, self.make, self.back = tag, made.into(collection), back  # back: moved to the rear, from K

    def moved(self, bm):
        return mesh.transformed(bm, Matrix.Translation((0.0, self.back, 0.0)))

    def part(self, name, *args, **kw):
        return self.make(name + self.tag, *args, **kw)

    def _block(self, bm):
        def ring(inset):
            return [(max(0.0, mm(x) - inset * min(1, x)), BORE_Z + mm(z) - inset * (1 if z > 12 else -1)) for x, z in BLOCK]
        with self.moved(bm):
            _loft(bm, [(Y(c), ring(mm(i))) for c, i in ((1231, 1.0), (1232.8, 0), (1266, 0), (1268.2, 1.2))])
            for side in (1, -1):
                for (c, r), rad, x in (((1251, 104.6), 3.2, 11.6), ((1261.6, 137), 3.9, 10.6)):
                    at = K.P(c, r)
                    mesh.lathe(bm, [(-mm(4), mm(rad)), (mm(0.6), mm(rad)), (mm(1.2), mm(rad - 0.6)), (mm(1.2), mm(rad * 0.45)),
                                    (0, mm(rad * 0.4)), (0, 0)], (side * mm(x), *at), (side, 0, 0), 10)
                rib = pts([(1235, 81.4, 0), (1267, 81.4, 0), (1267, 86.4, 0), (1262, 89.5, 1.5), (1254, 89.5, 1.5), (1249, 86.4, 0), (1235, 86.4, 0)])
                side_slab(bm, side, rib, mm(12), mm(16.0), mm(0.6))
            # the lug for the sling
            lug = pts([(1242.4, 138, 0), (1257.4, 138, 0), (1257.4, 170.5, 2), (1254, 173, 2), (1244, 173, 2), (1241.4, 170.5, 2)])
            mesh.slab(bm, lug, -mm(5.6), mm(5.6), mm(0.9), steps=2)

    def _block_cuts(self, bm):
        with self.moved(bm):
            mesh.cylinder(bm, (-mm(9), *K.P(1248.8, 162.8)), (mm(9), *K.P(1248.8, 162.8)), mm(1.9), 14)
            for side in (1, -1):
                hole = pts([(1255.6, 105.6, 1), (1262.6, 105.6, 1), (1262.6, 111, 2), (1259, 116.6, 2), (1255.6, 111, 2)])
                side_slab(bm, side, hole, mm(7.5), mm(20))

    def _sight(self, bm):
        with self.moved(bm):
            turned(bm, [(Y(1265), mm(7.1)), (Y(1265), mm(8.2)), (Y(1264.4), mm(8.6)), (Y(1239.2), mm(8.6)), (Y(1238.6), mm(8.2)),
                        (Y(1238.6), mm(7.1))], HOOD_Z, 32, closed=True)
            mesh.slab(bm, pts([(1240.6, 37.2, 0), (1262.6, 37.2, 0), (1262.6, 63, 0), (1240.6, 63, 0)]), -mm(5.4), mm(5.4), mm(0.7), steps=1)
            mesh.lathe(bm, [(0, mm(2.4)), (mm(2.4), mm(2.2)), (mm(3.2), mm(1.0)), (HOOD_Z - Z(37.4), mm(0.75))],
                       (0, POST_Y, Z(37.4)), (0, 0, 1), 12)
            for side in (1, -1):
                mesh.lathe(bm, [(0, mm(6.4)), (mm(3.6), mm(6.4)), (mm(4.2), mm(5.8)), (mm(4.2), mm(2.5)), (mm(1.6), mm(2.3)), (mm(1.6), 0)],
                           (side * mm(5.0), *K.P(1254.6, 54.2)), (side, 0, 0), 16)
            across(bm, K.P(1243, 43.6), mm(1.2), -mm(6.6), mm(6.6), 10, 0.0)
            # the night post's lever, folded down behind the hood
            mesh.slab(bm, pts([(1241, 40, 0), (1241, 48, 0), (1236.6, 47, 0.6), (1233.8, 36, 0.8), (1235.6, 30, 1), (1238, 33, 0.5)]),
                      -mm(4.2), mm(4.2), mm(0.4), steps=1)

    def _nut(self, bm):
        """The gas valve's knurled ring and its flat tab, which is shorter on the SG 552."""
        with self.moved(bm):
            segs, rings = 32, []
            for c, r, knurl in ((1267, 13.2, 0), (1269.6, 13.2, 0), (1269.8, 14.0, 0), (1270.8, 14.7, 1), (1279.6, 14.7, 1), (1281, 13.8, 0),
                                (1281, 7.0, 0), (1279.4, 6.6, 0)):
                rings.append([(mm(r - (0.4 if knurl and k % 2 else 0)) * math.cos(2 * math.pi * k / segs), Y(c),
                               GAS_Z + mm(r - (0.4 if knurl and k % 2 else 0)) * math.sin(2 * math.pi * k / segs)) for k in range(segs)])
            mesh.loft(bm, rings)
            if self.tag:
                tab = [(1276, 74.4, 0), (1303, 74.4, 0.6), (1303, 79, 0), (1298.6, 79, 0.4), (1298.6, 87.4, 0.4), (1303, 87.4, 0), (1303, 92, 0.6), (1276, 92, 0)]
            else:
                tab = [(1276, 75.6, 0), (1297.4, 75.6, 1), (1297.4, 90.6, 1), (1276, 90.6, 0)]
            with mesh.material(1):
                mesh.slab(bm, pts(tab), -mm(1.7), mm(1.7), mm(0.3), steps=1)

    def _nut_cuts(self, bm):
        with self.moved(bm):
            c = K.P(1289.6 if self.tag else 1289.0, 83.2)
            with mesh.material(1):
                mesh.cylinder(bm, (-mm(6), *c), (mm(6), *c), mm(3.7), 18)

    def _barrel(self, bm):
        block = Y(1231) + self.back
        y0 = frame.BREECH_Y
        line = [(y0, BORE_R), (y0, mm(9.6)), (Y(845), mm(9.6)), (Y(851), mm(8.2)), (block + mm(8), mm(8.2)), (block + mm(3), BARREL_R),
                (self.muzzle, BARREL_R), (self.muzzle, BORE_R)]
        turned(bm, line, BORE_Z, 24, closed=True)

    def _tube(self, bm):
        turned(bm, [(Y(800), TUBE_R), (Y(1234) + self.back, TUBE_R)], GAS_Z, 20)

    def build(self):
        steel, black = shading.RECEIVER, shading.PHOSPHATE
        crease(self.part("Barrel", self._barrel, shading.BARREL, 0.1, angle=179, segments=1), 30)
        crease(self.part("GasTube", self._tube, shading.BARREL, 0.1, angle=179, segments=1), 30)
        self.part("GasBlock", self._block, steel, 0.1, angle=179, sharp=34, segments=1, cut=self._block_cuts)
        self.part("FrontSight", self._sight, steel, 0.1, angle=179, sharp=34, segments=1)
        self.part("GasValve", self._nut, [black, shading.BRIGHT], 0.1, angle=179, sharp=34, segments=1, cut=self._nut_cuts)
        self.part("FlashHider", self._hider, shading.BARREL, 0.1, angle=179, sharp=34, segments=1, cut=self._hider_cuts)
        self.part("Handguard", self._guard, shading.POLYMER, 0.1, angle=179, sharp=34, segments=1, first=(self._hollow,), cut=self._guard_cuts)

    def _around(self, bm, angles, cut):
        for a in angles:
            with mesh.transformed(bm, mesh.about((0, 0, BORE_Z), (0, 1, 0), a)):
                cut(bm)


def _upper(top, half, split):
    k = half / mm(23.4)
    return [(0, top)] + [(mm(x) * k, top - mm(d)) for x, d in ((8.0, 0.3), (13.4, 2.0), (17.6, 5.6), (20.3, 11), (21.9, 19))] + \
        [(half, split + mm(0.9))]


class Short(Front):
    """S columns and rows. The SG 552's: a flat-sided guard with a row of round holes."""

    HOLES = ((652.6, 50), (667.6, 58.5), (682.8, 50), (698, 58.5), (713, 50))
    POCKETS = [631 + 9.1 * k for k in range(11)]
    SLOT, PRONGS = mm(33.0), (-25.0, 95.0, 215.0)
    muzzle = frame.BREECH_Y - frame.BARREL_552
    FOOT = [(550, 118.4), (640, 113.6), (733, 110.4)]
    HALF = mm(23.4)

    def _half(self, col, grow=0.0, top=39.2):
        h = self.HALF + grow
        bottom = S.Z(lerp_line(self.FOOT, col)) - grow
        ledge = S.Z(100.4)
        return _upper(S.Z(top) + grow, h, SPLIT) + [(h - mm(0.9), SPLIT + mm(0.5)), (h - mm(0.9), SPLIT - mm(0.5)), (h, SPLIT - mm(0.9)),
                                                    (h, ledge), (h - mm(2.4), ledge - mm(1.4)), (h - mm(3.4), ledge - mm(4.4)),
                                                    (h - mm(7.4), bottom + mm(0.6)), (h - mm(10.4), bottom), (0, bottom)]

    def _guard(self, bm):
        _loft(bm, [(S.Y(c), self._half(c)) for c in (552, 640, 734.6)])
        _loft(bm, [(S.Y(c), self._half(736, mm(g))) for c, g in ((733.4, 0.1), (734.0, 0.8), (738.8, 0.8), (739.6, 0.0))])
        for c in self.POCKETS:
            y, z = S.P(c + 8.2, lerp_line(self.FOOT, c + 8.2))
            mesh.box(bm, (-mm(11), y - mm(0.8), z - mm(0.7)), (mm(11), y + mm(0.8), z + mm(1.5)))
        for side in (1, -1):
            side_slab(bm, side, pts([(564.6, 86.8, 1.2), (574.2, 86.8, 1.2), (574.2, 96, 1.2), (564.6, 96, 1.2)], S), self.HALF - mm(1),
                      self.HALF + mm(1.3), mm(0.5))

    def _hollow(self, bm):
        _loft(bm, [(S.Y(c), [p for p in self._half(c, -WALL) if p[0] != self.HALF - WALL - mm(0.9)]) for c in (570, 640, 736.4)])

    def _guard_cuts(self, bm):
        rear = [(520, 10), (569.4, 10), (569.4, 39), (564.4, 52), (560, 78), (558, 90), (560, 100), (564.4, 119), (564.4, 150), (520, 150)]
        mesh.prism(bm, [S.P(*p) for p in rear], -mm(40), mm(40))
        for c, r in self.HOLES:
            mesh.cylinder(bm, (-mm(40), *S.P(c, r)), (mm(40), *S.P(c, r)), mm(4.7), 16)
        mesh.slab(bm, pts([(726.4, 44.4, 1), (732.4, 44.4, 0), (732.4, 55.6, 0), (726.4, 55.6, 1)], S), -mm(40), mm(40), 0.0)
        for side in (1, -1):
            side_slab(bm, side, pts([(579, 88.6, 0.6), (600, 88.6, 1), (600, 98.2, 1), (579, 98.2, 0.6)], S), self.HALF - mm(1.8), mm(40))

    def _hider(self, bm):
        m, k = frame.MUZZLE_552, mm(1)
        turned(bm, [(m, 6.0 * k), (m, 9.8 * k), (m + 0.6 * k, 10.4 * k), (m + 38.4 * k, 10.4 * k), (m + 42 * k, 9.9 * k),
                    (m + 47.6 * k, 7.9 * k), (m + 49.4 * k, 7.6 * k), (m + 49.4 * k, 6.0 * k)], BORE_Z, 32, closed=True)

    def _hider_cuts(self, bm):
        m, z, w = frame.MUZZLE_552, BORE_Z, mm(2.1)
        slot = [(m - mm(3), z - w, 0), (m + self.SLOT, z - w, w * 0.99), (m + self.SLOT, z + w, w * 0.99), (m - mm(3), z + w, 0)]
        self._around(bm, [180 + a for a in self.PRONGS], lambda b: mesh.slab(b, slot, mm(3), mm(16), 0.0, segs=4))


class Long(Front):
    """K columns and rows. The SG 551's: three long slots, and ribs right round its lower half."""

    TOP = [(800, 61.2), (1212, 61.2), (1230.5, 65.6)]
    FOOT = [(800, 181.5), (850, 179.6), (889, 177.4), (1100, 164.6), (1212, 158.4), (1230.5, 141)]
    HALF = [(800, 24.4), (846, 24.4), (890, 23.4), (1212, 23.4), (1230.5, 20.4)]
    SLOTS = ((1006, 1063.6), (1088, 1145.4), (1167, 1208))
    muzzle = Y(1311)

    def _half(self, col, grow=0.0):
        h = mm(lerp_line(self.HALF, col)) + grow
        bottom = Z(lerp_line(self.FOOT, col)) - grow
        z0 = SPLIT - mm(0.9)
        under = []
        for k in range(1, 7):
            a = math.pi / 2 * k / 6
            under.append((h * max(0.0, math.cos(a)) ** 0.84 if k < 6 else 0.0, z0 + (bottom - z0) * math.sin(a) ** 0.84))
        return _upper(Z(lerp_line(self.TOP, col)) + grow, h, SPLIT) + \
            [(h - mm(0.9), SPLIT + mm(0.5)), (h - mm(0.9), SPLIT - mm(0.5)), (h, z0)] + under

    def _guard(self, bm):
        _loft(bm, [(Y(c), self._half(c)) for c in (800, 846, 889, 1100, 1212, 1230.5)])
        mesh.slab(bm, pts([(806, 160, 0), (821, 192.6, 3), (838, 192.6, 5), (849, 180, 9), (862, 174, 0), (862, 160, 0)]), -mm(15.5), mm(15.5),
                  mm(5), steps=3)
        for side in (1, -1):
            side_slab(bm, side, pts([(812.4, 129, 1.6), (825.6, 129, 1.6), (825.6, 141, 1.6), (812.4, 141, 1.6)]), mm(21), mm(25.4), mm(0.6))

    def _hollow(self, bm):
        _loft(bm, [(Y(c), [p for p in self._half(c, -WALL) if not SPLIT - mm(0.6) < p[1] < SPLIT + mm(0.6)]) for c in (824, 1100, 1212, 1226)])

    def _guard_cuts(self, bm):
        rear = [(770, 30), (818.6, 30), (818.6, 61), (809.6, 80), (804, 106), (803, 120), (806.4, 141), (813.6, 170), (820.6, 192), (820.6, 220), (770, 220)]
        mesh.prism(bm, [K.P(*p) for p in rear], -mm(40), mm(40))
        for c0, c1 in self.SLOTS:
            mesh.slab(bm, pts([(c0, 66.4, 1), (c1, 66.4, 1), (c1, 83.6, 1), (c0, 83.6, 1)]), -mm(40), mm(40), 0.0, segs=2)
        for side in (1, -1):
            side_slab(bm, side, pts([(1133, 131.6, 1), (1217, 131.6, 1), (1213, 147, 2), (1133, 147, 2), (1124, 134, 1)]), mm(21.2), mm(40))

    def _hider(self, bm):
        m, k = frame.MUZZLE_551, mm(1)
        turned(bm, [(m, 6.2 * k), (m, 9.6 * k), (m + 0.8 * k, 10.4 * k), (Y(1310), 10.4 * k), (Y(1300), 8.3 * k), (Y(1299), 8.2 * k),
                    (Y(1299), 6.2 * k)], BORE_Z, 30, closed=True)

    def _hider_cuts(self, bm):
        z = BORE_Z
        y0, y1 = Y(1362), Y(1313)
        line = [(y0 + (y1 - y0) * t, z + s * mm(2.5) * math.sin(math.pi * t) ** 0.7) for s, ts in ((1, (0, .1, .25, .5, .75, .9, 1)), (-1, (.9, .75, .5, .25, .1)))
                for t in ts]
        self._around(bm, [30 + 60 * k for k in range(6)], lambda b: mesh.prism(b, line, mm(3), mm(16)))


SHORT = Short("", frame.FRONT_552, S.Y(765.2) - Y(1268.2))
LONG = Long("551", frame.FRONT_551, 0.0)


def build():
    SHORT.build()
    LONG.build()
