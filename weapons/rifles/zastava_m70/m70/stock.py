"""The underfolding stock: two pressed arms that turn together on a hinge through the receiver's rear,
and a butt plate that turns on their ends."""
import math

from weapon_kit import mesh
from weapon_kit.shapes import crease, lerp_line, side_slab

from . import shading
from .frame import HINGE, PLATE, made, mm

_BACK = (PLATE[0] - HINGE[0], PLATE[1] - HINGE[1])
LENGTH = math.hypot(*_BACK)
INNER, OUTER, WEB = mm(22.0), mm(27.4), mm(25.7)
# along the arm from the hinge, above its middle, corner radius, all in mm
END = LENGTH * 1000 + 7.4
ARM = [(4, 15.6, 0), (15, 13.6, 12), (33, 7.3, 34), (END, 7.3, 7.1), (END, -7.3, 7.1), (33, -7.3, 34), (15, -13.6, 12),
       (4, -15.6, 0)]
HOLLOW = [(30, 5.7, 2), (210, 5.7, 2), (210, -5.7, 2), (30, -5.7, 2)]
FORK = [(214, 20, 0), (260, 20, 0), (260, -20, 0), (214, -20, 0)]
PRESSING = [(155.5, 2.6, 1.2), (180, 2.6, 1.2), (180, 0.0, 1.2), (155.5, 0.0, 1.2)]
RIVETS = (37.5, 69.5, 193.5, 207.8)
RIM, DISC, HEAD = mm(17.2), mm(13.3), mm(12.5)

# the butt plate from its pivot: mm down, and how far its rear face stands from there (minus is behind)
FACE = [(-23.0, -13.3), (-18.0, -13.0), (-12.0, -12.2), (-6.0, -11.4), (0.7, -11.1), (8.0, -11.2), (15.7, -11.9),
        (28.0, -14.0), (41.4, -16.7), (54.9, -20.0), (68.4, -23.5), (80.8, -26.7), (91.0, -29.3), (103.0, -32.2)]
STRIP = 7.5  # half width of the pressing
MIDDLE, TURN, ROUND = 16.7, 65.3, 30.0  # the U: half width to the strip's middle, where its end begins, how long that is
DEEP, WALL = 7.0, 1.6
EAR = 8.2


def _arm(points):
    """(along, above, radius) in mm on the arm to (y, z, radius)."""
    u = (_BACK[0] / LENGTH, _BACK[1] / LENGTH)
    v = (-u[1], u[0])
    return [(HINGE[0] + mm(a) * u[0] + mm(b) * v[0], HINGE[1] + mm(a) * u[1] + mm(b) * v[1], mm(r)) for a, b, r in points]


def _head(bm, s, at, r, x0, x1, segs=16):
    n = x1 - x0
    mesh.lathe(bm, [(0, r), (n - mm(0.5), r), (n, r - mm(0.7))], (s * x0, *at), (s, 0, 0), segs)


def _arms(bm):
    for s in (1, -1):
        side_slab(bm, s, _arm(ARM), INNER, OUTER, mm(1.6), steps=1, segs=3)
        # the dished end that turns on the hinge
        mesh.lathe(bm, [(INNER, RIM - mm(1.0)), (INNER + mm(1.0), RIM), (mm(28.6), RIM), (mm(29.7), RIM - mm(1.1)),
                        (mm(29.7), DISC + mm(1.0)), (mm(28.8), DISC), (mm(26.4), DISC)], (0, *HINGE), (s, 0, 0), 24)


def _arms_cuts(bm):
    for s in (1, -1):
        side_slab(bm, s, _arm(HOLLOW), mm(18), WEB)
        side_slab(bm, s, _arm(FORK), mm(18), mm(24.9))
        side_slab(bm, s, _arm(PRESSING), OUTER - mm(0.8), OUTER + mm(4), segs=4)


