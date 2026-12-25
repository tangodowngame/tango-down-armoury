"""The barrel and what is pressed onto it: muzzle nut, gas block and tube, cleaning rod."""
import math

from mathutils import Matrix

from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import across, turned
from . import placed, traced

BORE = mm(3.81)
WEB = traced((1754, 121.5), [
    (1664, 64), (1692, 43.5), (1705, 66, 0), (1713.5, 83, 12), (1731, 95.5, 14), (1752.5, 101, 1),
    (1752.5, 121.5), (1668.5, 121.5), (1668.5, 93, 4), (1661, 85.5)])
SLOPE = traced((1754, 121.5), [(1676.6, 28), (1711.6, 86.5), (1762, 86.5), (1762, 28)])
SWIVEL_LUG = traced((1754, 121.5), [(1671, 138), (1672, 146, 1), (1676.5, 163, 1), (1689, 163, 1),
                                    (1696, 148, 1), (1696, 138)])


def barrel(bm, z, line, bore=BORE, segs=32):
    """`line` is (y, radius) from the muzzle back; the bore runs right through."""
    turned(bm, [(line[0][0], bore), *line, (line[-1][0], bore)], z, segs, closed=True)


def muzzle_nut(bm, y, z, bore, seat, segs=28):
    """The plain nut that covers the muzzle's thread: y is its front, `seat` its length."""
    turned(bm, [(y, bore), (y, mm(7.6)), (y + mm(0.8), mm(8.4)), (y + mm(5.0), mm(8.4)),
                (y + mm(5.6), mm(6.4)), (y + mm(7.6), mm(6.4)), (y + mm(8.2), mm(8.4)),
                (y + seat, mm(8.4)), (y + seat, bore)], z, segs, closed=True)


def gas_block(bm, y, z, gas_z, collar, chamber, web=WEB, half=mm(6.4), segs=28):
    """A collar round the barrel and a chamber over it joined by a web. y is the collar's front;
    `collar` and `chamber` are (length, radius), the chamber's from its rear end forward."""
    length, r = collar
    e = mm(0.8)
    turned(bm, [(y, r - e), (y + e, r), (y + length - e, r), (y + length, r - e)], z, segs)
    back, reach, rc = chamber
    turned(bm, [(back - reach, rc), (back - e, rc), (back, rc - mm(0.5))], gas_z, segs)
    mesh.slab(bm, placed(web, (y, z)), -half, half, mm(2.0), steps=2)


def gas_block_slope(bm, y, z, slope=SLOPE):
    """Cutter for the chamber's leaning front."""
    mesh.prism(bm, [p[:2] for p in placed(slope, (y, z))], -mm(20), mm(20))


def swivel_band(bm, y, y0, z, r, wide=mm(4.6), segs=28):
    """The band round the gas block's collar and the lug under it for the sling."""
    turned(bm, [(y0, r - mm(1.4)), (y0, r), (y0 + wide, r), (y0 + wide, r - mm(1.4))], z, segs, closed=True)
    mesh.slab(bm, placed(SWIVEL_LUG, (y, z)), -mm(3.6), mm(3.6), mm(0.6), steps=1)


def vents(bm, z, r, ys, tilt=58.0, hole=mm(1.5)):
    """Cutters for the gas tube's vent holes, a row up each side."""
    for s in (1, -1):
        for y in ys:
            with mesh.transformed(bm, Matrix.Translation((0, y, z)) @ Matrix.Rotation(
                    math.radians(s * tilt), 4, "Y")):
                mesh.cylinder(bm, (0, 0, r - mm(3.5)), (0, 0, r + mm(4)), hole, 10)


def flutes(bm, z, r, y0, y1, angles=(90.0, -90.0), depth=mm(1.0), round_r=mm(5.0)):
    """Cutters for the long hollows in a gas tube's sides, by degrees from the top."""
    for a in angles:
        t = math.radians(a)
        d = r - depth + round_r
        ends = [(0.0, round_r - depth * 1.1), (mm(4), round_r), (y1 - y0 - mm(4), round_r),
                (y1 - y0, round_r - depth * 1.1)]
        mesh.lathe(bm, ends, (d * math.sin(t), y0, z + d * math.cos(t)), (0, 1, 0), 16)


def rod(bm, y0, y1, z, r=mm(2.2)):
    """The cleaning rod, its slotted head at y0."""
    turned(bm, [(y0, mm(1.6)), (y0 + mm(0.8), mm(2.7)), (y0 + mm(6), mm(2.7)), (y0 + mm(7), r), (y1, r)], z, 12)


def pins(bm, at, r, reach):
    for p in at:
        for s in (1, -1):
            across(bm, p, r, s * (reach - mm(4)), s * reach, 10, mm(0.3))
