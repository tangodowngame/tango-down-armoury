"""The heavy barrel with its open bore, the gas block with its short rail, and the collar a suppressor locks to."""
import math

from mathutils import Matrix
from weapon_kit import mesh, rail
from weapon_kit.shapes import crease, turned

from . import frame, shading
from .frame import BORE_Z, Y, made, mm, up

BORE, RADIUS, HIDDEN = mm(3.9), mm(9.35), mm(11.6)
BLOCK_COLS, COLLAR_COL = (3351.0, 3452.0), 3524.0
BLOCK_R, COLLAR_R = mm(13.0), mm(11.9)
GAS_TUBE = 17.2


def _barrel(bm):
    end = frame.MUZZLE_Y
    line = [(end + mm(70), 0.0), (end + mm(70), BORE), (end + mm(2.0), BORE), (end + mm(1.5), BORE + mm(0.5)), (end + mm(1.4), mm(6.3)), (end + mm(0.4), mm(6.9)),
            (end, mm(7.5)), (end, RADIUS - mm(0.9)), (end + mm(0.9), RADIUS), (Y(3440), RADIUS), (Y(3440), HIDDEN), (Y(2030), HIDDEN)]
    turned(bm, line, BORE_Z, 28)
    mesh.cylinder(bm, (0, Y(3380), up(GAS_TUBE)), (0, Y(2080), up(GAS_TUBE)), mm(2.4), 6)


def _block(bm):
    f, r = Y(BLOCK_COLS[1]), Y(BLOCK_COLS[0])
    turned(bm, [(f, mm(10)), (f, BLOCK_R - mm(0.8)), (f + mm(0.8), BLOCK_R), (r - mm(0.8), BLOCK_R), (r, BLOCK_R - mm(0.8)), (r, mm(10))], BORE_Z, 28, closed=True)
    # the saddle under the sight, and the web that carries the rail below
    neck = [(9.4, 6), (9.4, 21.6), (-9.4, 21.6), (-9.4, 6)]
    mesh.extrude_y(bm, [(mm(x), up(z)) for x, z in neck], f + mm(1.4), r - mm(3.0))
    web = [(6.2, -8), (6.2, -15.4), (-6.2, -15.4), (-6.2, -8)]
    mesh.extrude_y(bm, [(mm(x), up(z)) for x, z in web], f + mm(3.2), r - mm(3.2))


def _block_rail(bm):
    turn = Matrix.Translation((0, 0, BORE_Z)) @ Matrix.Rotation(math.pi, 4, "Y") @ Matrix.Translation((0, 0, mm(20.2)))
    with mesh.transformed(bm, turn):
        rail.rail(bm, Y(3448), Y(3352), -mm(6.8), plain=(mm(1.4), mm(1.4)))


def _collar(bm):
    f, r = Y(COLLAR_COL), Y(BLOCK_COLS[1])
    turned(bm, [(f, mm(8)), (f, COLLAR_R - mm(0.7)), (f + mm(0.7), COLLAR_R), (f + mm(2.6), COLLAR_R), (f + mm(3.4), COLLAR_R - mm(1.0)), (r + mm(0.0), COLLAR_R - mm(1.0)),
                (r, mm(8))], BORE_Z, 28, closed=True)


def _collar_slots(bm):
    """The hooked slots each side that the suppressor's lugs turn into."""
    f = Y(COLLAR_COL)
    for s in (1, -1):
        for y0, y1, z0, z1 in ((f - mm(2), f + mm(9.5), 1.8, 6.4), (f + mm(5.2), f + mm(9.5), -4.6, 6.4)):
            x0, x1 = sorted((s * mm(8.6), s * mm(20)))
            mesh.box(bm, (x0, y0, up(z0)), (x1, y1, up(z1)))


def _block_pins(bm):
    for c, r in ((3364, 487), (3427, 486)):
        z = frame.Z(r, c)
        x = math.sqrt(max(0.0, BLOCK_R ** 2 - (z - BORE_Z) ** 2))
        for s in (1, -1):
            d = (s * x, 0, z - BORE_Z)
            mesh.lathe(bm, [(-mm(2), mm(2.2)), (mm(0.5), mm(2.2)), (mm(0.8), mm(1.8)), (mm(0.8), 0.0)], (s * x, Y(c), z), d, 8)


def build():
    barrel = crease(made("Barrel", _barrel, shading.BARREL, 0.2, angle=179, segments=1), 30)
    block = made("GasBlock", _block, shading.STEEL, 0.3, angle=179, sharp=32, segments=1, parent=barrel, cut=_clear)
    made("GasBlockRail", _block_rail, shading.STEEL, 0.2, angle=179, sharp=30, segments=1, parent=block, cut=_clear)
    crease(made("GasBlockPins", _block_pins, shading.STEEL, 0.2, angle=179, segments=1, parent=block), 34)
    made("Collar", _collar, shading.STEEL, 0.2, angle=179, sharp=30, segments=1, parent=barrel, cut=_collar_slots)
    return barrel


def _clear(bm):
    """Joins the overlapping pieces and leaves a hole for the barrel."""
    mesh.lathe(bm, [(0, HIDDEN - mm(0.3)), (mm(60), HIDDEN - mm(0.3))], (0, Y(3480), BORE_Z), (0, 1, 0), 28)
