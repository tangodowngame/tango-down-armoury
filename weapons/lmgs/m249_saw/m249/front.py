"""The gas cylinder in front of the receiver, and the ribbed handguard round its channel."""
from weapon_kit import mesh

from . import shading
from .frame import GUARD, K, L, made, mm, pts
from .shapes import along, hole

# K's rows; the front end hooks down behind the tripod bush
OUTLINE = [(1934, 541, 1), (2772, 541, 12), (2772, 690, 3), (2650, 690, 6), (2573, 706, 16),
           (2548, 752, 14), (2548, 868, 8), (1934, 874, 10)]
GROOVES = ((628, 1962, 2520), (700, 1950, 2464), (760, 1950, 2452), (820, 1950, 2444))
NOTCH = [(302, 95), (303, 101), (312, 110), (324, 116), (345, 118), (345, 95)]


def _collar(bm):
    """The cylinder and its spring collar. The bipod's yoke turned on it; without one it is plain."""
    along(bm, 674, [(2880, 15.4), (2902, 15.4), (2903, 16.0), (2908, 16.8), (2984, 16.8), (2990, 16.0),
                    (2992, 14.4), (2997, 14.4), (2998, 15.6), (3004, 15.6), (3006, 13.4), (3018, 13.4),
                    (3020, 15.6), (3028, 15.6), (3032, 14.0), (3040, 12.4)], 26, mm(7.2))


def _guard(bm):
    mesh.slab(bm, pts(OUTLINE), -GUARD, GUARD, mm(13.0), steps=3, segs=3)
    # narrower towards the top, by a straight taper that keeps the flanks flat
    for v in bm.verts:
        v.co.x *= 1.0 - 0.13 * (v.co.z - K.Z(800)) / (K.Z(541) - K.Z(800))
    # the rolled edge of the hook
    for s in (1, -1):
        line = [K.P(*p) for p in ((2768, 676), (2655, 676), (2578, 692), (2541, 742), (2535, 852))]
        smooth = mesh.fillet(line, mm(12), 5, closed=False)
        mesh.sweep(bm, [(s * mm(25.5), *p) for p in smooth], mm(4.4), 10)


def _guard_cuts(bm):
    hole(bm, 1900, 2800, 500, 746, -mm(22.7), mm(22.7))
    hole(bm, 2726, 2806, 494, 646, -mm(40), mm(40))
    notch = mesh.fillet([L.P(*p) for p in NOTCH], mm(5), 4)
    mesh.prism(bm, notch, 0, mm(45))
    for row, c0, c1 in GROOVES:
        for s in (1, -1):
            z = K.Z(row)
            x = GUARD * (1.0 - 0.13 * (z - K.Z(800)) / (K.Z(541) - K.Z(800)))
            y0, y1 = K.Y(c1), K.Y(c0)
            h, d = mm(1.7), mm(2.0)
            ring = [(s * (x - d), y0 + d, z - h / 3), (s * (x - d), y1 - d, z - h / 3),
                    (s * (x - d), y1 - d, z + h / 3), (s * (x - d), y0 + d, z + h / 3)]
            far = [(s * (x + d), y0 - d, z - h), (s * (x + d), y1 + d, z - h),
                   (s * (x + d), y1 + d, z + h), (s * (x + d), y0 - d, z + h)]
            mesh.loft(bm, [ring, far])


def build():
    made("GasCylinder", _collar, shading.BARREL, 0.2, angle=179.0)
    made("Handguard", _guard, shading.POLYMER, 0.35, segments=1, cut=_guard_cuts, merge=mm(0.15), sharp=40.0)
