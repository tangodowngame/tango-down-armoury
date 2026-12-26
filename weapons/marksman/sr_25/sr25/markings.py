"""What is engraved on the receivers and the fore-end. The number is invented and no maker's mark is shown."""
from weapon_kit import mesh
from weapon_kit.markings import Decal

from . import frame
from .frame import BORE_Z, PREFIX, P, Y, Z, mm

SIGN = {"left": 1, "right": -1}
BOOST = 1.3
WINDOW = (1360.0, 2010.0, 535.0, 700.0)
TEXT = {
    "right": (("RIFLE 7.62 MM", 1848, 598.0, 3.3), ("MK 11 MOD 0", 1848, 622.0, 3.3), ("SEMI AUTOMATIC", 1848, 646.0, 3.3), ("FIRE", 1410, 556.0, 2.9),
              ("SAFE", 1461, 597.0, 2.9)),
    "left": (("SER. NO. 4071", 1880, 612.0, 3.3), ("CAL. 7.62 MM", 1880, 638.0, 3.3), ("FIRE", 1407, 548.0, 2.6), ("SAFE", 1472, 600.0, 2.6)),
}
RAIL_TEXT = "SR-25  FREE FLOATING RAIL ADAPTER SYSTEM"
# the grip's chequered panel
PANEL = [(1276, 776, 5), (1368, 804, 7), (1369, 840, 9), (1268, 1010, 6), (1150, 976, 6), (1160, 950, 8)]

_made = {}


def _decal(side):
    s = SIGN[side]
    c0, c1, top, foot = WINDOW
    u0, u1 = sorted((s * Y(c0), s * Y(c1)))
    d = Decal(PREFIX + "_Markings" + side.title(), (u0, Z(foot), u1 - u0, Z(top) - Z(foot)))
    for text, col, row, size in TEXT[side]:
        d.text([text], s * Y(col), Z(row, col), height=mm(size), spacing=1.12)
    return d


def _fore(side):
    s = SIGN[side]
    u0, u1 = sorted((s * Y(2430), s * Y(2990)))
    d = Decal(PREFIX + "_ForeText" + side.title(), (u0, Z(368, 2700), u1 - u0, Z(336, 2700) - Z(368, 2700)))
    d.text([RAIL_TEXT], s * Y(2690), Z(343.5, 2700), height=mm(3.1), spacing=1.12, filled=True)
    return d


def _panel():
    line = mesh.fillet([(*P(c, r), mm(k)) for c, r, k in PANEL], 0.0, 5)
    ys, zs = zip(*line)
    y0, z0 = min(ys) - mm(1), min(zs) - mm(1)
    d = Decal(PREFIX + "_GripPanel", (y0, z0, max(ys) - y0 + mm(1), max(zs) - z0 + mm(1)))
    d.shape(line, 0.0, 0.0, 1.0)
    return d


def _get(name, make):
    if name not in _made:
        _made[name] = make()
    return _made[name]


def decal(side):
    return _get(side, lambda: _decal(side))


def fore(side):
    return _get("fore" + side, lambda: _fore(side))


def panel():
    return _get("panel", _panel)


def names():
    return [d.name for d in _made.values()]


def on_well(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.7 and abs(c.x) > mm(15) and c.z < BORE_Z - mm(17)
