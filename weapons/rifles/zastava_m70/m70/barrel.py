"""The barrel group: the barrel with its slanted muzzle piece, the gas block that carries the grenade
sight, the gas tube, the cleaning rod and the front sight."""
import math

from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.ak import sights
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, P, SIGHT_PIVOT, Y, Z, line, made, mm, pts

BARREL = [(880, 5.2), (867, 5.2), (866.8, 7.0), (864, 7.5), (773, 7.5), (771, 8.6), (670, 8.6), (668, 9.2)]
MUZZLE_PIECE = [(897, 6.0), (897, 7.5), (896.4, 8.2), (872.2, 8.2), (871.6, 7.5), (870.0, 7.5), (869.4, 8.4), (866.9, 8.4),
                (866.9, 4.95), (880.3, 4.95), (880.4, 6.0)]
SLANT = [(879.8, 80, 0), (879.8, 90, 0), (881.4, 93.4, 5), (885.5, 99.4, 14), (891, 104.0, 16), (898.5, 107.6, 0), (902, 107.6, 0),
         (902, 80, 0)]
BLOCK = 773.5
COLLAR = (mm(36.0), mm(10.0))
CHAMBER = (Y(718.5), mm(37), mm(9.6))
WEB = [(724.5, 76, 0), (724.5, 89, 1.5), (737.5, 90.6, 2), (737.5, 104, 0), (772.4, 104, 0), (772.4, 94, 1), (765, 90, 1),
       (741, 67, 0)]
WEB_HALF = mm(7.2)
SLOPE = [(728, 55.3), (764.8, 90), (780, 90), (780, 50), (728, 50)]
SHOULDER = [(737.8, 92, 1.5), (772.6, 92, 1.5), (772.6, 108.2, 1.5), (753.6, 109.4, 1), (751.4, 111.8, 1), (738.4, 111.8, 1.5)]
SHOULDER_HALF = mm(11.2)
SWEEP = mm(26.8)  # the sight's cheeks turn inside this
LUG = [(759.4, 104, 0), (759.8, 114.5, 1), (762, 118.5, 1.2), (770.6, 118.5, 1), (771.2, 104, 0)]
RING = P(734, 108.4)
TUBE = [(718.4, 8.0), (718.4, 9.2), (716.4, 9.2), (714.6, 8.8), (684.5, 8.8), (683, 9.5), (668, 9.5), (666.5, 8.8), (524.6, 8.8)]
FLUTES = (687, 712)
ROD_Z = Z(113)
NIGHT_SIGHT = [(842.3, 68.2, 0.5), (836.3, 77.2, 0.5), (834.7, 76.1, 0.6), (840.7, 67.1, 0.6)]
# the front sight: narrower than the AK-47's, with a round hole and thinner ears
TOWER = [(831.4, 98, 0), (831.4, 84.6, 1.5), (845.2, 63.2, 2), (845.2, 54, 0), (861.2, 54, 0), (861.2, 98, 0)]
TOWER_HALF = mm(5.6)
EARS = [(845.0, 0.6), (845.6, 0.0), (860.6, 0.0), (861.2, 0.6)]
EAR_HALF, EAR_TOP, EAR_FOOT = mm(6.6), Z(48.6), Z(63.4)
SLEEVE = [(831.0, 8.8), (831.8, 9.6), (863.2, 9.6), (864.0, 8.8)]
SIGHT_FOOT = [(832, 100, 0), (832, 109.6, 1.5), (842, 110.4, 2), (847.6, 114.2, 2), (861.4, 114.2, 1.4), (862.4, 108, 1.5), (862.4, 100, 0)]
HOLE = (845.0, 80.6, 6.9, 6.2)
def _barrel(bm):
    end = [(Y(frame.CROWN) + frame.BARREL, mm(9.2))]
    ak.barrel(bm, BORE_Z, line(BARREL) + end, segs=22)


def _muzzle_piece(bm):
    turned(bm, line(MUZZLE_PIECE), BORE_Z, 24, closed=True)


def _muzzle_cut(bm):
    mesh.prism(bm, mesh.fillet(pts(SLANT), 0.0, 4), -mm(20), mm(20))


def _gas_block(bm):
    web = [(y - Y(BLOCK), z - BORE_Z, r) for y, z, r in pts(WEB)]
    ak.gas_block(bm, Y(BLOCK), BORE_Z, GAS_Z, COLLAR, CHAMBER, web=web, half=WEB_HALF, segs=22)
    mesh.slab(bm, pts(SHOULDER), -SHOULDER_HALF, SHOULDER_HALF, mm(1.8), steps=1)
    mesh.slab(bm, pts(LUG), -mm(4.4), mm(4.4), mm(0.8), steps=1)


def _gas_block_cuts(bm):
    mesh.prism(bm, [P(*p) for p in SLOPE], -mm(20), mm(20))
    for s in (1, -1):
        across(bm, SIGHT_PIVOT, SWEEP, s * mm(9.7), s * mm(20), 24)


