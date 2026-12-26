"""The barrel with the collar over its muzzle thread, the gas tube and block, and the front sight."""
from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.maker import TURNED
from weapon_kit.shapes import crease, turned
from weapon_kit.shotgun import BORE_R

from . import frame, shading
from .frame import BORE_Z, GAS_Z, P, Y, Z, line, made, mm, pts

TUBE = 10.6
# round the outside from the back, then the inside from the front
COLLAR = [(1653.4, 10.5), (1653.4, 11.6), (1654.8, 12.15), (1689, 12.15), (1689.6, 12.3), (1697.4, 12.3), (1700.4, 12.0), (1702.8, 11.2),
          (1704.2, 10.2), (1704.6, 9.6), (1701, 9.3)]
SLOTS = (18.0, 108.0)
SLOT_HALF, SLOT_BACK = mm(2.0), 1691.0

GAS_TUBE = [(976, 7.0), (977, 7.75), (1250, 7.75), (1251, 7.0)]
FLUTES = (1103, 1238)
BLOCK = [(1248.8, 8.0), (1249.6, 9.2), (1337.6, 9.2), (1339.2, 8.4)]
PLUG = [(1338, 7.6), (1341.0, 7.6), (1341.4, 8.8), (1344.0, 8.8), (1345.8, 8.2), (1346.6, 7.2)]
RAMP = [(1297, 30, 0), (1297.4, 25.4, 0.8), (1303.5, 24.3, 0.6), (1336.6, 24.0, 0.6), (1336.6, 30, 0)]
RAMP_END = [(1325, 27, 0), (1325.4, 21.4, 0.6), (1328, 20.6, 0.4), (1334.0, 20.6, 0.4), (1334.4, 27, 0)]
BEAD = [(26.0, 2.9), (23.6, 2.7), (22.4, 1.9), (21.2, 1.2), (19.8, 0.9), (17.4, 0.9), (16.6, 1.05), (15.4, 1.05), (14.6, 0.7)]
SWIVEL = (1274.0, 146.0)


def _barrel(bm):
    y = Y(frame.CROWN)
    n = frame.BARREL
    ak.barrel(bm, BORE_Z, [(y, mm(TUBE - 0.8)), (y + mm(0.8), mm(TUBE)), (y + n, mm(TUBE))], bore=BORE_R, segs=36)


def _collar(bm):
    turned(bm, line(COLLAR), BORE_Z, 40, closed=True)


def _collar_cuts(bm):
    """Two slots across the front, for the key."""
    y0, y1 = Y(1712), Y(SLOT_BACK)
    for a in SLOTS:
        with mesh.transformed(bm, mesh.about((0, 0, BORE_Z), (0, 1, 0), a)):
            for s in (1, -1):
                x0, x1 = sorted((s * mm(10.9), s * mm(16)))
                mesh.box(bm, (x0, y0, BORE_Z - SLOT_HALF), (x1, y1, BORE_Z + SLOT_HALF))


def _gas_tube(bm):
    turned(bm, line(GAS_TUBE), GAS_Z, 28)


def _gas_tube_cuts(bm):
    ak.flutes(bm, GAS_Z, mm(7.75), Y(FLUTES[1]), Y(FLUTES[0]), angles=(62.0, -62.0, 0.0), depth=mm(1.1), round_r=mm(4.2))


def _gas_block(bm):
    turned(bm, line(BLOCK), GAS_Z, 32)
    turned(bm, [(Y(1332), mm(12.4)), (Y(1252), mm(12.4))], BORE_Z, 28)
    mesh.box(bm, (-mm(6.4), Y(1330), BORE_Z), (mm(6.4), Y(1254), GAS_Z))
    mesh.slab(bm, pts(RAMP), -mm(4.6), mm(4.6), mm(0.6), steps=1)
    mesh.slab(bm, pts(RAMP_END), -mm(3.5), mm(3.5), mm(0.5), steps=1)


def _plug(bm):
    """The screw that shuts the gas for light or heavy loads, slotted across its face."""
    turned(bm, line(PLUG), GAS_Z, 28)


def _plug_cuts(bm):
    mesh.box(bm, (-mm(1.2), Y(1350), GAS_Z - mm(12)), (mm(1.2), Y(1343.6), GAS_Z + mm(12)))


def _bead(bm):
    col = 1309.4
    foot = Z(BEAD[0][0])
    mesh.lathe(bm, [(Z(r) - foot, mm(k)) for r, k in BEAD], (0, Y(col), foot), (0, 0, 1), 16)


def _swivel(bm):
    """The front sling loop, hung under the fore-end on a stud."""
    y, z = P(*SWIVEL)
    mesh.lathe(bm, [(-mm(4.5), mm(3.4)), (mm(1.2), mm(3.4)), (mm(1.9), mm(2.6)), (mm(4.4), mm(2.3)), (mm(5.0), mm(1.6))], (0, y, z + mm(3.2)), (0, 0, -1), 14)
    r = mm(1.25)
    wire = [(0, 0.6, 0), (6.6, 0.6, 2.2), (8.6, -9.6, 3.4), (-8.6, -9.6, 3.4), (-6.6, 0.6, 2.2), (0, 0.6, 0)]
    path = mesh.fillet([(mm(x), mm(h), mm(k)) for x, h, k in wire], 0.0, segs=5, closed=False)
    mesh.sweep(bm, [(x, y - h * 0.10, z + h) for x, h in path], r, 8)


def _turned(name, build, material, **kw):
    return crease(made(name, build, material, 0.2, angle=TURNED, segments=1, **kw))


def build():
    steel = shading.BLUED
    _turned("Barrel", _barrel, steel)
    made("MuzzleCollar", _collar, steel, 0.2, (0.0, Y(1680), BORE_Z), angle=TURNED, sharp=32, segments=1, cut=_collar_cuts)
    made("GasTube", _gas_tube, steel, 0.2, angle=TURNED, sharp=32, segments=1, cut=_gas_tube_cuts)
    crease(made("GasBlock", _gas_block, steel, 0.2, angle=179, segments=1), 36)
    made("GasPlug", _plug, shading.PINS, 0.2, (0.0, Y(1343), GAS_Z), angle=179, sharp=32, segments=1, cut=_plug_cuts)
    _turned("FrontSightBead", _bead, shading.PINS, origin=(0.0, *frame.FRONT_SIGHT))
    crease(made("FrontSlingLoop", _swivel, steel, 0.2, (0.0, *P(*SWIVEL)), 179, segments=1), 40)