def _rivets(bm):
    for s in (1, -1):
        for a in RIVETS:
            y, z, _ = _arm([(a, -0.6, 0)])[0]
            _head(bm, s, (y, z), mm(2.7), OUTER - mm(0.5), OUTER + mm(1.3), 10)
        # the pin the butt plate turns on
        _head(bm, s, PLATE, mm(5.0), mm(21.6), OUTER + mm(1.4), 14)


def _hinge(bm):
    """The bosses on the receiver and the hinge's heads. The left one has the button that lets the stock go."""
    at = (0, *HINGE)
    for s in (1, -1):
        mesh.lathe(bm, [(mm(17.4), mm(14.6)), (mm(21.4), mm(14.6)), (mm(21.4), HEAD), (mm(28.3), HEAD), (mm(28.9), HEAD - mm(0.6)),
                        (mm(28.9), mm(8.0)), (mm(30.0), mm(7.4)), (mm(30.0), mm(5.4)), (mm(28.6), mm(5.2))], at, (s, 0, 0), 20)
    mesh.lathe(bm, [(mm(28.0), mm(3.6)), (mm(30.6), mm(3.6)), (mm(31.5), mm(2.2))], at, (-1, 0, 0), 14)


def _button(bm):
    mesh.lathe(bm, [(mm(26.5), mm(4.7)), (mm(32.2), mm(4.7)), (mm(33.0), mm(3.9)), (mm(33.2), mm(1.4))], (0, *HINGE), (1, 0, 0), 16)


def _path():
    """(across, down, outward direction) along the plate's U, in mm."""
    downs = [-23.0, -21.6, -16.0, -EAR, -6.6, -3.6, 0.0, 3.6, 6.6, EAR, 15.7, 28.0, 41.4, 54.9]
    side = [(MIDDLE, d, (1.0, 0.0)) for d in downs]
    turn = []
    for k in range(13):
        c, s = math.cos(math.pi * k / 12), math.sin(math.pi * k / 12)
        n = math.hypot(ROUND * c, MIDDLE * s)
        turn.append((MIDDLE * c, TURN + ROUND * s, (ROUND * c / n, MIDDLE * s / n)))
    return side + turn + [(-x, d, (-o[0], o[1])) for x, d, o in reversed(side)]


def _butt_plate(bm):
    """A strip bent to a U with its outer edge turned forward, which runs on to the pivot at the arms."""
    path = _path()
    rings = []
    for i, (x, down, out) in enumerate(path):
        tip = i in (0, len(path) - 1)
        w, deep = STRIP * (0.8 if tip else 1.0), DEEP - (2.4 if tip else 0.0)

        def at(a, ahead):
            v = down + a * out[1]
            return (mm(x + a * out[0]), PLATE[0] - mm(lerp_line(FACE, v) + ahead), PLATE[1] - mm(v))
        ear = max(deep, math.sqrt(EAR ** 2 - down ** 2) - lerp_line(FACE, down)) if abs(down) < EAR else deep
        inner = w - WALL
        rings.append([at(-w, WALL), at(-w, 0.4), at(-w + 0.6, 0.0), at(w - 1.6, 0.0), at(w, 1.6), at(w, ear), at(inner, ear),
                      at(inner, 4.4), at(inner - 2.6, WALL)])
    mesh.loft(bm, rings)


def build():
    steel = shading.STEEL
    crease(made("StockHinge", _hinge, shading.PINS, 0.2, (0.0, *HINGE), 179, segments=1), 35)
    crease(made("StockButton", _button, shading.PINS, 0.2, (0.0, *HINGE), 179, segments=1), 35)
    arms = made("StockArms", _arms, steel, 0.25, (0.0, *HINGE), 179, sharp=38, segments=1, cut=_arms_cuts)
    crease(made("StockRivets", _rivets, shading.PINS, 0.2, (0.0, *HINGE), 179, segments=1, parent=arms), 35)
    crease(made("ButtPlate", _butt_plate, steel, 0.2, (0.0, *PLATE), 179, segments=1, parent=arms), 45)
