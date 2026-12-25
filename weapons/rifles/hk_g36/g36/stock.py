"""The skeleton stock, which folds to the right on the receiver's hinge. The G36C's is the same
stock with a shorter rear window."""
from weapon_kit import mesh

from . import frame, shading
from .frame import K, R, made, mm, pts
from .receiver import STOCK_KNUCKLES, knuckle
from .shapes import side_slab, window

HALF = mm(13.2)
OUTLINE = [(2386, 281, 0), (2412, 294, 20), (2462, 311, 30),
           (2524, 325, 30), (2590, 331, 30), (2700, 334, 0), (3000, 339, 0), (3248, 338.5, 0.6),
           (3248, 885, 0.6), (3204, 875, 3), (3190, 824, 10), (3172, 775, 16),
           (3140, 725, 20), (3096, 674, 24), (3040, 630, 26), (2968, 599, 26), (2780, 567, 0),
           (2660, 546, 20), (2386, 545, 0)]
SMALL = [(2460, 402, 6), (2660, 402, 6), (2660, 522, 6), (2460, 522, 6)]
BIG = [(2690, 367, 6), (3170, 372, 6), (3171, 543, 3), (3141, 547, 5), (3128, 566, 4),
       (3123, 599, 0.8), (2690, 519, 8)]
HOLE = (3160, 578)
PAD = [(3246, 342, 0.6), (3304, 330.5, 1), (3322, 338, 3), (3320, 372, 6), (3306, 520, 30),
       (3304, 640, 30), (3308, 760, 30), (3321, 884, 2), (3312, 898, 2.5), (3246, 884, 0.6)]
WINDOW_FRONT, WINDOW_REAR = 2720.0, 3110.0
SHORTER = mm(21.4)


class Stock:

    def __init__(self, tag, collection, shorter):
        self.tag, self.make, self.shorter = tag, made.into(collection), shorter

    def pts(self, points):
        return [(self._drawn_in(y), z, r) for y, z, r in pts(K, points)]

    def _drawn_in(self, y):
        a, b = K.Y(WINDOW_FRONT), K.Y(WINDOW_REAR)
        return y - self.shorter * min(1.0, max(0.0, (y - a) / (b - a)))

    def _body(self, bm):
        mesh.slab(bm, self.pts(OUTLINE), -HALF, HALF, mm(5.0), steps=2, segs=3)
        rings = []
        for c, half, top, foot in ((2314, 17.5, 255, 547), (2338, 17.5, 256, 547),
                                   (2372, 16.9, 272.5, 547), (2412, 15.4, 292, 547),
                                   (2434, 14.0, 302, 546), (2448, 12.0, 312.5, 539)):
            rings.append(mesh.rounded_rect(K.Y(c), mm(half), K.Z(foot), K.Z(top), mm(3), mm(5.5)))
        mesh.loft(bm, rings)
        for rows in STOCK_KNUCKLES:
            knuckle(bm, *rows, K.Y(2382), -mm(0.2))

    def _cuts(self, bm):
        for hole in (SMALL, BIG):
            window(bm, self.pts(hole), HALF, mm(1.3))
        y, z, _ = self.pts([(*HOLE, 0)])[0]
        mesh.cylinder(bm, (-mm(20), y, z), (mm(20), y, z), mm(3.7), 16)
        # room for the latch plate on the receiver, and for its own knuckles
        mesh.box(bm, (mm(14.95), K.Y(2300), K.Z(560)), (mm(30), K.Y(2394), K.Z(345)))
        for row0, row1 in ((120, 165), (215, 243), (288, 340)):
            z0, z1 = sorted((R.Z(row0), R.Z(row1)))
            mesh.box(bm, (-mm(34), K.Y(2262), z0 - mm(0.4)),
                     (-mm(10.6), frame.HINGE_Y + mm(11), z1 + mm(0.4)))

    def _button(self, bm):
        """The latch button, ribbed for the thumb."""
        plate = pts(K, [(2399, 404, 1), (2411, 408, 5), (2446, 446, 9), (2446, 470, 9),
                        (2408, 501, 3), (2399, 504, 1)])
        side_slab(bm, 1, plate, mm(10), mm(17.4), mm(1.2), 2)
        for k in range(4):
            c = 2405 + 9 * k
            a, b = 413 + 9 * k, 497 - 8 * k
            rib = pts(K, [(c, a, 0), (c + 4.5, a + 2, 0), (c + 4.5 + 4, b, 0), (c + 4, b, 0)])
            side_slab(bm, 1, rib, mm(16), mm(18.6), 0.0)

    def _pad(self, bm):
        mesh.slab(bm, self.pts(PAD), -mm(15.6), mm(15.6), mm(4.5), steps=2, segs=3)

    def build(self):
        make, tag = self.make, self.tag
        origin = (-frame.HINGE_X, frame.HINGE_Y, R.Z(230))
        stock = make("Stock" + tag, self._body, shading.POLYMER, 0.35, origin, segments=1,
                     cut=self._cuts)
        make("StockLatch" + tag, self._button, shading.POLYMER, 0.25,
             (mm(17.4), *K.P(2414, 455)), segments=1, parent=stock)
        make("ButtPad" + tag, self._pad, shading.RUBBER, 0.3, segments=1, parent=stock)


def build():
    Stock("", frame.STOCK_K, 0.0).build()
    Stock("C", frame.STOCK_C, SHORTER).build()
