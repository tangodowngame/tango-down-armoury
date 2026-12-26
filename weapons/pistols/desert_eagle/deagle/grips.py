"""The one-piece rubber grip that wraps round the back of the handle, its sides grained like leather."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, fine_cut, relief
from weapon_kit.pistol.curve import curve
from weapon_kit.shapes import lerp_line

from . import shading
from .frame import MM, RELIEF, P, made, mm

# half the pistol's width over the grip by row, in mm
WIDTH = ((140, 15.7), (175, 16.3), (215, 17.0), (260, 17.6), (320, 17.7), (375, 17.6), (400, 17.3))


def half(row):
    return lerp_line(WIDTH, row)


def _edge(points, reach=0.8, drop=1.2, less=0.0):
    return tuple((c, r, half(r) - less, reach, drop) for c, r in points)


# round the panel from its lower rear corner: the foot, up the front edge, over the top and down the wedge
FOOT = tuple((c, 399.8, x, 0.5, 0.8) for c, x in ((655, 16.8), (632, 16.2), (608, 16.0), (584, 16.2), (562, 16.6), (547, 16.9)))
FRONT = _edge(((540.6, 399.6), (536, 397.6), (532.6, 393.4), (530, 386.4), (527.6, 374), (524, 353), (518.6, 322), (512.6, 286), (506.6, 246), (501.4, 210), (498.6, 188)), less=0.4)
# the right side's shoulder is higher than the left's, which leaves room for the slide stop
SHOULDER = {1: 171.2, -1: 163.4}
WEDGE = _edge(((606, 144.4), (608.6, 152), (613, 169), (619, 190), (625, 211), (629.6, 226.0)), 0.8, 1.2)
# round the back: (column, row, how far forward the rounding begins in mm)
BACK = ((645.0, 229.2, 5.4), (645.8, 236, 6.6), (649.6, 251, 8.6), (655.6, 272, 9.8), (663.4, 294, 10.4), (672, 313, 10.6), (680, 329, 10.6), (686.8, 342.6, 10.6), (690.8, 354, 10.6), (692.8, 366, 10.6),
        (693.0, 380, 10.6), (692.4, 392, 10.6), (690.6, 400.5, 10.6))
# the edge of the shallow scoop along the foot
ARC = ((556, 394.6), (570, 391.4), (588, 389.2), (608, 388.4), (628, 389.2), (642, 391.4))
LINES = [tuple((c, r, half(r)) for c, r in ARC)] + \
    [tuple((c0 + (c1 - c0) * k / 2, r, half(r)) for k in range(3)) for r, c0, c1 in ((186, 508, 602), (215, 512, 606), (260, 520, 604), (320, 530, 628))]

HOLLOW_HALF = 13.9
HOLLOW = ((480, 412), (694, 412), (679, 397), (673.4, 372), (657.4, 330), (639.4, 284), (627.4, 246), (623.6, 226), (602, 120), (480, 120))
# cut away on the right round the magazine catch's keeper
CATCH = ((485, 190), (497, 190), (503, 193), (511, 199.6), (513.4, 206.4), (512, 213), (506, 217.6), (485, 219))


def _top(row):
    k = row - 171.2
    return _edge(((497.2, 176 + k), (497.2, 171.6 + k), (500, row), (535, row), (569, row), (572.6, row - 1.2), (573.2, row - 5), (573.2, 146), (574.6, 142.6), (590, 142.2), (602, 142.4)), 0.6, 1.0, 0.3)


def _back(c, r, reach):
    x = half(r)
    return c, r, c - reach * MM, min(max(r, 231.4), 398.4), x, x - 3.6


def _panel(bm):
    sides = []
    # a line just inside the rounding keeps its shading even
    rim = [(c - (reach + 2.4) * MM, max(r, 233.4), half(r)) for c, r, reach in curve(BACK, 0.12)[1:-1]]
    for side, row in SHOULDER.items():
        edge = [*FOOT, *curve(FRONT, 0.14), *_top(row), *WEDGE, *(_back(*p) for p in curve(BACK, 0.12))]
        sides.append(RELIEF._side(bm, [RELIEF.edge(edge, 4)], [*LINES, rim], side)[0])
    relief._band(bm, *sides)


def _hollow(bm):
    mesh.prism(bm, [P(*p) for p in HOLLOW], -mm(HOLLOW_HALF), mm(HOLLOW_HALF))


def _catch_room(bm):
    mesh.prism(bm, [P(*p) for p in curve(CATCH[1:-1])] + [P(*CATCH[-1]), P(*CATCH[0])], -mm(25), -mm(HOLLOW_HALF - 1))


def build():
    grip = made("Grip", _panel, shading.GRIP, 0.3, angle=TURNED, segments=1)
    for cut in (_hollow, _catch_room):
        fine_cut(grip, cut)
