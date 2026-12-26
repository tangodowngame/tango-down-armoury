"""The solid plastic stock, which folds to the left on a pin at the receiver's rear corner, with its sling
loop and the hinge."""
from weapon_kit import mesh
from weapon_kit.ak.folding_stock import CUP
from weapon_kit.shapes import crease, lerp_line

from . import frame, shading
from .frame import HINGE, P, STOCK, Y, Z, made, mm


def _loop(bm):
    """Bent wire whose straight side turns in the cup on the stock's right. Its flat front lies along the
    receiver's rear edge."""
    deep, out = -mm(16.4), -mm(19.0)
    bow = [(424, 151, 0, deep), (424, 163, 2.0, deep), (431.4, 164.6, 2.6, out), (443, 172, 4, out), (449, 183, 3.4, out), (460, 184, 3, out),
           (452.4, 113.4, 3, out), (437, 112.6, 3.4, out), (431.4, 128, 4, out), (424, 139, 2.0, deep), (424, 150, 0, deep)]
    flat = mesh.fillet([(Y(c), Z(r), mm(k)) for c, r, k, _ in bow], 0.0, segs=3, closed=False)
    edge = [(Y(c), x) for c, _, _, x in ((424, 0, 0, deep), (430.4, 0, 0, out))]
    path = [(lerp_line(sorted(edge), y), y, z) for y, z in flat]
    mesh.sweep(bm, path, mm(1.35), 7)


def build():
    steel, plastic = shading.STEEL, shading.PLASTIC
    crease(made("StockHinge", STOCK.lug_plate, steel, 0.2, HINGE, 179, segments=1), 35)
    crease(made("StockRelease", STOCK.release, shading.PINS, 0.2, (frame.RECEIVER, *STOCK.release_at()), 179, segments=1), 35)
    made("StockTongue", STOCK.tongue, shading.PINS, 0.4, segments=1)
    stock = made("Stock", STOCK.body, plastic, 0.3, HINGE, 179, sharp=36, segments=1, cut=STOCK.body_cuts)
    crease(made("StockKnuckle", STOCK.knuckle, steel, 0.2, HINGE, 179, segments=1, parent=stock), 35)
    plate = crease(made("ButtPlate", STOCK.plate, shading.RUBBER, 0.2, HINGE, 179, segments=1, parent=stock), 40)
    crease(made("ButtRibs", STOCK.plate_ribs, shading.RUBBER, 0.2, HINGE, 179, segments=1, parent=plate), 30)
    crease(made("ButtButton", STOCK.button, shading.PINS, 0.2, HINGE, 179, segments=1, parent=plate), 35)
    crease(made("StockSlingLoop", _loop, steel, 0.2, (-mm(16.4), *P(*CUP)), 179, segments=1, parent=stock), 40)
