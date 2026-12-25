"""The barrel group: plain muzzle nut, gas block and tube, cleaning rod, and both sights."""
from weapon_kit import mesh
from weapon_kit.ak import barrel as ak
from weapon_kit.ak import sights
from weapon_kit.maker import TURNED
from weapon_kit.shapes import across, crease, turned

from . import frame, shading
from .frame import BORE_Z, GAS_Z, LEAF, P, Y, Z, line, made, mm

NUT = mm(13.4)
BARREL = [(1995.4, 5.2), (1971.5, 5.2), (1971.4, 7.0), (1967, 7.4), (1754, 7.4), (1752, 8.3), (1494, 8.3), (1493, 9.1), (1150, 9.1)]
GAS_BLOCK_Y = Y(1754.5)
COLLAR = (mm(38.4), mm(10.0))
TUBE = [(1628.6, 8.6), (1628.6, 9.5), (1615, 9.5), (1611, 9.8), (1538, 9.8), (1536.5, 10.5), (1500, 10.5),
        (1498, 9.4), (1252, 9.4), (1250, 11.4), (1235, 11.4)]
VENTS = (1552, 1570.5, 1589, 1607.5)
ROD_Z = Z(153)


def _barrel(bm):
    end = [(frame.MUZZLE_Y + frame.BARREL, mm(9.1))]
    ak.barrel(bm, BORE_Z, line(BARREL) + end)


def _gas_block(bm):
    ak.gas_block(bm, GAS_BLOCK_Y, BORE_Z, GAS_Z, COLLAR, (Y(1629), mm(38), mm(9.3)))
    ak.pins(bm, [P(1694, 138.5), P(1741, 138.5)], mm(1.5), mm(8.1))


def _gas_tube(bm):
    turned(bm, line(TUBE), GAS_Z, 28)


def _gas_tube_cuts(bm):
    r = mm(9.8)
    ak.flutes(bm, GAS_Z, r, Y(1612), Y(1541), angles=(92.0, -92.0, 24.0, -24.0))
    ak.vents(bm, GAS_Z, r, [Y(c) for c in VENTS])


def _front_sight(bm):
    sights.tower(bm, frame.FRONT_SIGHT_Y, BORE_Z)
    # the plunger that keeps the muzzle nut from turning
    y, z = P(1960, 98.5)
    mesh.cylinder(bm, (0, y, z), (0, Y(1971.5), z), mm(1.7), 10)


def _leaf_block(bm):
    sights.rear_block(bm, LEAF)
    sights.leaf_pin(bm, LEAF)


def _turned(name, build, material, **kw):
    return crease(made(name, build, material, 0.2, angle=TURNED, segments=1, **kw))


def build():
    steel = shading.BLUED
    _turned("Barrel", _barrel, steel)
    _turned("MuzzleNut", lambda bm: ak.muzzle_nut(bm, frame.MUZZLE_Y, BORE_Z, mm(4.95), NUT), steel)
    made("GasBlock", _gas_block, steel, 0.4, angle=50, merge=mm(0.2), segments=1, cut=lambda bm: ak.gas_block_slope(
        bm, GAS_BLOCK_Y, BORE_Z))
    crease(made("SwivelBand", lambda bm: ak.swivel_band(bm, GAS_BLOCK_Y, Y(1688.5), BORE_Z, mm(11.1)), steel, 0.2,
                angle=TURNED, segments=1), 40)
    made("GasTube", _gas_tube, steel, 0.2, angle=TURNED, sharp=32, segments=1, cut=_gas_tube_cuts)
    _turned("CleaningRod", lambda bm: ak.rod(bm, Y(1950), Y(1480), ROD_Z), steel)
    made("FrontSight", _front_sight, steel, 0.25, angle=50, merge=mm(0.15), segments=1,
         cut=lambda bm: sights.tower_cuts(bm, frame.FRONT_SIGHT_Y, BORE_Z))
    drum = (0.0, frame.FRONT_SIGHT_Y, BORE_Z + sights.DRUM_UP)
    _turned("FrontSightPost", lambda bm: sights.post(bm, frame.FRONT_SIGHT_Y, BORE_Z), steel, origin=drum)
    made("RearSightBlock", _leaf_block, shading.STEEL, 0.3, angle=50, merge=mm(0.15), segments=1,
         cut=lambda bm: sights.rear_block_cuts(bm, LEAF))
    made("GasTubeLever", lambda bm: sights.lever(bm, LEAF, mm(10.8)), shading.STEEL, 0.25, segments=1)
    leaf = made("RearSightLeaf", lambda bm: sights.leaf(bm, LEAF), steel, 0.12, (0.0, *LEAF), 179, sharp=40, segments=1,
                cut=lambda bm: sights.leaf_cuts(bm, LEAF))
    slide = (0.0, LEAF[0] + sights.SLIDER[0], LEAF[1] + sights.SLIDER[1])
    crease(made("RearSightSlider", lambda bm: sights.slider(bm, LEAF), steel, 0.2, slide, 179, segments=1,
                parent=leaf), 40)
