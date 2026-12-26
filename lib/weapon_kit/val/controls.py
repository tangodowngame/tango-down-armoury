"""The safety lever, the trigger in its guard, the fire selector behind it and the magazine catch."""
import math

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import crease, side_slab, stud
from . import sizes
from .sizes import P, Y, Z, pts

_C, _R = 995, 425
_ROUND = [(_C + 19 * math.cos(math.radians(a)), _R + 19 * math.sin(math.radians(a)), 0)
          for a in (62, 90, 118, 146, 174, 202, 230)]
PLATE = _ROUND + [(1000, 394.5, 6), (1030, 379.8, 6), (1112, 373.4, 0), (1150, 371.4, 0.5), (1166, 372.6, 0.8),
                  (1166.5, 380, 1), (1161.5, 393, 1), (1150, 396.4, 1), (1132, 402.2, 0)]
RIB = [(998, 407, 3), (1036, 387.4, 7), (1106, 380.6, 1), (1117, 389.5, 3), (1107, 400, 2), (1041, 404.4, 7),
       (1014, 419.5, 4), (1007, 440, 1), (993, 440, 1), (978, 425, 3)]
TIP_HOLE = (1135, 394.5)
SAFETY_X = sizes.WELL_RIGHT + mm(0.2)

TRIGGER = [(1036, 428, 1), (1040.5, 450, 6), (1036.6, 471, 14), (1037.8, 487, 14), (1043, 501, 14), (1055, 515, 14),
           (1067, 525.5, 5), (1077.0, 529.4, 0.9), (1080.8, 524.0, 0.9), (1069.5, 515.8, 5), (1057.4, 502.4, 14),
           (1050.6, 487, 14), (1050, 471, 14), (1056.5, 451, 4), (1057, 428, 1)]
STRAP = [(999.4, 447, 0), (999.4, 542.6, 2.4), (1151, 542.6, 0)]
POST = [(1150, 456, 0), (1171.8, 458, 0.4), (1184.4, 540, 0.8), (1182, 543.2, 0.8), (1150, 545.6, 0)]
FLANGE = [(1146.4, 449.4, 0.4), (1173.2, 449.4, 0), (1174.6, 459, 0.4), (1146.4, 459, 0.4)]
WEDGE = [(1000, 443, 0), (1040.6, 443, 0), (1033, 452, 3), (1002, 467.6, 0.5), (1000, 467.6, 0)]
SELECTOR = [(1003.6, 495, 0.4), (1012.4, 495, 1), (1015.4, 503, 4), (1019.2, 528, 0.5), (1018.4, 530.8, 0.5),
            (1003.6, 530.8, 0.4)]
CATCH = [(1160, 503, 1.5), (1174, 503, 1.5), (1174.5, 540, 0), (1171.4, 549, 4), (1165, 559, 3), (1155.6, 566.4, 3),
         (1150.6, 577, 0.7), (1145.6, 579.4, 0.7), (1143.4, 575.4, 0.7), (1148.6, 562, 3), (1158, 554.8, 3),
         (1160.6, 546, 2), (1160, 540, 0)]


def safety(bm):
    """A pressed plate with a hollow rib along it; its tip closes the cocking handle's slot."""
    x = SAFETY_X
    side_slab(bm, -1, pts(PLATE), x, x + mm(1.4), mm(0.3))
    side_slab(bm, -1, pts(RIB), x + mm(0.6), x + mm(2.9), mm(1.0), 2)


def safety_cuts(bm):
    y, z = P(*TIP_HOLE)
    mesh.cylinder(bm, (-SAFETY_X - mm(0.5), y, z), (-SAFETY_X - mm(6), y, z), mm(1.3), 10)


def safety_axle(bm):
    y, z = sizes.SAFETY_PIVOT
    x = -sizes.RIGHT + mm(1)
    # it fills the gap between the lever and the receiver, and stands out of the rib
    mesh.lathe(bm, [(0, mm(5.4)), (mm(2.2), mm(5.4)), (mm(2.3), mm(2.7)), (mm(6.2), mm(2.7)), (mm(6.7), mm(2.2))],
               (x, y, z), (-1, 0, 0), 18)
    stud(bm, 1, sizes.LEFT, sizes.SAFETY_PIVOT, mm(3.0), mm(1.3), 14)  # its other end


def trigger(bm):
    mesh.slab(bm, pts(TRIGGER), -mm(3.2), mm(3.2), mm(0.55), steps=1, segs=10)
    # its root covers the slot in the receiver, or daylight shows past the open safety
    mesh.box(bm, (-mm(5.2), Y(1070), Z(429.4)), (mm(5.2), Y(1024), Z(420)))


def guard(bm):
    line = mesh.fillet(pts(STRAP), 0.0, segs=4, closed=False)
    mesh.prism(bm, mesh.strip(line, [mm(3.0)] * (len(line) - 1 - 1) + [mm(2.3)] * 2), -mm(6.2), mm(6.2))
    mesh.slab(bm, pts(FLANGE), -mm(9.8), mm(9.8), mm(0.5), steps=1)
    for side in (1, -1):
        side_slab(bm, side, pts(WEDGE), mm(3.9), mm(7.4), mm(0.6))
    y, z = sizes.CATCH_PIVOT
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(1), mm(2.6)), (mm(1.4), mm(2.6)), (mm(1.6), mm(2.1)), (mm(1.25), mm(1.6))],
                   (side * mm(8.2), y, z), (side, 0, 0), 14)


def housing(bm):
    mesh.slab(bm, pts(POST), -mm(8.2), mm(8.2), mm(0.8), steps=1)


def housing_cuts(bm):
    mesh.box(bm, (-mm(5.0), Y(1180), Z(560)), (mm(5.0), Y(1154), Z(497)))


def selector(bm):
    """Single shots or bursts: it slides from side to side behind the trigger."""
    mesh.slab(bm, pts(SELECTOR), -mm(8.6), mm(8.6), mm(0.7), steps=1)


def catch(bm):
    mesh.slab(bm, pts(CATCH), -mm(4.4), mm(4.4), mm(0.5), steps=1, segs=6)


def fit(made, steel):
    turn = crease(made("Safety", safety, steel, 0.2, (0.0, *sizes.SAFETY_PIVOT), 179, segments=1, sharp=40,
                       cut=safety_cuts), 40)
    crease(made("SafetyAxle", safety_axle, steel, 0.2, (0.0, *sizes.SAFETY_PIVOT), 179, segments=1, parent=turn), 35)
    crease(made("Trigger", trigger, steel, 0.25, (0.0, *sizes.TRIGGER_PIVOT), 179, segments=1), 50)
    made("TriggerGuard", guard, steel, 0.25, angle=50, segments=1)
    made("CatchHousing", housing, steel, 0.25, angle=50, segments=1, cut=housing_cuts)
    made("FireSelector", selector, steel, 0.25, (0.0, *P(1011, 513)), segments=1)
    crease(made("MagCatch", catch, steel, 0.25, (0.0, *sizes.CATCH_PIVOT), 179, segments=1), 50)
