"""The barrel and all that comes away with it: gas block, front sight, flash hider, and the carry
handle on its collar."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import across, crease, stud, turned

from . import frame, shading
from .frame import B, BORE_Z, C, F, GAS_Z, K, b, c, f, line, made, mm
from .shapes import block

BORE = mm(3.95)
HOOD_Z = BORE_Z + mm(53.2)
HOOD, HOOD_IN = mm(9.0), mm(7.2)
TOWER = [(1684, 94, 0), (1686, 83, 1), (1704, 30, 3), (1704.6, 18, 0), (1735, 18, 0), (1735, 94, 0)]
WINDOW = [(1704, 48, 3), (1725, 47, 3), (1731, 56, 3), (1730, 74, 2), (1725, 77.5, 2), (1700, 77.5, 2), (1696.5, 70, 2)]
SLOTS = 6
WEB = [(683.4, 80, 0), (697.6, 80, 0), (697.6, 87.6, 1), (693.6, 92.4, 3), (691.4, 98, 4), (690.4, 103.5, 3), (686.6, 109, 2),
       (683.4, 109, 0)]
# the bracket on the collar, and the arm bolted to it
BRACKET = [(473.6, 72.4, 0), (472.4, 64, 2), (462.4, 55.4, 2), (461.4, 47, 3), (470.6, 45.4, 3), (478, 47.4, 2), (497, 61, 3),
           (498, 72.4, 0)]
ARM = [(461.6, 27, 1), (469.6, 21, 2), (484, 47, 6), (497, 60.4, 3), (494.6, 66.4, 3), (486.6, 63.6, 3), (474, 60, 3),
       (462, 50, 3), (460.6, 38, 8)]
BOLTS = ((466.2, 50.4), (475.2, 56.8), (492, 63.4))
GRIP = [(357.2, 3.2, 10), (411, 14.2, 11), (417.0, 22, 9), (412, 32, 9), (353.4, 20.4, 10)]
SCREWS = ((372.6, 13.0), (401.2, 19.2))


def _barrel(bm):
    turned(bm, [(frame.MUZZLE_Y + mm(12), BORE)]
           + line(C, [(787.6, 5.6), (742, 6.8), (733, 8.4), (732, 9.0)])
           + line(B, [(700, 9.0), (681, 11.4), (672, 11.4), (501.6, 11.4), (501.0, 12.6), (499.2, 12.6), (499.0, 10.9)])
           + line(B, [(479.4, 10.9), (479.2, 13.0), (474.0, 13.0), (473.6, 12.2)])
           + line(K, [(884, 12.2), (880, 10.0), (848, 10.0), (848, 3.95)]), BORE_Z, 28, closed=True)


def _hider(bm):
    """The long slotted flash hider, screwed on behind a collar."""
    turned(bm, line(C, [(795.7, 5.6), (795.7, 7.4), (794.8, 8.6), (791, 9.7), (784, 10.2), (768, 9.8), (751, 9.9), (746, 10.4),
                        (743.6, 10.6), (742.8, 11.2), (735.2, 11.2), (734.4, 10.8), (733.8, 10.2), (728, 10.2), (728, 8.2),
                        (747.5, 8.2), (749, 7.0), (791, 7.0), (793.4, 5.6)]), BORE_Z, 30, closed=True)


def _hider_cuts(bm):
    y0, y1 = C.Y(787.5), C.Y(749.5)
    for i in range(SLOTS):
        a = 2 * math.pi * i / SLOTS
        u, t = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        rings = []
        for r, w, more in ((mm(5), 1.5, 0.0), (mm(8.6), 1.7, 0.0), (mm(11.6), 3.3, 3.4)):
            p, q, w = y0 - mm(more), y1 + mm(more), mm(w)
            slot = [(0, p), (w, p + mm(7)), (w, q - mm(7)), (0, q), (-w, q - mm(7)), (-w, p + mm(7))]
            rings.append([(u[0] * r + t[0] * s, y, BORE_Z + u[1] * r + t[1] * s) for s, y in slot])
        mesh.loft(bm, rings)


def _gas_block(bm):
    turned(bm, line(B, [(699, 12.0), (698.2, 13.2), (682, 13.2), (681.2, 12.0)]), BORE_Z, 28)
    mesh.slab(bm, b([(682.6, 80, 0), (682.6, 69.2, 0.6), (696.8, 69.2, 0.6), (696.8, 80, 0)]), -mm(8), mm(8), mm(0.7), steps=1)
    mesh.slab(bm, b(WEB), -mm(8.6), mm(8.6), mm(2.6), steps=2)
    # the gas chamber, its regulator ring with the tab below, and the spigot that enters the tube
    turned(bm, line(B, [(687.6, 6.0), (686, 10.4), (681, 10.4), (681, 11.4), (680.4, 12.0), (677.6, 12.0), (677, 11.2),
                        (674.8, 11.2), (674.2, 12.0), (671.6, 12.0), (671, 11.4), (671, 7.2), (645, 7.2), (644, 6.4)]), GAS_Z,
           20)
    mesh.slab(bm, b([(671.8, 100, 0), (680.2, 100, 0), (680.2, 115.4, 0.8), (671.8, 115.4, 0.8)]), -mm(4.2), mm(4.2), mm(0.7),
              steps=1)


def _sight(bm):
    e = mm(0.8)
    y0, y1 = F.Y(1735.4), F.Y(1683)
    turned(bm, [(y0, mm(12.4) - e), (y0 + e, mm(12.4)), (y1 - e, mm(12.4)), (y1, mm(12.4) - e)], BORE_Z, 28)
    mesh.slab(bm, f(TOWER), -mm(7.6), mm(7.6), mm(1.1), steps=1)
    y0, y1 = F.Y(1734.6), F.Y(1704.8)
    turned(bm, [(y0, HOOD_IN), (y0, HOOD - e), (y0 + e, HOOD), (y1 - e, HOOD), (y1, HOOD - e), (y1, HOOD_IN)], HOOD_Z, 28,
           closed=True)
    # the catch that keeps the flash hider from turning
    block(bm, C, 726, 731.4, 63.6, 67.6, -mm(2.6), mm(2.6), mm(0.6))


def _sight_cuts(bm):
    mesh.slab(bm, f(WINDOW), -mm(15), mm(15), 0.0, segs=4)
    y0, y1 = F.Y(1745), F.Y(1695)
    turned(bm, [(y0, HOOD_IN), (y1, HOOD_IN)], HOOD_Z, 28)
    mesh.box(bm, (-mm(4.4), y0, HOOD_Z), (mm(4.4), y1, HOOD_Z + mm(20)))


def _post(bm):
    y, z = F.P(1720, 31)
    for s in (1, -1):
        across(bm, (y, z), mm(5.0), s * mm(2), s * mm(8.9), 20, mm(0.5))
    mesh.lathe(bm, [(0, mm(2.8)), (mm(6.2), mm(2.8)), (mm(7.2), mm(1.15)), (HOOD_Z + mm(1.0) - z, mm(1.0))], (0, y, z),
               (0, 0, 1), 10)


def _handle(bm):
    turned(bm, line(B, [(498.8, 11.15), (498.8, 12.3), (498.2, 12.9), (480.2, 12.9), (479.6, 12.3), (479.6, 11.15)]), BORE_Z, 28,
           closed=True)
    mesh.slab(bm, b(BRACKET), -mm(3.8), -mm(0.7), mm(0.4), steps=1)
    mesh.slab(bm, b(ARM), -mm(0.5), mm(2.6), mm(0.4), steps=1)
    for p in BOLTS:
        stud(bm, -1, mm(3.8), B.P(*p), mm(3.3), mm(2.4), 10)
        stud(bm, 1, mm(2.6), B.P(*p), mm(3.3), mm(1.8), 10)


def _handle_slots(bm):
    for p in BOLTS:
        y, z = B.P(*p)
        mesh.box(bm, (-mm(9), y - mm(0.5), z - mm(4)), (-mm(5.2), y + mm(0.5), z + mm(4)))


def _grip(bm):
    mesh.slab(bm, c(GRIP), -mm(11.4), mm(11.4), mm(7.4), steps=3, segs=4)


def _grip_cuts(bm):
    for p in SCREWS:
        for s in (1, -1):
            across(bm, C.P(*p), mm(3.7), s * mm(10.2), s * mm(16), 16)


def _screws(bm):
    for p in SCREWS:
        for s in (1, -1):
            y, z = C.P(*p)
            mesh.lathe(bm, [(mm(8), mm(3.3)), (mm(10.9), mm(3.3)), (mm(11.3), mm(2.7))], (0, y, z), (s, 0, 0), 10)


def build():
    steel = shading.BARREL
    at = (0.0, B.Y(474), BORE_Z)
    barrel = crease(made("Barrel", _barrel, steel, 0.2, at, 179.0, segments=1), 32)
    made("FlashHider", _hider, steel, 0.2, (0.0, C.Y(734), BORE_Z), segments=1, cut=_hider_cuts, sharp=36.0, parent=barrel)
    crease(made("GasBlock", _gas_block, steel, 0.3, (0.0, B.Y(690), BORE_Z), 179.0, segments=1, parent=barrel), 34)
    sight = made("FrontSight", _sight, shading.BLUED, 0.3, (0.0, F.Y(1720), BORE_Z), segments=1, cut=_sight_cuts, sharp=36.0,
                 parent=barrel)
    crease(made("FrontSightPost", _post, shading.BLUED, 0.2, (0.0, F.Y(1720), BORE_Z), 179.0, segments=1, parent=sight), 35)
    # the handle turns on the barrel's own axis
    pivot = (0.0, B.Y(489), BORE_Z)
    handle = made("CarryHandle", _handle, shading.ARM, 0.25, pivot, segments=1, cut=_handle_slots, sharp=36.0, parent=barrel)
    grip = made("CarryGrip", _grip, shading.HANDLE, 0.3, pivot, segments=1, cut=_grip_cuts, sharp=40.0, parent=handle)
    crease(made("CarryScrews", _screws, shading.WORN, 0.2, pivot, 179.0, segments=1, parent=grip), 35)
