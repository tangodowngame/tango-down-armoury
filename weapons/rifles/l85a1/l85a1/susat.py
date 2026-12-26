"""The SUSAT: a 4x sight with its prism housing over a sprung bracket, clamped to the receiver's rail
in place of the carry handle. Read from the right side of picture imfdb-02 and the left of imfdb-03."""
import math

from weapon_kit import mesh
from weapon_kit.maker import TURNED
from weapon_kit.shapes import side_slab

from . import frame, shading
from .frame import P, Y, Z, made, mm, section

SCALE = 2.0  # that picture's pixels in this one's


def _col(c):
    return 790 + (c - 395) * SCALE


def _row(r):
    return 180 + (r - 121) * SCALE


def _at(c, r):
    return P(_col(c), _row(r))


def _pts(*rows):
    return [(*_at(p[0], p[1]), mm(p[2]) if len(p) > 2 else 0.0) for p in rows]


AXIS = 47.6
AXIS_Z = Z(_row(AXIS))
MOUNT = _pts((305, 110.5, 1), (346, 110.5, 2), (360, 101.5, 3), (371, 101.5, 3), (380, 108, 2), (419, 108, 2), (427, 100.5, 2),
             (474, 100.5, 1), (476, 121.2, 0.5), (305, 120.4, 0.5))
BRACKET = _pts((302.5, 81, 1), (315, 79.5, 0), (440, 79.5, 0), (478, 79.5, 3), (485.5, 83, 3), (485.5, 91, 3), (478, 95, 3), (456, 95, 1.5),
               (452, 91.8, 1), (366, 91.8, 3), (351, 101, 3), (344, 105.5, 1), (305.5, 105.5, 1))
WHEELS = (367, 429)


def _mount(bm):
    mesh.slab(bm, MOUNT, -mm(13.6), mm(13.6), mm(1.0), steps=1, segs=2)
    # the left jaw, scalloped round its two clamp screws
    jaw = _pts((330, 104, 2), (352, 104, 3), (360, 100, 4), (374, 100, 4), (382, 106.5, 4), (414, 106.5, 4), (422, 100, 4), (437, 100, 4),
               (444, 106, 2), (444, 120, 0.5), (330, 120, 0.5))
    mesh.slab(bm, jaw, mm(12), mm(17.4), mm(0.8), steps=1, segs=2)
    for c in WHEELS:
        mesh.lathe(bm, [(-mm(1), 0), (-mm(1), mm(5.6)), (mm(3.6), mm(5.6)), (mm(4.4), mm(4.8)), (mm(4.4), mm(2.4)), (mm(3.4), mm(2.0))],
                   (mm(17.4), *_at(c, 110)), (1, 0, 0), 12)


def _mount_cuts(bm):
    mesh.extrude_y(bm, section((8.3, 190), (8.3, 175), (10.8, 171), (10.8, 165)), Y(1000), Y(500))
    # hollow between the jaws at the middle, where the spring's post stands
    mesh.box(bm, (-mm(6), Y(_col(424)), Z(_row(111))), (mm(6), Y(_col(374)), Z(_row(90))))


def _bracket(bm):
    mesh.slab(bm, BRACKET, -mm(10.5), mm(10.5), mm(1.2), steps=1, segs=2)
    for side in (1, -1):  # the pivot at the front
        mesh.lathe(bm, [(-mm(2), 0), (-mm(2), mm(5.6)), (mm(2.2), mm(5.6)), (mm(3.0), mm(4.8)), (mm(3.0), mm(3.4)), (mm(2.2), mm(3.0)), (mm(2.2), 0)],
                   (side * mm(10.5), *_at(466, 84)), (side, 0, 0), 12)
    # the pivot's link to the mount, the spring's post and the elevation screw at the rear
    mesh.slab(bm, _pts((455, 88), (471, 88), (471, 104), (455, 104)), -mm(8), mm(8), mm(0.6), steps=1)
    mesh.cylinder(bm, (0, Y(_col(391)), Z(_row(112))), (0, Y(_col(391)), Z(_row(86))), mm(3.4), 10)
    mesh.cylinder(bm, (0, Y(_col(322)), Z(_row(111.7))), (0, Y(_col(322)), Z(_row(90))), mm(4.6), 12)
    # the feet that carry the sight
    for a, b in ((341, 352), (438, 450)):
        for side in (1, -1):
            side_slab(bm, side, _pts((a, 60, 1), (b, 60, 1), (b, 82), (a, 82)), mm(8.4), mm(12.4), mm(0.8))


def _dial(bm):
    line = [(0, 0), (0, mm(8.2)), (mm(8.0), mm(8.2)), (mm(8.6), mm(7.6)), (mm(8.6), 0)]
    mesh.lathe(bm, line, (0, Y(_col(322)), Z(_row(86.5))), (0, 0, 1), 14)


def _oval(col, half, top, low, n, lean=0.0, count=20):
    """A rounded section; `lean` slopes it, in picture pixels, from its top back to its bottom."""
    zt, zb = Z(_row(top)), Z(_row(low))
    mid, reach = (zt + zb) / 2, (zt - zb) / 2
    out = []
    for k in range(count):
        a = 2 * math.pi * k / count
        c, s = math.cos(a), math.sin(a)
        x = math.copysign(abs(c) ** (2 / n), c) * mm(half)
        z = mid + math.copysign(abs(s) ** (2 / n), s) * reach
        out.append((x, Y(_col(col - lean * (zt - z) / (zt - zb))), z))
    return out


