"""The chequered black plastic pistol grip of the hundred series: its shape, read off a side picture of an
AK-103 in that picture's columns and rows, and its surface."""
from .. import markings, mesh
from ..mesh import mm_ as mm
from ..pistol.surfaces import lattice
from . import furniture

# front strap, back strap, half width
GRIP = [((600, 185.4), (497.4, 187), 14.0), ((601, 193), (497.2, 194), 14.2), ((601.2, 199), (497.4, 200.4), 14.2),
        ((601.2, 201.4), (498, 203), 13.4), ((601.2, 212), (503, 212), 13.4), ((601, 223), (506, 221), 13.4),
        ((598.6, 229.6), (506.6, 227.4), 13.4), ((588.6, 232.4), (506, 233), 13.4), ((582.4, 240), (504.2, 240), 13.4),
        ((577.4, 252), (500.6, 252), 13.5), ((566.4, 285), (491.4, 285), 13.9), ((555, 319), (481.4, 317), 14.4),
        ((548, 341), (473.6, 338), 14.7), ((546.4, 350), (471, 347), 14.8), ((548.6, 359), (470.6, 355), 14.8),
        ((549.4, 367), (473.4, 363), 14.4), ((546.6, 374.4), (480.4, 369.4), 13.4), ((540.6, 379.4), (492, 374.2), 11.4),
        ((532, 382), (506, 378.6), 7.6), ((526, 382.4), (514, 381.2), 3.4)]
MOUNT = [(500, 180, 0), (601, 178, 0), (601, 187.4, 0.8), (500, 189, 0.8)]
PANEL = ((486.6, 353.4), (518.6, 363), (561, 226), (524, 226))  # the chequering
STEP_ALONG, STEP_DOWN = (mm(2.35), mm(0.0)), (mm(0.55), mm(1.85))


def grip(bm, picture):
    P = picture.P
    furniture.grip(bm, [(P(*f), P(*b), mm(h)) for f, b, h in GRIP], square=3.3, count=24)


def mount(bm, picture):
    mesh.slab(bm, [(*picture.P(c, r), mm(k)) for c, r, k in MOUNT], -mm(12.6), mm(12.6), mm(0.8), steps=1)


def seam(g, co):
    """The moulding line down the middle of each plastic part."""
    p, n = markings.world(g, co), markings.normal(g)
    line = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", p["X"]), mm(0.12), mm(0.42)))
    return g.math("MULTIPLY", line, g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", n["X"]), 0.4, 0.6)))


def seam_height(g, co):
    return g.math("MULTIPLY", seam(g, co), 0.35)


def plastic(g, co, m, col, rough, wear):
    line = seam(g, co)
    # polished where it is held
    sheen = g.ramp(g.noise(co, 17.0, detail=2.0), 0.42, 0.66)
    return col, g.math("SUBTRACT", g.mixf(line, rough, 0.44), g.math("MULTIPLY", sheen, 0.05)), wear, None


def within(g, co, corners, soft):
    """1 inside a four-sided panel on the sides, given anticlockwise as (y, z) seen from the left."""
    p, n = markings.xyz(g, co), markings.normal(g)
    out = g.ramp(g.math("ABSOLUTE", n["X"]), 0.60, 0.80)
    middle = [sum(c[k] for c in corners) / len(corners) for k in (0, 1)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        ny, nz = b[1] - a[1], a[0] - b[0]
        size = (ny * ny + nz * nz) ** 0.5
        if (middle[0] - a[0]) * ny + (middle[1] - a[1]) * nz < 0:
            size = -size
        off = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", p["Y"], a[0]), ny / size),
                     g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], a[1]), nz / size))
        out = g.math("MULTIPLY", out, g.ramp(off, 0.0, soft))
    return out


class Chequering:
    """The grip's sunk panel, as a finish's extra and height."""

    def __init__(self, picture):
        self.panel = [picture.P(c, r) for c, r in PANEL]

    def _points(self, g, co):
        """(inside the panel, how high the point stands in its chequering)."""
        p = markings.xyz(g, co)
        return within(g, co, self.panel, mm(0.5)), g.ramp(lattice(g, p["Y"], p["Z"], STEP_ALONG, STEP_DOWN), 0.10, 0.75)

    def paint(self, g, co, m, col, rough, wear):
        inside, high = self._points(g, co)
        groove = g.math("MULTIPLY", inside, g.math("SUBTRACT", 1.0, high))
        col = g.mixc(g.math("MULTIPLY", groove, 0.75), col, (0.0050, 0.0050, 0.0052))
        return col, g.mixf(groove, rough, 0.75), g.math("MULTIPLY", wear, g.math("SUBTRACT", 1.0, inside)), None

    def height(self, g, co):
        inside, high = self._points(g, co)
        sunk = g.math("MULTIPLY", inside, g.math("SUBTRACT", g.math("MULTIPLY", high, 1.5), 2.0))
        return g.math("ADD", sunk, seam_height(g, co))
