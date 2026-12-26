"""The black plastic 30-round 7.62x39 magazine of the AK-103: smooth sides, a narrower strip down the
front with a row of short notches, and a web behind the catch's lug. It hangs from the same origin as
the steel magazine."""
import math

from weapon_kit import mesh
from weapon_kit.decal import project

from . import ak, ak762, ak_marks

mm = mesh.mm_

COLLECTION = "Mag_AK762_Plastic"
PREFIX = "AK762PLA"
SET = "AK762PlasticMag30"

STRIP = mm(44.2)  # from the back edge to where the front strip begins
STEP = mm(1.4)
NOTCHES = [mm(14.0 + 18.3 * k) for k in range(7)]
NOTCH_L, NOTCH_W, NOTCH_D = mm(10.0), mm(2.8), mm(1.3)
WEB = [(-3.0, -5.4), (-3.0, 3.0), (25.0, 3.0), (25.0, -0.9)]


class Strip:
    """The front strip, stepped in from the sides. It runs out before the floor plate."""

    def __init__(self, d, wide, deep, l0, l1, ease=mm(9.0)):
        self.d, self.wide, self.deep, self.l0, self.l1, self.ease = d, wide, deep, l0, l1, ease

    def d_lines(self):
        return [self.d, self.d + self.wide]

    def l_lines(self):
        return [self.l0, self.l0 + mm(2.0), self.l1 - self.ease, self.l1]

    def at(self, d, l):
        t = min(1.0, max(0.0, (d - self.d) / self.wide))
        e = min(1.0, max(0.0, (l - self.l0) / mm(2.0)), max(0.0, (self.l1 - l) / self.ease))
        return -self.deep * t * e


class Notch:
    """A shallow cut across the strip that fades out at both ends."""

    def __init__(self, l, d, long, wide, deep):
        self.l, self.d, self.long, self.wide, self.deep = l, d, long, wide, deep

    def d_lines(self):
        return [self.d - self.long / 2, self.d, self.d + self.long / 2]

    def l_lines(self):
        return [self.l - self.wide / 2, self.l, self.l + self.wide / 2]

    def at(self, d, l):
        a, b = abs(d - self.d) / (self.long / 2), abs(l - self.l) / (self.wide / 2)
        return -self.deep * max(0.0, 1 - a) * max(0.0, 1 - b)


class Plastic(ak.Magazine):

    def height(self, d, l):
        return sum(f.at(d, l) for f in self.v.ribs)

    def section(self, l):
        """The front corner follows the strip's step."""
        inner, inset = self.c.depth - self.v.corners[1] - mm(0.01), -self.v.ribs[0].at(self.c.depth, l)
        return [(math.copysign(abs(x) - inset, x), d) if d > inner and abs(x) > mm(4) else (x, d)
                for x, d in super().section(l)]

    def _rear_lug(self, bm):
        super()._rear_lug(bm)
        line = [self.c.point(mm(l), mm(d), 0.0)[1:] for l, d in WEB]
        mesh.slab(bm, line, -mm(3.4), mm(3.4), mm(0.7), steps=1)


# the front corner of the strip is rounder than the back's
SMOOTH = ak.Variant(
    "plastic",
    ribs=[Strip(STRIP, mm(1.1), STEP, mm(1.0), mm(196.0))]
    + [Notch(l, STRIP + mm(8.4), NOTCH_L, NOTCH_W, NOTCH_D) for l in NOTCHES],
    spine=(mm(2.0), mm(1.1)), seam=(mm(1.0), mm(1.1)), corners=(mm(3.6), mm(4.6)),
    front_lug=(mm(10.0), mm(3.4), mm(4.5)))
CALIBRE = ak762._calibre(radius=mm(259.1), depth=mm(62.3), lean=math.radians(10.83), length=mm(207.5), half=mm(12.6),
                         step=math.radians(4.6))
MAGAZINE = Plastic(CALIBRE, SMOOTH)

SEAM = mm(1.6)  # the moulding line round the top, just under the receiver
MARK = (mm(186.0), mm(33.0))
DOTS = [(mm(11.5), mm(60.6)), (mm(50.0), mm(60.6))]


def _polar(g, co):
    """How far down the back a point is, and how far in from it."""
    c = CALIBRE
    p = ak_marks._xyz(g, co)
    dy, dz = g.math("SUBTRACT", p["Y"], c.centre.x), g.math("SUBTRACT", p["Z"], c.centre.y)
    phi = g.math("ARCTAN2", g.math("MULTIPLY", dz, -1.0), dy)
    l = g.math("MULTIPLY", g.math("SUBTRACT", phi, -c.phi0), c.radius)
    return l, g.math("SUBTRACT", c.radius, ak_marks._length2(g, dy, dz))


def marks(g, co):
    """1 in the moulding line, the maker's triangle and the two dimples at the front edge."""
    l, d = _polar(g, co)
    n = ak_marks._xyz(g, g.node("ShaderNodeNewGeometry").outputs["Normal"])
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.55, 0.8)
    line = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", g.math("SUBTRACT", l, SEAM)), mm(0.15), mm(0.45)))
    u, v = g.math("SUBTRACT", d, MARK[1]), g.math("SUBTRACT", MARK[0], l)
    out = g.math("MAXIMUM", g.math("MULTIPLY", line, side), project(g, ak_marks.decal("izhmash"), u, v, side))
    for at, deep in DOTS:
        r = ak_marks._length2(g, g.math("SUBTRACT", l, at), g.math("SUBTRACT", d, deep))
        out = g.math("MAXIMUM", out, g.math("MULTIPLY", side, g.math("SUBTRACT", 1.0, g.ramp(r, mm(1.7), mm(2.1)))))
    return out


def paint(g, co, m, col, rough, wear):
    cut = marks(g, co)
    return g.mixc(g.math("MULTIPLY", cut, 0.6), col, (0.006, 0.006, 0.0065)), g.mixf(cut, rough, 0.7), wear, None


def height(g, co):
    return g.math("MULTIPLY", marks(g, co), -0.8)


def place(matrix, material, collection=COLLECTION, prefix=PREFIX):
    return MAGAZINE.place(matrix, material("AKBlackPlastic"), material("SteelCase"), material("Copper"), collection, prefix)
