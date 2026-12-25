"""The trigger housing moulded in one with its grip and guard, and the controls in it."""
from weapon_kit import grip, mesh

from . import frame, shading
from .frame import BODY, K, made, mm, pts

HALF = BODY
PANEL = [(1986, 490, 5), (1999, 470, 5), (2149, 470, 6), (2165, 478, 4), (2238, 552, 1),
         (2224, 575, 4), (2190, 600, 4), (2060, 616, 3), (2022, 606, 2), (1986, 603, 0.5)]
FRONT = [(2036, 604), (2050, 636), (2068, 684), (2092, 730), (2124, 798), (2156, 868), (2188, 938),
         (2183, 958), (2190, 972)]
BACK = [(2236, 560), (2214, 596), (2216, 636), (2244, 688), (2282, 748), (2322, 811), (2362, 868),
        (2362, 888), (2340, 902)]
WIDTH = [17.6, 16.6, 15.4, 15.2, 15.6, 15.9, 15.8, 16.2, 14.6]
GUARD = [(1838, 700, 0), (1845, 724, 2), (1988, 737, 8), (2010, 731, 6), (2078, 694, 0)]
TRIGGER = [(1980, 596, 0), (1998, 640, 14), (1994, 690, 14), (1961, 717, 0)]
TRIGGER_PIVOT = K.P(1990, 575)
AXIS = K.P(2050, 508)
CATCH_PIVOT = frame.C.P(1108, 500)


def _housing(bm):
    mesh.slab(bm, pts(K, PANEL), -HALF, HALF, mm(1.3), steps=2)
    core = pts(K, [(1972, 463.4, 0), (2156, 463.4, 0), (2246, 546, 0), (2200, 590, 0),
                    (1972, 598, 0)])
    mesh.prism(bm, [p[:2] for p in core], -HALF + mm(3), HALF - mm(3))
    n = 17
    front = mesh.resample([K.P(*p) for p in FRONT], n)
    back = mesh.resample([K.P(*p) for p in BACK], n)
    stations = []
    for i in range(n):
        t = i / (n - 1) * (len(WIDTH) - 1)
        k = min(int(t), len(WIDTH) - 2)
        stations.append((front[i], back[i], mm(WIDTH[k] + (WIDTH[k + 1] - WIDTH[k]) * (t - k))))
    grip.grip(bm, stations, square=2.9, egg=0.10, count=20)
    line = mesh.fillet(pts(K, GUARD), 0.0, segs=6, closed=False)
    mesh.slab(bm, mesh.strip(line, [mm(2.7)] * (len(line) - 1) + [mm(7)]), -mm(6.2), mm(6.2),
              mm(0.9), steps=2)


def _housing_cuts(bm):
    slot = [K.P(1952, 582), K.P(2013, 582), K.P(2013, 625), K.P(1952, 625)]
    mesh.prism(bm, slot, -mm(4.8), mm(4.8))


def _trigger(bm):
    line = mesh.fillet(pts(K, TRIGGER), 0.0, segs=8, closed=False)
    n = len(line)
    widths = [mm(7.6 - 1.6 * i / (n - 1) - 2.6 * max(0.0, i / (n - 1) - 0.7) / 0.3)
              for i in range(n)]
    mesh.slab(bm, mesh.strip(line, widths), -mm(3.9), mm(3.9), mm(1.4), steps=2)


def _selector(side):
    """A round boss with a tail that runs back and down to a thumb pad."""
    def build(bm):
        y, z = AXIS
        x0 = side * (HALF - mm(2))
        mesh.lathe(bm, [(0, 0), (0, mm(7.4)), (mm(4.6), mm(7.4)), (mm(5.6), mm(6.4)),
                        (mm(5.6), 0)], (x0, y, z), (side, 0, 0), 24)
        line = [(2040, 531, 0), (2075, 533, 0), (2135, 533, 2), (2139, 519, 2), (2106, 518, 4),
                (2082, 492, 4), (2060, 484, 0)]
        xs = sorted((side * (HALF + mm(0.7)), side * (HALF + mm(2.2))))
        mesh.slab(bm, pts(K, line), *xs, mm(0.8), steps=2)
        pad = pts(K, [(2110, 520, 0.6), (2138, 520, 0.8), (2138, 532, 0.8), (2110, 532, 0.6)])
        mesh.slab(bm, pad, *sorted((side * (HALF + mm(1.9)), side * (HALF + mm(5.6)))), mm(0.8),
                  steps=1)
    return build


def _release(bm):
    f = frame.C
    paddle = pts(f, [(1098, 498, 0), (1119, 503, 0), (1131, 561, 1.2), (1123, 567, 1.2),
                     (1104, 521, 3)])
    mesh.slab(bm, paddle, -mm(8.0), mm(8.0), mm(0.9), steps=1)


def _catch(bm):
    """The bolt catch's button, in the front of the trigger guard."""
    mesh.slab(bm, pts(K, [(1856, 585, 0.5), (1868, 585, 0.5), (1868, 610, 0.8), (1856, 610, 0.8)]),
              -mm(5), mm(5), mm(0.8), steps=1)


def build():
    steel = shading.STEEL
    made("TriggerHousing", _housing, shading.POLYMER, 0.35, segments=1, cut=_housing_cuts)
    made("Trigger", _trigger, steel, 0.25, (0.0, *TRIGGER_PIVOT), segments=1)
    for name, side in (("Selector", 1), ("SelectorRight", -1)):
        made(name, _selector(side), shading.POLYMER, 0.25, (side * HALF, *AXIS), segments=1)
    made("MagRelease", _release, steel, 0.3, (0.0, *CATCH_PIVOT), segments=1)
    made("BoltCatch", _catch, steel, 0.25, (0.0, *K.P(1854, 585)), segments=1)
