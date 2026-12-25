"""The handguards with the barrel and the gas parts that show through their vents."""
import math

from mathutils import Vector

from weapon_kit import mesh

from . import frame, shading
from .frame import BORE_Z, C, K, made, mm, pts
from .shapes import between, both, ring, side_slab

GAS_Z = K.Z(333)
# the section, bottom to top: half width in mm and the row of the G36K's picture
SECTION = [(9.0, 524), (15.5, 523), (20.0, 516), (22.4, 502), (23.4, 484), (23.2, 474),
           (24.9, 465), (25.0, 437.5), (24.3, 401), (22.0, 362), (19.4, 325), (16.6, 297), (13.2, 283),
           (8.5, 277)]
REAR_TOP = 335
REAR_EDGE = [(335, 1312), (352, 1342), (470, 1408), (500, 1420), (524, 1400)]
LUG = [(1282, 482, 0), (1300, 500, 3), (1340, 523, 6), (1383, 544, 5), (1417, 541, 3),
       (1426, 501, 3), (1404, 474, 0)]
SLOT_ROWS = (313, 338)


class Front:
    """One length of front end. `f` is the picture its columns are read from; `nose` runs down
    the handguard's front edge as (row in K, col in f)."""

    def __init__(self, tag, collection, f, muzzle, barrel, nose, vents, bosses, stud, tube, hider):
        self.tag, self.make, self.f = tag, made.into(collection), f
        self.muzzle, self.barrel_length, self.nose = muzzle, barrel, nose
        self.vents, self.bosses, self.stud, self.tube = vents, bosses, stud, tube
        self.hider_length, self.neck, self.slot = hider
        self.nose_line = [(K.Z(r), f.Y(c)) for r, c in nose]

    def _guard(self, bm):
        def section(top=None, inset=0.0):
            out = []
            for x, r in SECTION:
                if top is not None and r < top:
                    x, r = between([(q, w) for w, q in SECTION], top) * r / top, top
                z = K.Z(r)
                out.append((mm(x) - inset, z + inset * (1 if z < BORE_Z else -1)))
            return out

        def nose(back):
            return lambda z: between(self.nose_line, z) + back

        def rear(ahead):
            line = [(K.Z(r), K.Y(c) - ahead) for r, c in REAR_EDGE]
            return lambda z: between(line, z)
        low = section(REAR_TOP)
        rings = [ring(nose(0.0), section(inset=mm(2.6))), ring(nose(mm(0.7)), section(inset=mm(0.9))),
                 ring(nose(mm(2.4)), section()), ring(lambda z: K.Y(1034), section()),
                 ring(lambda z: K.Y(1039), low), ring(rear(mm(0.8)), low),
                 ring(rear(0.0), [(x - mm(0.8), z - (mm(0.6) if z > K.Z(340) else 0))
                                  for x, z in low])]
        mesh.loft(bm, rings)
        mesh.slab(bm, pts(K, LUG), -mm(26), mm(26), mm(1.4), steps=1, segs=2)
        for c in self.bosses:
            both(bm, lambda b, s, at=(self.f.Y(c), K.Z(430)): self._boss(b, s, at))
        c = self.stud
        foot = [(c - 9.6, 520), (c + 9.6, 520), (c + 7.2, 536), (c - 7.2, 536)]
        mesh.slab(bm, [(self.f.Y(self.stud) + mm(a - c), K.Z(r), mm(0.6)) for a, r in foot],
                  -mm(8), mm(8), mm(0.8), steps=1)

    @staticmethod
    def _boss(bm, side, at):
        mesh.lathe(bm, [(-mm(4), mm(8.0)), (mm(1.4), mm(8.0)), (mm(2.4), mm(5.4)), (mm(2.4), mm(2.8)),
                        (-mm(1.6), mm(2.8))], (side * mm(24.2), *at), (side, 0, 0), 12)

    def _guard_cuts(self, bm):
        r = (K.Z(SLOT_ROWS[0]) - K.Z(SLOT_ROWS[1])) / 2
        z = (K.Z(SLOT_ROWS[0]) + K.Z(SLOT_ROWS[1])) / 2
        for a, b in self.vents:
            y0, y1 = self.f.Y(a), self.f.Y(b)
            slot = mesh.fillet([(y0, z - r), (y1, z - r), (y1, z + r), (y0, z + r)], r * 0.9,
                               segs=2)
            mesh.prism(bm, slot, -mm(30), mm(30))
        y0, y1 = self.f.Y(self.vents[0][0]) - mm(1), K.Y(915)
        mesh.box(bm, (-mm(11), y0, K.Z(356)), (mm(11), y1, K.Z(296)))
        front = min(y for _, y in self.nose_line) - mm(5)
        mesh.cylinder(bm, (0, front, BORE_Z), (0, y0 + mm(20), BORE_Z), mm(11.5), 20)

    def _barrel(self, bm):
        end = self.muzzle + self.neck
        r, bore = mm(6.9), mm(2.85)
        mesh.lathe(bm, [(0, bore), (0, r - mm(0.8)), (mm(0.8), r), (mm(60), r), (mm(62), mm(7.6)),
                        (self.barrel_length, mm(7.6)), (self.barrel_length, bore)],
                   (0, end, BORE_Z), (0, 1, 0), 20, closed=True)

    def _gas(self, bm):
        """The gas cylinder, then the piston's return spring round its rod."""
        y0, y1, y2 = self.f.Y(self.tube[0]), self.f.Y(self.tube[1]), K.Y(918)
        r = mm(4.4)
        mesh.lathe(bm, [(0, 0), (0, r - mm(0.7)), (mm(0.7), r), (y1 - y0, r), (y1 - y0, mm(2.2)),
                        (y2 - y0, mm(2.2)), (y2 - y0, 0)], (0, y0, GAS_Z), (0, 1, 0), 10)
        pitch, prof = mm(4.0), []
        y = 0.0
        while y1 + mm(0.8) + y < y2 - pitch:
            prof += [(y, mm(2.6)), (y + mm(1.3), mm(4.3)), (y + mm(2.6), mm(2.6))]
            y += pitch
        mesh.lathe(bm, [(0, 0)] + prof + [(y, 0)], (0, y1 + mm(0.8), GAS_Z), (0, 1, 0), 7)

    def _hider(self, bm):
        n, r = self.hider_length, mm(10.7)
        flat = self.slot + mm(10)
        prof = [(mm(0.6), mm(6.4)), (0, mm(8.2)), (0, r - mm(1.6)), (mm(1.6), r),
                (flat, r), (flat + mm(0.5), r - mm(0.7)), (flat + mm(6), r - mm(0.7)),
                (flat + mm(6.6), r - mm(0.4)), (n - mm(6), r - mm(0.4)), (n - mm(5.6), r - mm(1.1)),
                (n - mm(4.4), r - mm(1.1)), (n - mm(4), r - mm(0.1)), (n - mm(0.6), r - mm(0.1)),
                (n, r - mm(0.8)), (n, mm(7.0)), (self.slot + mm(3), mm(7.0)),
                (self.slot + mm(2), mm(5.2)), (mm(3), mm(5.2))]
        mesh.lathe(bm, prof, (0, self.muzzle, BORE_Z), (0, 1, 0), 20, closed=True)

    def _hider_cuts(self, bm):
        """Four slots from the crown, each running out to a point."""
        y0, y1 = self.muzzle - mm(2), self.muzzle + self.slot
        for k in range(4):
            a = math.radians(45 + 90 * k)
            u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            c = Vector((0, 0, BORE_Z))
            rings = []
            for d in (mm(3.0), mm(14.0)):
                w = mm(2.1)
                line = [(y0, -w), (y1 - mm(9), -w), (y1, 0.0), (y1 - mm(9), w), (y0, w)]
                rings.append([tuple(c + u * d + v * s + Vector((0, y, 0))) for y, s in line])
            mesh.loft(bm, rings)

    def _sling(self, bm):
        """The sling mount: a bracket round the nose, its lug below and the ring through it."""
        at = between(self.nose_line, K.Z(500))

        def p(c, r, k=0.0):
            return (at + K.px(c - 340), K.Z(r), mm(k))
        cheek = [p(357, 489, 1), p(409, 489, 1), p(412, 528, 1), p(411, 548, 1), p(360, 548, 1)]
        both(bm, lambda b, s: side_slab(b, s, cheek, mm(15), mm(25.6), mm(1.2), 1))
        yoke = [p(363, 530), p(424, 530), p(424, 563, 3), p(366, 563, 3)]
        mesh.slab(bm, yoke, -mm(24.0), mm(24.0), mm(1.2), steps=1)
        lug = [p(368, 540), p(428, 540, 2), p(424, 628, 1), p(380, 628, 1), p(378, 600, 2)]
        mesh.slab(bm, lug, -mm(7.5), mm(7.5), mm(1.2), steps=1)
        y, z, _ = p(387, 575)
        loop = [Vector((mm(13) * math.cos(a), y, z + mm(1) + mm(7.6) * math.sin(a)))
                for a in (math.radians(-75 + 330 * k / 11) for k in range(12))]
        mesh.sweep(bm, loop, mm(1.7), 8)

    def build(self):
        tag, make = self.tag, self.make
        make("Handguard" + tag, self._guard, shading.POLYMER, 0.35, segments=1,
             cut=self._guard_cuts, merge=mm(0.15))
        make("Barrel" + tag, self._barrel, shading.STEEL, 0.3, angle=179.0)
        make("GasPiston" + tag, self._gas, shading.STEEL, 0.2, angle=179.0)
        make("FlashHider" + tag, self._hider, shading.CARRIER, 0.2,
             (0.0, self.muzzle, BORE_Z), angle=179.0, sharp=40, cut=self._hider_cuts)
        make("SlingMount" + tag, self._sling, shading.STEEL, 0.25, segments=1)


NOSE_K = [(277, 436), (281, 418), (288, 406), (300, 396), (360, 376), (420, 358), (480, 344),
          (500, 340), (515, 343), (524, 354)]
NOSE_C = [(277, 196), (281, 184), (288, 175), (300, 166), (360, 153), (420, 141), (480, 125),
          (500, 122), (515, 124), (524, 133)]
LONG = Front("", frame.FRONT_K, K, frame.MUZZLE_K, frame.BARREL_K, NOSE_K,
             ((434, 519), (556, 641), (680, 765), (804, 889)), (409, 738), 748, (478, 664),
             (mm(74.0), mm(57.0), mm(46.0)))
SHORT = Front("C", frame.FRONT_C, C, frame.MUZZLE_C, frame.BARREL_C, NOSE_C,
              ((203, 267), (299, 363)), (186, 455), 270, (137, 312),
              (mm(47.0), mm(33.0), mm(24.0)))


def build():
    LONG.build()
    SHORT.build()