def _pivot(bm):
    """The grenade sight's hollow screw, a head on each side, and the pin that holds the block."""
    y, z = SIGHT_PIVOT
    for s in (1, -1):
        mesh.lathe(bm, [(mm(8.0), mm(5.9)), (mm(14.2), mm(5.9)), (mm(14.6), mm(5.4)), (mm(14.6), mm(4.3)), (mm(13.5), mm(4.1)),
                        (mm(13.5), mm(2.7)), (mm(14.3), mm(2.4))], (0, y, z), (s, 0, 0), 18)
    ak.pins(bm, [P(767, 106)], mm(1.5), mm(12.3))


def _sling_ring(bm):
    """The front sling ring, on a pin through the back of the gas block, folded back under the barrel."""
    y, z = RING
    across(bm, RING, mm(2.5), -mm(9.4), mm(9.4), 14, mm(0.4))
    bow = [(9.0, 0, 0), (9.0, 9, 5), (9.0, 21, 7), (-9.0, 21, 7), (-9.0, 9, 5), (-9.0, 0, 0)]
    flat = mesh.fillet([(mm(x), y + mm(b), mm(r)) for x, b, r in bow], 0.0, segs=3, closed=False)
    mesh.sweep(bm, [(x, a, z - (a - y) * 0.31) for x, a in flat], mm(1.35), 7)


def _gas_tube(bm):
    turned(bm, line(TUBE), GAS_Z, 22)


def _gas_tube_cuts(bm):
    ak.flutes(bm, GAS_Z, mm(8.8), Y(FLUTES[1]), Y(FLUTES[0]), angles=(90.0, -90.0, 34.0, -34.0, 146.0, -146.0))


def _front_sight(bm):
    turned(bm, line(SLEEVE), BORE_Z, 22)
    mesh.slab(bm, pts(TOWER), -TOWER_HALF, TOWER_HALF, mm(0.7), steps=1)
    mesh.slab(bm, pts(SIGHT_FOOT), -mm(6.0), mm(6.0), mm(1.4), steps=1)
    mesh.loft(bm, [mesh.rounded_rect(Y(c), EAR_HALF - mm(d), EAR_FOOT + mm(d), EAR_TOP - mm(d), mm(2), mm(4.4), corner=4)
                   for c, d in EARS])
    # the plunger that keeps the muzzle piece from turning
    z = Z(90)
    mesh.cylinder(bm, (0, Y(860), z), (0, Y(867.6), z), mm(1.6), 8)


def _front_sight_cuts(bm):
    """The hole through the tower, and the channel between the ears that the post stands in."""
    col, row, wide, high = HOLE
    turn = [math.tau * k / 16 for k in range(16)]
    mesh.prism(bm, [P(col + wide * math.cos(a), row + high * math.sin(a)) for a in turn], -mm(12), mm(12))
    y0, y1 = Y(870), Y(838)
    mesh.loft(bm, [mesh.rounded_rect(y, mm(4.7), EAR_FOOT + mm(1.6), EAR_TOP - mm(1.3), mm(3.4), mm(3.2), corner=4)
                   for y in (y0, y1)])
    mesh.box(bm, (-mm(2.4), y0 - mm(1), EAR_TOP - mm(5)), (mm(2.4), y1 + mm(1), EAR_TOP + mm(4)))


def _post(bm):
    """The post on its drum, and the night sight folded down behind it."""
    sights.post(bm, frame.FRONT_SIGHT_Y, BORE_Z, half=TOWER_HALF)
    mesh.slab(bm, pts(NIGHT_SIGHT), -mm(3.0), mm(3.0), mm(0.5), steps=1)


def _turned(name, build, material, **kw):
    return crease(made(name, build, material, 0.2, angle=TURNED, segments=1, **kw))


def build():
    steel = shading.BLUED
    _turned("Barrel", _barrel, steel)
    made("MuzzlePiece", _muzzle_piece, steel, 0.2, angle=TURNED, sharp=32, segments=1, cut=_muzzle_cut)
    made("GasBlock", _gas_block, steel, 0.2, angle=179, sharp=40, segments=1, cut=_gas_block_cuts)
    _turned("SightPivot", _pivot, steel)
    crease(made("SlingRing", _sling_ring, steel, 0.2, angle=179, segments=1), 40)
    made("GasTube", _gas_tube, steel, 0.2, angle=TURNED, sharp=32, segments=1, cut=_gas_tube_cuts)
    _turned("CleaningRod", lambda bm: ak.rod(bm, Y(857), Y(666), ROD_Z), steel)
    y = frame.FRONT_SIGHT_Y
    made("FrontSight", _front_sight, steel, 0.2, angle=179, sharp=40, segments=1,
         cut=_front_sight_cuts)
    _turned("FrontSightPost", _post, steel, origin=(0.0, y, BORE_Z + sights.DRUM_UP))
