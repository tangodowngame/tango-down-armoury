"""The shared M14 magazine in this rifle, and the well it goes up into."""
from magazines import m14_20
from magazines import shading as magazines
from weapon_kit import mesh

from .frame import MAG, MAG_AT, PREFIX, mm


def well(bm, gap=mm(0.6), half=None):
    """A cutter the shape of the magazine, `gap` larger."""
    _, y0, z0 = MAG_AT
    x = mm(m14_20.HALF) + gap if half is None else half
    mesh.prism(bm, [(y + y0, z + z0) for y, z in m14_20.outline(gap)], -x, x)


def build():
    mat = magazines.material
    m14_20.place(MAG, MAG_AT, mat("M14Steel"), mat("Brass"), mat("Copper"), prefix=PREFIX)
