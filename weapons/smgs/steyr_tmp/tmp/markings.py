"""What is only drawn on: the line where the receiver's halves meet, the rings round the pins and the lettering.
The maker's name and badge are left out."""
from weapon_kit import mesh
from weapon_kit.markings import Decal

from .frame import PINS, PREFIX, Y, Z, mm

LINE = mm(0.32)
SPAN, ROWS = (180.0, 1130.0), (122.0, 252.0)
# (col, row) along the join on each side; the raised pad and the scallop round the port break it
SEAM = {1: (((196, 181), (631, 181)), ((752, 181), (763, 181)), ((801, 181), (1124, 181))),
        -1: (((196, 181), (618, 181)), ((746, 194.4), (905, 194.4), (905, 181), (1124, 181)))}
RINGS = {1: ((PINS[1][0], 3.3),), -1: ((PINS[0][0], 6.3), (PINS[1][0], 5.2))}
PATENTS = (("US Des 330 749", 129.6), ("US Des 328 120", 146.4))
CALIBRE = ("TMP 9x19", 769.0, 135.5, mm(2.9))

_made = {}


def _side(s):
    u0, u1 = sorted(s * Y(c) for c in SPAN)
    d = Decal(PREFIX + "_Marks" + ("Left" if s > 0 else "Right"), (u0, Z(ROWS[1]), u1 - u0, Z(ROWS[0]) - Z(ROWS[1])))
    for line in SEAM[s]:
        for a, b in zip(line, line[1:]):
            d.shape(mesh.strip([(s * Y(a[0]), Z(a[1])), (s * Y(b[0]), Z(b[1]))], LINE), 0.0, 0.0, 1.0)
    for (y, z), r in RINGS[s]:
        d.ring(s * y, z, mm(r), LINE)
    if s > 0:
        for text, row in PATENTS:
            d.text([text], Y(532), Z(row), height=mm(2.9), spacing=1.12, filled=True)
    else:
        d.text(["MADE IN AUSTRIA"], -Y(1024), Z(146.4), height=mm(3.7), spacing=1.06, filled=True)
    return d


def _bolt():
    text, col, row, size = CALIBRE
    u = -Y(col)
    d = Decal(PREFIX + "_MarksBolt", (u - mm(14), Z(row) - mm(5), mm(28), mm(7)))
    d.text([text], u, Z(row), height=size, spacing=1.1)
    return d


def decal(which):
    if which not in _made:
        _made[which] = _bolt() if which == "bolt" else _side(which)
    return _made[which]


def names():
    return [d.name for d in _made.values()]
