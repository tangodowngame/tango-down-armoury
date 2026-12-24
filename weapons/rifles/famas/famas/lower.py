"""The lower housing: the fore-end with its finger scallops, the arch over the grip and the
column in front of the magazine."""
import bmesh

from weapon_kit import mesh

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts

HALF = frame.BODY_HALF
OUTLINE = pts((714.8, 283.4, 1.5), (884, 281.4), (1014, 281.0), (1174, 284.4), (1304, 291.5),
              (1504, 302.0), (1556, 304.4), (1589, 305.5, 0.6), (1587, 330, 10), (1572, 352, 7),
              (1550, 360.0, 6), (941, 360.6, 8), (900, 357.5, 20), (850, 350, 20), (800, 341.5, 15),
              (775, 339.5, 20), (742, 345, 20), (700, 364, 20), (672, 391, 20), (654, 424, 18),
              (642, 456.5, 1), (619.0, 460, 0.6), (603.5, 375.3, 0), (617, 382.2), (630, 384.2),
              (644, 382.0), (656.5, 375.8), (667, 364.8))
# laps into the stock's arm, so no light shows through the joint
TONGUE = [(662, 292), (722, 292), (722, 330), (690, 350), (672, 372), (655, 392), (628, 392),
          (628, 350), (662, 350)]
# closes the slit between the well plate and the column, in front of the magazine
SILL = [(610, 388), (645, 388), (640, 455), (610, 455)]
# each scallop's left foot, crown and right foot (columns) and the crown's row
SCALLOPS = ((1138, 1160, 1181, 331), (1212, 1249, 1277, 316), (1302, 1333, 1360, 319),
            (1392, 1421, 1443, 327), (1483, 1506, 1527, 331))
CORE = mm(12.0)
# the front of the magazine's way in, a little clear of the well in the stock
WELL, WELL_HALF = [(590, 300), (590, 490), (616.8, 490), (614.3, 300)], frame.WELL_HALF + mm(0.5)
# the rounded lower edge: column, bottom row, radius in mm. The rows sit just below the body's
# own line, and the last station is clear of the body so the rounding fades out
EDGE = ((1610, 360.1, 5.0), (980, 360.7, 5.0), (918, 359.2, 4.6), (890, 356.4, 4.2),
        (850, 350.2, 3.6), (800, 341.8, 2.6), (752, 351.0, 0.8))
TRIGGER_SLOT, SELECTOR_SLOT = (999, 1032), (1056, 1097)


def _body(bm):
    mesh.slab(bm, OUTLINE, -HALF, HALF, mm(0.8), steps=1, segs=4)
    mesh.prism(bm, [P(*p) for p in TONGUE], -mm(10), mm(10))
    mesh.prism(bm, [P(*p) for p in SILL], -mm(11), mm(11))


def _edge(bm):
    for side in (1, -1):
        rings = []
        for col, row, r in EDGE:
            x, z, r = HALF, Z(row), mm(r)
            ring = [(x + mm(3), z - mm(3)), (x + mm(3), z + r), (x + mm(0.02), z + r),
                    (x - r * 0.08, z + r * 0.6), (x - r * 0.29, z + r * 0.29),
                    (x - r * 0.6, z + r * 0.08), (x - r, z - mm(0.02)), (x - r, z - mm(3))]
            rings.append([(side * u, Y(col), v) for u, v in ring])
        mesh.loft(bm, rings)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])  # its faces twist as the arch rises


def _cuts(bm):
    mesh.prism(bm, [P(*p) for p in WELL], -WELL_HALF, WELL_HALF)
    for left, crown, right, row in SCALLOPS:
        notch = pts((left, 380), (left, 355, 5), (crown - 9, row, 4), (crown + 9, row, 4),
                    (right, 355, 5), (right, 380))
        for side in (1, -1):
            mesh.flared_cut(bm, notch, side * CORE, side * HALF, mm(2.2), past=mm(4), segs=3)
    for (c0, c1), half in ((TRIGGER_SLOT, mm(3.4)), (SELECTOR_SLOT, mm(7.2))):
        mesh.box(bm, (-half, Y(c1), Z(340)), (half, Y(c0), Z(372)))


def _button(bm):
    """The bright-edged domed button on the right of the fore-end."""
    r = mm(7.0)
    mesh.lathe(bm, [(-mm(1), 0), (-mm(1), r), (mm(0.6), r), (mm(1.8), r * 0.86), (mm(2.8), r * 0.5),
                    (mm(3.1), 0)], (-HALF, *P(1289, 325)), (-1, 0, 0), 20)


def build():
    made("Lower", _body, shading.POLYMER, 0.4, segments=1, first=(_edge,), cut=_cuts)
    made("Button", _button, shading.POLYMER, 0.3, segments=1)
