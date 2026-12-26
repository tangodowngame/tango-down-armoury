"""The barrel and flash hider, the gas tube over them, the gas block with the front sight, and the
round handguard."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import side_slab, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, GUARD_R, P, Y, Z, made, mm, pts

BORE_R = mm(2.85)
TUBE_R = mm(7.8)
HIDER_SLOTS = 6

# half the gas block's section: a collar round the gas tube over a wider one round the barrel, mm
BLOCK = [(0, 33.0), (5.0, 32.2), (8.8, 29.6), (10.6, 26.0), (11.0, 22.4), (10.6, 18.8), (9.6, 14.6), (9.6, 8.6), (11.0, 5.0), (11.6, 0.0),
         (10.6, -5.0), (8.0, -8.6), (4.4, -10.8), (0, -11.6)]
SLOTS = (329.4, 346.0), (362.8, 379.6), (396.0, 412.8), (429.2, 446.0)
LOW_SLOTS = (345.4, 357.4), (378.8, 390.8), (412.0, 424.0)
GUARD_FRONT, GUARD_REAR = 292.0, 494.0
SCREWS = ((307.4, 87.4), (473.4, 75.6))


def _lathe(bm, stations, segs=20, z=BORE_Z, closed=True):
    """stations: (picture column, radius in mm), muzzle first."""
    turned(bm, [(Y(c), mm(r)) for c, r in stations], z, segs, closed=closed)


def _barrel(bm):
    breech = 694.0 + frame.BOLT_FACE_Y / frame.px(1)
    _lathe(bm, [(46, 2.85), (46, 7.2), (142, 7.2), (146, 7.2), (150, 9.0), (180, 9.0), (182, 8.6), (211, 8.6), (213.6, 7.4), (300, 7.4),
                (breech, 7.4), (breech, 2.85)], 24)


def _sleeve(bm):
    """The collars that a rifle grenade slides over."""
    _lathe(bm, [(112.4, 7.0), (112.4, 7.6), (114.6, 8.6), (116.0, 10.2), (118.4, 10.6), (122.0, 10.5), (124.4, 9.2), (126, 8.9), (141.4, 8.9),
                (142.4, 9.6), (147.6, 9.9), (148.6, 9.0), (148.6, 7.0)], 24)


def _hider(bm):
    m = frame.MUZZLE_COL
    _lathe(bm, [(m, 5.6), (m, 8.7), (m + 1.2, 9.6), (m + 3.0, 10.1), (m + 5.6, 10.1), (m + 9, 9.1), (m + 14, 8.8), (m + 26, 8.8),
                (m + 31.4, 9.3), (m + 34, 10.2), (m + 36.4, 10.2), (m + 38, 9.2), (m + 38.6, 7.4), (m + 38.6, 6.0), (m + 33, 5.6)], 24)


def _hider_cuts(bm):
    half = mm(1.75)
    slot = [(Y(20.4), -half, half * 0.98), (Y(41.2), -half, half * 0.98), (Y(41.2), half, half * 0.98), (Y(20.4), half, half * 0.98)]
    for k in range(HIDER_SLOTS):
        with mesh.transformed(bm, mesh.about((0, 0, BORE_Z), (0, 1, 0), 360 * k / HIDER_SLOTS)):
            mesh.slab(bm, [(y, BORE_Z + h, r) for y, h, r in slot], mm(3.5), mm(16), 0.0, segs=2)


def _tube(bm):
    _lathe(bm, [(150, 7.0), (150, TUBE_R * 1000), (512, TUBE_R * 1000), (512, 7.0)], 24, GAS_Z, closed=False)


def _whole(half):
    return half + [(-x, z) for x, z in reversed(half) if x > 1e-9]


def _block(bm):
    def ring(col, inset):
        out = []
        for x, z in _whole(BLOCK):
            mid = 22.4 if z > 11 else 0.0
            n = math.hypot(x, z - mid) or 1.0
            out.append((mm(x - inset * x / n), Y(col), BORE_Z + mm(z - inset * (z - mid) / n)))
        return out
    mesh.loft(bm, [ring(*s) for s in ((147.4, 0.9), (148.4, 0.0), (179.4, 0.0), (180.4, 0.9))])
    # the pivot the grenade sight and gas cut-off turn on: a dished disc on the left, a round head on the right
    y, z = P(170, 65.2)
    mesh.lathe(bm, [(0, mm(9.2)), (mm(4.6), mm(9.2)), (mm(5.2), mm(8.6)), (mm(5.2), mm(6.6)), (mm(3.8), mm(6.2)), (mm(3.8), mm(3.4)),
                    (mm(4.8), mm(3.0)), (mm(4.8), 0)], (mm(9), y, z), (1, 0, 0), 24)
    mesh.lathe(bm, [(0, mm(8.0)), (mm(3.4), mm(8.0)), (mm(4.0), mm(7.4)), (mm(4.0), mm(5.6)), (mm(6.4), mm(5.4)), (mm(7.0), mm(4.8)), (mm(7.0), 0)],
               (-mm(9), y, z), (-1, 0, 0), 20)
    y, z = P(155, 74.4)
    for side in (1, -1):
        mesh.lathe(bm, [(0, mm(3.4)), (mm(3.2), mm(3.4)), (mm(3.8), mm(2.8)), (mm(3.8), 0)], (side * mm(8), y, z), (side, 0, 0), 14)
    # the lug under the barrel, its cross hole left open now that no bipod hangs from it
    mesh.slab(bm, pts((160.4, 88), (178.4, 88), (178.4, 105.0, 2), (174.6, 106.8, 2), (161.6, 106.8, 2), (160.4, 104.0, 1.5)), -mm(6.4), mm(6.4),
              mm(1.0), steps=1, segs=3)


def _block_cuts(bm):
    y, z = P(169.6, 101)
    mesh.cylinder(bm, (-mm(12), y, z), (mm(12), y, z), mm(2.3), 14)


def _sight(bm):
    """Two tall ears with the post between them, on the front of the gas block."""
    line = pts((146.1, 56), (147.2, 50.4, 1), (149.6, 47.4, 2), (153.4, 33.2, 1.5), (155.0, 32.0, 1), (161.8, 32.0, 1), (163.2, 34.0, 1),
               (163.8, 47, 2), (167.4, 53.0, 3), (172, 54.6), (172, 60), (146.1, 60))
    mesh.slab(bm, line, -mm(7.4), mm(7.4), mm(0.8), steps=1, segs=3)


def _sight_cuts(bm):
    mesh.box(bm, (-mm(4.2), Y(140), Z(47.4)), (mm(4.2), Y(180), Z(20)))


def _post(bm):
    y = Y(158.4)
    mesh.lathe(bm, [(0, mm(3.0)), (mm(3.0), mm(3.0)), (mm(3.6), mm(2.4)), (mm(3.6), mm(1.3)), (Z(33.8) - Z(49), mm(0.95)), (Z(33.8) - Z(49), 0)],
               (0, y, Z(49)), (0, 0, 1), 12)


def _valve(bm):
    """The gas valve's round nose, slotted through so that a cartridge's rim can turn it."""
    _lathe(bm, [(117.4, 0), (117.4, 5.6), (118.0, 7.2), (119.8, 8.7), (122.4, 9.3), (147.8, 9.3), (147.8, 0)], 24, GAS_Z, closed=False)


def _valve_cuts(bm):
    slot = [(Y(123.4), -mm(3.6), mm(3.4)), (Y(143), -mm(3.6), mm(1)), (Y(143), mm(3.6), mm(1)), (Y(123.4), mm(3.6), mm(3.4))]
    line = mesh.fillet(slot, 0.0, 4)
    mesh.loft(bm, [[(x, y, z) for y, x in line] for z in (GAS_Z - mm(20), GAS_Z + mm(20))])
    for side in (1, -1):
        for r in (60.4, 65.6):
            side_slab(bm, side, pts((112, r - 0.55), (145.4, r - 0.55), (145.4, r + 0.55), (112, r + 0.55)), mm(8.0), mm(14))


def _collar(bm):
    """The clamp behind the gas block that carries the grenade sight, folded down."""
    _lathe(bm, [(180.0, 7.0), (180.0, 9.6), (180.8, 10.1), (194.6, 10.1), (195.6, 9.3), (196.4, 9.3), (197.0, 9.9), (205.6, 9.9), (206.4, 9.2),
                (208.6, 8.4), (208.6, 7.0)], 24, GAS_Z)
    mesh.slab(bm, pts((182.0, 43.8, 1.2), (194.8, 43.8, 1.2), (194.8, 56), (182.0, 56)), -mm(7.6), mm(7.6), mm(1.6), steps=2, segs=2)
    mesh.slab(bm, pts((175.4, 49.0, 1), (183, 49.0, 1), (183, 56), (175.4, 56)), -mm(6.0), mm(6.0), mm(0.8), steps=1)


def _guard_half(r):
    """Half the section from the bottom up: round, with a shallow crown over the gas tube."""
    k = r / 29.0
    out = [(r * math.sin(math.radians(9 * i)), -r * math.cos(math.radians(9 * i))) for i in range(18)]
    return out + [(12.9 * k, 26.0 * k), (12.5 * k, 24.7 * k), (11.8 * k, 26.6 * k), (10.8 * k, 28.2 * k), (7.4 * k, 29.9 * k), (3.8 * k, 30.7 * k), (0, 31.0 * k)]


def _guard(bm):
    rings = [[(mm(x), Y(c), BORE_Z + mm(z)) for x, z in _whole(_guard_half(r))]
             for c, r in ((GUARD_FRONT, 25.6), (GUARD_FRONT + 0.8, 26.4), (296.4, 26.6), (297.0, 28.2), (298.6, 29.0), (480, 29.0), (GUARD_REAR - 1.0, 28.6),
                          (GUARD_REAR, 27.8))]
    mesh.loft(bm, rings)
    # the clip over the gas tube, and the catch the bipod's legs used, closed as a plain lug
    mesh.slab(bm, pts((300.4, 51.0, 1), (313.4, 51.0, 1), (313.4, 58), (300.4, 58)), -mm(8.4), mm(8.4), mm(1.2), steps=1, segs=2)
    mesh.slab(bm, pts((302, 108), (314, 108), (313, 117.4, 1.5), (305, 118.6, 1.5), (302, 116.4, 1)), -mm(6), mm(6), mm(1.0), steps=1, segs=2)


def _guard_nose(bm):
    """Hollows the front face, so that the rim stands round the barrel and tube."""
    mesh.lathe(bm, [(-mm(4), mm(22.6)), (mm(3.4), mm(22.6))], (0, Y(GUARD_FRONT), BORE_Z), (0, 1, 0), 36)


def _guard_tail(bm):
    """Behind the crown the tube lies open as far as the receiver."""
    line = mesh.fillet([(Y(462), -mm(12.8), mm(3.4)), (Y(500), -mm(12.8), 0), (Y(500), mm(12.8), 0), (Y(462), mm(12.8), mm(3.4))], 0.0, 4)
    mesh.loft(bm, [[(x, y, z) for y, x in line] for z in (BORE_Z + mm(18.0), BORE_Z + mm(40))])


def _around(bm, side, degrees, cut):
    """Runs a cut meant for the side at the bore's height, turned up round the handguard."""
    with mesh.transformed(bm, mesh.about((0, 0, BORE_Z), (0, 1, 0), -side * degrees)):
        cut(bm)


