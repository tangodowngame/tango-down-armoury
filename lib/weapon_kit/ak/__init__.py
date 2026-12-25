"""Shapes the Kalashnikov pattern guns share, with positions and sizes as arguments. Metres in the
master frame: muzzle -Y, up +Z, left +X. A side view outline is (y, z, corner radius) points. The
outlines kept here are measured from a landmark of their own part (its pivot, or the barrel's axis)
and `placed` puts one on a gun."""
from ..mesh import mm_ as mm

SCALE = 0.44044  # mm a pixel in the side picture of a Type 3 AK-47 they were read from


def traced(origin, points):
    """(col, row, corner radius in mm) read off that picture, from the landmark at `origin`."""
    c0, r0 = origin
    return [(mm((c0 - p[0]) * SCALE), mm((r0 - p[1]) * SCALE), mm(p[2]) if len(p) > 2 else 0.0)
            for p in points]


def placed(outline, at):
    return [(at[0] + y, at[1] + z, r) for y, z, r in outline]
