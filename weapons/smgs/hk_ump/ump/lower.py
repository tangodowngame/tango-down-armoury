"""The trigger housing with its grip, guard and magazine well, and the controls on it."""
import math

from weapon_kit import hk, mesh
from weapon_kit.hk_rifle import TURNED, points
from weapon_kit.hk_rifle.lower import hollow_pin

from . import frame, shading
from .frame import FRAME, P, Y, Z, made, mm
from .receiver import PIN_CREASE, mag_pocket

HALF = frame.LOWER_HALF
BODY = [(566, 217.6, 0), (621, 216.6, 0), (633, 205.6, 0), (946, 205.6, 0), (946, 275.5, 0),
        (742, 275.5, 12), (690, 267, 12), (650, 243, 2), (620, 230, 8), (592, 223, 6)]
WELL = [(931.5, 206, 1), (1039, 206, 1), (1058.6, 295.8, 2), (951, 310.4, 2)]
BAND = [(943.6, 285, 0), (1055, 271, 2), (1060.8, 299, 2), (949.0, 313.7, 2)]
STRIP = [(1022, 206.4, 1), (1039.6, 206.4, 1), (1060.8, 299, 2), (1041, 302, 2)]
BLOCK = [(878, 270, 0), (945, 270, 0), (946, 314, 1), (903, 320, 2), (891, 319, 3), (897.5, 292, 7),
         (890, 276.5, 6)]
GUARD = [(899, 306, 0), (891, 322, 8), (879, 340.5, 9), (866, 346, 6), (776, 346, 14), (716, 316, 0)]
LUG = [(1030, 206, 0), (1052, 204, 0), (1074, 206, 9), (1074, 230.5, 2), (1040, 230.5, 1)]
FRONT_STRAP = [(764, 258), (751, 278), (734, 314), (728, 332), (716.5, 356), (694, 401), (665.5, 466)]
BACK_STRAP = [(626, 232), (643, 247), (651.5, 264), (652, 281), (646, 299), (620, 341), (596, 380), (572.5, 421)]
GRIP = hk.Grip([P(*p) for p in FRONT_STRAP], [P(*p) for p in BACK_STRAP], mm(15.6), groove_depth=0.0,
               swell=mm(1.2), flare=mm(1.7), ring=24,
               foot=((mm(0.5), mm(2.4)), (mm(1.6), mm(4.0)), (mm(4.0), mm(4.8))))
HINGE_PIN = P(1055, 224)
AXIS = P(741, 224)
DISC_R = mm(8.4)
TRIGGER_PIVOT = P(778, 262)
CATCH_PIVOT = P(936, 293)
PINS = ((686, 222.5), (780, 235.5), (780, 251), (835, 224), (880, 236))
WELL_ROWS = (196, 330)


def _housing(bm):
    mesh.slab(bm, points(FRAME, BODY), -HALF, HALF, mm(1.8), steps=2)
    mesh.slab(bm, points(FRAME, WELL), -mm(18.8), mm(18.8), mm(1.5), steps=2)
    for outline in (BAND, STRIP):
        mesh.slab(bm, points(FRAME, outline), -mm(20.0), mm(20.0), mm(1.4), steps=1)
    mesh.slab(bm, points(FRAME, BLOCK), -mm(16), mm(16), mm(1.6), steps=2)
    mesh.slab(bm, points(FRAME, LUG), -mm(16.4), mm(16.4), mm(1.0), steps=1)
    GRIP.build(bm)
    line = mesh.fillet(points(FRAME, GUARD), 0.0, segs=5, closed=False)
    n = len(line)
    widths = [mm(3.3) + mm(3.0) * max(0.0, 1 - i / 3) for i in range(n)]
    widths[-1] = mm(4.4)
    mesh.slab(bm, mesh.strip(line, widths), -mm(6.8), mm(6.8), mm(1.3), steps=2)


def _housing_cuts(bm):
    mag_pocket(bm, *WELL_ROWS)
    slot = [P(755, 249), P(800, 249), P(800, 282), P(755, 282)]
    mesh.prism(bm, slot, -mm(4.8), mm(4.8))
    catch = [P(927, 284), P(956, 284), P(956, 330), P(931, 330)]
    mesh.prism(bm, catch, -mm(6.4), mm(6.4))


def _trigger(bm):
    line = mesh.fillet([(*P(775, 256), 0), (*P(775.5, 280), mm(8)), (*P(769, 306), mm(26)),
                        (*P(776, 327), mm(14)), (*P(791.5, 338), 0)], 0.0, segs=8, closed=False)
    n = 18
    line = mesh.resample(line, n)
    widths = [FRAME.px(20 - 8.5 * min(1.0, i / (n - 1) * 1.5)) for i in range(n)]
    widths[-1] *= 0.5
    mesh.slab(bm, mesh.strip(line, widths), -mm(3.9), mm(3.9), mm(1.2), steps=2)


def _selector(bm):
    """A lever each side on one spindle: a disc with a tapering thumb piece to the rear."""
    y, z = AXIS
    arc = [(y - DISC_R * math.cos(a), z + DISC_R * math.sin(a))
           for a in (math.radians(135 - 225 * k / 16) for k in range(17))]
    tail = [P(691, 241.4), P(690, 239), P(690, 234), P(692, 232), P(704, 231), P(715, 226.5)]
    mesh.cylinder(bm, (-HALF - mm(1), y, z), (HALF + mm(1), y, z), mm(3), 10)
    for s in (1, -1):
        x0, x1 = sorted((s * (HALF + mm(0.2)), s * (HALF + mm(3.6))))
        mesh.slab(bm, arc + tail, x0, x1, mm(0.9), steps=2)
        for k in range(3):
            c = 693.5 + 4 * k
            a, b = sorted((s * (HALF + mm(3)), s * (HALF + mm(4.7))))
            mesh.box(bm, (a, Y(c + 2), Z(240)), (b, Y(c), Z(233)))


def _catch(bm):
    line = mesh.fillet([P(935.5, 288), P(941, 309), P(947, 324), P(947.5, 346.5)], mm(8), segs=3,
                       closed=False)
    n = len(line)
    mesh.slab(bm, mesh.strip(line, [FRAME.px(9 - 3.8 * i / (n - 1)) for i in range(n)]), -mm(5.8),
              mm(5.8), mm(0.6), steps=1)
    for k in range(4):
        row = 322.5 + 4.8 * k
        mesh.box(bm, (-mm(4.2), Y(947), Z(row + 2)), (mm(4.2), Y(940.6), Z(row)))


def _pins(bm):
    for s in (1, -1):
        for at in PINS:
            hk.pin_head(bm, s, HALF, *P(*at), r=mm(1.9), proud=mm(1.1), segs=12)
        hk.pin_head(bm, s, mm(16), *CATCH_PIVOT, r=mm(1.9), proud=mm(1.1), segs=12)
        hollow_pin(bm, s, mm(16.0), HINGE_PIN, mm(3.6), mm(1.5))


def build():
    steel = shading.STEEL
    made("TriggerHousing", _housing, shading.POLYMER, 0.3, segments=1, merge=mm(0.2),
         cut=_housing_cuts)
    made("Trigger", _trigger, shading.POLYMER, 0.3, (0.0, *TRIGGER_PIVOT), segments=1)
    made("Selector", _selector, shading.CONTROL, 0.25, (0.0, *AXIS), segments=1)
    made("MagRelease", _catch, steel, 0.2, (0.0, *CATCH_PIVOT), segments=1)
    pins = made("Pins", _pins, steel, 0.2, segments=1, angle=TURNED)
    pins.data.set_sharp_from_angle(angle=PIN_CREASE)