def _pill(a, b, half):
    return [(Y(a), BORE_Z - half, half * 0.98), (Y(b), BORE_Z - half, half * 0.98), (Y(b), BORE_Z + half, half * 0.98), (Y(a), BORE_Z + half, half * 0.98)]


def _guard_channels(bm):
    for side in (1, -1):
        for degrees, half, floor in ((-8.4, 3.9, 27.0), (19.6, 3.1, 27.8)):
            _around(bm, side, degrees, lambda b: mesh.flared_cut(b, _pill(324.4, 464.6, mm(half)), side * mm(floor), side * mm(28.9), mm(0.8),
                                                                 past=mm(3), steps=1, segs=3))


def _guard_cuts(bm):
    for side in (1, -1):
        for lines, degrees, half in ((SLOTS, 38.6, 1.95), (SLOTS, -32.4, 1.95), (LOW_SLOTS, -68.0, 2.2)):
            for a, b in lines:
                _around(bm, side, degrees, lambda m: side_slab(m, side, _pill(a, b, mm(half)), mm(22), mm(36), segs=2))
        for at in SCREWS:
            mesh.cylinder(bm, (side * mm(24.4), *P(*at)), (side * mm(36), *P(*at)), mm(3.6), 16)


def _screws(bm):
    for side in (1, -1):
        for at in SCREWS:
            mesh.lathe(bm, [(-mm(1.5), mm(2.5)), (mm(1.7), mm(2.5)), (mm(2.1), mm(2.1)), (mm(2.1), mm(1.2)), (mm(1.15), mm(1.0)), (mm(1.15), 0)],
                       (side * mm(24.4), *P(*at)), (side, 0, 0), 12)


