"""HK's pictograms on the plastic housing, the maker's panel on the receiver and the white line on the
selector. The serial number is invented."""
from weapon_kit import mesh
from weapon_kit.engraving import SIGN
from weapon_kit.markings import Decal
from weapon_kit.pictograms import pictogram

from . import lower
from .frame import PREFIX, Y, Z, mm

BOOST = 1.5
WHITE_BELOW = Z(603)
FIRE = (((2487, 2756, 483, 505), dict(count=7, open_end=True)),
        ((2466, 2584, 529, 550), dict(count=3, lead=((2584, 539.5), (2598, 539.5)))),
        ((2536, 2579, 574, 595), dict(count=1, lead=((2579, 584.5), (2590, 584.5), (2602, 578)))),
        ((2594, 2638, 612, 633), dict(count=1, crossed=True)))
SPAN, ROWS = (2450.0, 2770.0), (474.0, 640.0)
PANEL, PANEL_ROWS = (2068.0, 2296.0), (360.0, 410.0)


def _window(name, side, cols, rows):
    s = SIGN[side]
    u0, u1 = sorted(s * Y(c) for c in cols)
    return Decal("%s_%s%s" % (PREFIX, name, side.title()), (u0, Z(rows[1]), u1 - u0, Z(rows[0]) - Z(rows[1])))


def _fire(side):
    s = SIGN[side]
    d = _window("Fire", side, SPAN, ROWS)
    for (c0, c1, r0, r1), kw in FIRE:
        kw = dict(kw)
        if "lead" in kw:
            kw["lead"] = [(s * Y(c), Z(r)) for c, r in kw["lead"]]
        pictogram(d, s * Y(c0), s * Y(c1), Z(r1), Z(r0), nose=-s, **kw)
    return d


def _panel(side):
    d = _window("Panel", side, PANEL, PANEL_ROWS)
    if side == "left":
        d.text(["HK 21E"], Y(2126), Z(371.5), height=mm(3.4), spacing=1.1)
        d.text(["7.62mm x 51"], Y(2126), Z(389.5), height=mm(2.1), spacing=1.05)
        d.text(["21 004716"], Y(2230), Z(377), height=mm(3.2), spacing=1.1)
    return d


def _mark(side):
    d = _window("Mark", side, (2590, 2715), (475, 595))
    if side == "left":
        d.shape(mesh.strip([(Y(c), Z(r)) for c, r in lower.MARK], mm(0.8)), 0.0, 0.0, 1.0, filled=True)
    return d


_made = {}


def _once(key, make):
    def decal(side):
        if (key, side) not in _made:
            _made[key, side] = make(side)
        return _made[key, side]
    return decal


fire, panel, mark = _once("fire", _fire), _once("panel", _panel), _once("mark", _mark)


def names():
    return [d.name for d in _made.values()]


def _on(half, cols, rows):
    def test(face):
        c, n = face.calc_center_median(), face.normal
        return abs(n.x) > 0.9 and abs(c.x) > half and Y(cols[1]) < c.y < Y(cols[0]) and Z(rows[1]) < c.z < Z(rows[0])
    return test


on_fire = _on(lower.HALF - mm(1.2), (2380, 2915), (462, 660))
