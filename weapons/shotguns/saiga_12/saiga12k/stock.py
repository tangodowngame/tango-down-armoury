"""The AK-103's folding stock with this gun's inner side: a long lid with a screw, and the catch in the butt
that the receiver's hook holds when it is folded."""
from weapon_kit import mesh
from weapon_kit.ak.folding_stock import CUP
from weapon_kit.shapes import across, crease, side_slab

from . import frame, shading
from .frame import HINGE, HOOK, HOOK_TIP, P, STOCK, Y, Z, folded, made, mm, pts

# read off the left side picture
RECESS = [(416, 106, 2.4), (184, 139.5, 2.4), (184, 192, 2.4), (330, 178, 9), (419, 152.5, 3)]
LID = [(400.5, 118.5, 1.4), (198, 146, 1.4), (198, 184.6, 1.4), (345, 168.6, 9), (404, 148, 1.6)]
RECESS_FLOOR, LID_FACE = mm(12.4), mm(14.4)
SCREW = (215, 164)
PLUG = (126, 180, 5.4)
CATCH = folded(HOOK_TIP)
HOLE = [(-16.0, -8.6), (5.6, -8.6), (5.6, 8.6), (-16.0, 8.6)]  # behind and ahead of the catch, in mm


def _cuts(bm):
    STOCK.drooped(STOCK.body_cuts)(bm)
    mesh.prism(bm, [P(470, 86), P(455.8, 86), P(458.2, 172), P(470, 172)], -mm(11), mm(11))
    side_slab(bm, 1, pts(RECESS), RECESS_FLOOR, mm(24), segs=4)
    c, r, k = PLUG
    across(bm, P(c, r), mm(k), mm(16.4), mm(24), 20)
    y, z = CATCH
    side_slab(bm, 1, [(y - mm(a), z + mm(b), mm(1.0)) for a, b in HOLE], mm(7.0), mm(24), segs=2)


def _lid(bm):
    side_slab(bm, 1, pts(LID), RECESS_FLOOR - mm(0.6), LID_FACE, mm(0.7), steps=2, segs=4)


def _screw(bm):
    across(bm, P(*SCREW), mm(3.0), LID_FACE - mm(1), LID_FACE + mm(1.6), 16, mm(0.5))


def _screw_cuts(bm):
    y, z = P(*SCREW)
    x = LID_FACE + mm(1.05)
    mesh.box(bm, (x, y - mm(5), z - mm(0.45)), (x + mm(4), y + mm(5), z + mm(0.45)))


def _catch(bm):
    """The two jaws of the spring catch at the butt end of its hole; the hook drops between them."""
    y, z = CATCH
    for s in (1, -1):
        z0, z1 = sorted((z + s * mm(3.4), z + s * mm(7.4)))
        mesh.box(bm, (mm(6.0), y - mm(2.6), z0), (mm(15.6), y + mm(6.6), z1))


def _loop(bm):
    """Bent wire whose straight side turns in the cup on the stock's right and which lies back along it."""
    deep, out = -mm(16.6), -mm(19.0)
    bow = [(420.6, 137, 0, deep), (421.0, 147, 1.6, deep), (420.4, 153, 1.6, deep), (415.4, 158, 2.4, out), (416.4, 171, 3.4, out), (411, 178.4, 5, out),
           (399.0, 179.2, 5, out), (392.4, 170, 6, out), (376.2, 118, 6, out), (380.6, 105.2, 5.4, out), (393.6, 104.4, 5, out), (403.6, 119.4, 4, out),
           (413.6, 121.6, 2.0, deep), (418.4, 136, 0, deep)]
    flat = mesh.fillet([(Y(c), Z(r), mm(k)) for c, r, k, _ in bow], 0.0, segs=4, closed=False)
    y0, y1 = Y(415), Y(406)
    path = [(deep + (out - deep) * min(1.0, max(0.0, (y - y0) / (y1 - y0))), y, z) for y, z in flat]
    mesh.sweep(bm, path, mm(1.35), 7)


def _hook(bm):
    """The hook on the receiver that the folded stock is caught by: a stem, an arm back along the receiver and
    a tip that stands out."""
    y, z = HOOK
    tip, half, e = HOOK_TIP[0], mm(2.6), mm(0.5)
    x = frame.RECEIVER
    mesh.lathe(bm, [(-mm(1), mm(5.2)), (mm(1.6), mm(5.2)), (mm(2.2), mm(4.4))], (x, y, z), (1, 0, 0), 18)
    a, b, c, d = (x + mm(k) for k in (1.0, 3.4, 6.9, 14.6))
    loop = [(a, y + mm(2.4)), (a, y - mm(2.4)), (c, y - mm(2.4)), (c, tip - mm(2.0)), (d, tip - mm(2.0)), (d, tip + mm(2.1)), (b, tip + mm(2.1)),
            (b, y + mm(2.4))]
    mesh.loft(bm, [[(p, q, z + h) for p, q in mesh.offset(loop, i)] for h, i in ((-half, e), (e - half, 0.0), (half - e, 0.0), (half, e))])


def build():
    steel, pins, turn = shading.STEEL, shading.PINS, STOCK.drooped
    crease(made("StockHinge", STOCK.lug_plate, steel, 0.2, HINGE, 179, segments=1), 35)
    crease(made("StockRelease", STOCK.release, pins, 0.2, (frame.RECEIVER, *STOCK.release_at()), 179, segments=1), 35)
    made("StockTongue", STOCK.tongue, pins, 0.4, segments=1)
    crease(made("StockHook", _hook, steel, 0.2, (frame.RECEIVER, *HOOK), 179, segments=1), 35)
    stock = made("Stock", turn(STOCK.body), shading.PLASTIC, 0.3, HINGE, 179, sharp=36, segments=1, cut=_cuts)
    crease(made("StockLid", _lid, shading.PLASTIC, 0.2, HINGE, 179, segments=1, parent=stock), 36)
    made("StockScrew", _screw, shading.LATCH, 0.2, HINGE, 179, sharp=36, segments=1, parent=stock, cut=_screw_cuts)
    crease(made("StockCatch", _catch, steel, 0.2, HINGE, 179, segments=1, parent=stock), 36)
    crease(made("StockKnuckle", STOCK.knuckle, steel, 0.2, HINGE, 179, segments=1, parent=stock), 35)
    plate = crease(made("ButtPlate", turn(STOCK.plate), shading.RUBBER, 0.2, HINGE, 179, segments=1, parent=stock), 40)
    crease(made("ButtRibs", turn(STOCK.plate_ribs), shading.RUBBER, 0.2, HINGE, 179, segments=1, parent=plate), 30)
    crease(made("ButtButton", turn(STOCK.button), pins, 0.2, HINGE, 179, segments=1, parent=plate), 35)
    crease(made("StockSlingLoop", _loop, steel, 0.2, (-mm(16.6), *STOCK.P(*CUP)), 179, segments=1, parent=stock), 40)