def _none(bm):
    """No cut: a far-off cutter only so that a turned part keeps marked creases."""
    mesh.box(bm, (1, 1, 1), (1.01, 1.01, 1.01))


def build():
    steel, dark = shading.STEEL, shading.PHOSPHATE
    turned_part = dict(angle=TURNED, sharp=32, segments=1)
    made("Barrel", _barrel, shading.BARREL, 0.1, cut=_none, **turned_part)
    made("GrenadeSleeve", _sleeve, shading.BARREL, 0.1, cut=_none, **turned_part)
    made("FlashHider", _hider, shading.BARREL, 0.1, (0.0, frame.MUZZLE_Y, BORE_Z), cut=_hider_cuts, **turned_part)
    made("GasTube", _tube, shading.BARREL, 0.1, cut=_none, **turned_part)
    made("GasBlock", _block, steel, 0.1, cut=_block_cuts, **turned_part)
    made("FrontSight", _sight, steel, 0.25, segments=1, cut=_sight_cuts)
    made("SightPost", _post, dark, 0.1, cut=_none, **turned_part)
    made("GasValve", _valve, dark, 0.1, cut=_valve_cuts, **turned_part)
    made("TubeCollar", _collar, steel, 0.1, cut=_none, **turned_part)
    made("Handguard", _guard, shading.GUARD, 0.1, angle=TURNED, sharp=40, segments=1, first=(_guard_nose, _guard_tail, _guard_channels), cut=_guard_cuts)
    made("GuardScrews", _screws, dark, 0.1, angle=TURNED, segments=1)