BODY = ((336, 15.8, 26.5, 69, 2.2), (356, 16.2, 25, 71, 2.4), (366, 16.6, 23.5, 76, 3.0), (373, 17.6, 23, 78.6, 3.8),
        (382, 20.0, 22.6, 78.8, 4.2), (390, 21.2, 22.4, 78.8, 4.4), (399, 21.6, 22.4, 78.8, 4.4), (408, 21.0, 22.6, 78.8, 4.4),
        (416, 19.2, 23, 78.6, 4.0), (423, 16.8, 23.6, 77.5, 3.2), (430, 16.4, 24, 71.5, 2.5), (450, 16.8, 24, 71, 2.4))
HOOD = ((470, 17.4, 23.6, 71, 2.4, 6), (479, 17.8, 23, 71.4, 2.4, 14), (489, 18.4, 22.4, 71.8, 2.4, 20.5))


def _body(bm):
    outer = [_oval(*s) for s in BODY] + [_oval(*s) for s in HOOD]
    rim = _oval(488.6, 16.6, 25.0, 69.4, 2.4, 19.6)
    seat = _oval(462, 15.2, 27, 67.5, 2.3, 2)
    mesh.loft(bm, outer + [rim, seat])
    # the emergency sight along the top: a blade behind, a notch in front
    mesh.slab(bm, _pts((346, 21), (358, 21, 1), (355, 19, 1), (351.5, 18.6), (350.4, 10, 0.4), (347.8, 10, 0.4), (347, 19)) , -mm(1.3), mm(1.3), mm(0.3), steps=1)
    mesh.slab(bm, _pts((343, 27), (366, 27), (362, 21.5, 1), (343, 21.5, 1)), -mm(4.4), mm(4.4), mm(0.6), steps=1)
    for side in (1, -1):
        side_slab(bm, side, _pts((476, 27), (489, 27), (489.4, 20, 2), (482.5, 16.4, 2), (478, 17.5, 1.5)), mm(1.5), mm(4.4), mm(0.5))
    for side, c, r, high in ((-1, 364, 7.6, 7.4), (1, 366, 5.2, 5.0)):
        mesh.lathe(bm, [(-mm(6), 0), (-mm(6), mm(r)), (mm(high - 0.8), mm(r)), (mm(high), mm(r - 0.8)), (mm(high), 0)],
                   (side * mm(16), *_at(c, 61)), (side, 0, 0), 16)


def _glass(bm):
    mesh.loft(bm, [_oval(464.5, 15.6, 26.4, 68, 2.3, 2), _oval(467, 15.4, 26.8, 67.6, 2.3, 2)])
    y = Y(_col(309))
    mesh.lathe(bm, [(0, 0), (0, mm(13.4)), (mm(2), mm(13.4)), (mm(2), 0)], (0, y, AXIS_Z), (0, 1, 0), 20)


def _eyecup(bm):
    at = Y(_col(302.5))
    line = [(302.5, 13.0), (302.5, 17.6), (303.4, 18.8), (307.5, 19.2), (309.5, 18.5), (318.5, 17.9), (335, 17.9), (338.4, 17.2),
            (338.4, 12.8), (309, 12.8), (308, 13.6)]
    mesh.lathe(bm, [(at - Y(_col(c)), mm(r)) for c, r in line], (0, at, AXIS_Z), (0, -1, 0), 20, closed=True)


def _marks(bm):
    """The two red spots on the right that warn of the sealed light source."""
    for x, c, r in ((17.2, 456, 60), (21.0, 404, 71)):
        mesh.lathe(bm, [(-mm(3), 0), (-mm(3), mm(1.7)), (mm(0.6), mm(1.7)), (mm(1.2), mm(1.1)), (mm(1.2), 0)], (-mm(x), *_at(c, r)), (-1, 0, 0), 8)


def build():
    m = made.into(frame.SUSAT)
    mount = m("SusatMount", _mount, shading.ALLOY_DARK, 0.3, (0.0, Y(_col(395)), Z(178.6)), segments=1, cut=_mount_cuts)
    bracket = m("SusatBracket", _bracket, shading.ALLOY_DARK, 0.3, (0.0, *_at(466, 84)), segments=1, angle=100, parent=mount)
    m("SusatDial", _dial, shading.OPTIC, 0.3, (0.0, Y(_col(322)), Z(_row(86.5))), segments=1, angle=TURNED, parent=bracket)
    m("SusatBody", _body, shading.OPTIC, 0.25, segments=1, angle=100, parent=bracket)
    m("SusatGlass", _glass, shading.GLASS, 0.15, segments=1, angle=TURNED, parent=bracket)
    m("SusatEyecup", _eyecup, shading.RUBBER, 0.3, segments=1, angle=TURNED, parent=bracket)
    m("SusatSpots", _marks, shading.RED, 0.15, segments=1, angle=TURNED, parent=bracket)
