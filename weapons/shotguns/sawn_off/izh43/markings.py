"""Light scroll engraving on the action's sides, and where the wood is chequered."""
import math

import numpy as np

from weapon_kit import markings, mesh
from weapon_kit.mesh import Vector

from . import action
from .frame import FRAME, PREFIX, P, line, mm

SIGN = {"left": 1, "right": -1}
SIDES = (316.0, 402.0, 38.0, 71.0)  # columns and rows
CHEQUERED = (150.0, 570.0, 30.0, 132.0)
GRIP = [(244.5, 77.5), (236, 72.3), (224, 73.5), (212, 76.3), (200, 80.5), (190, 85), (170, 102), (157, 119), (168, 127), (178, 127),
        (184.5, 118), (192.5, 107), (201, 98), (212, 90.5), (226, 85.5)]
FOREND = [(453, 57.5), (458, 50), (466.5, 41.4), (480, 40.6), (520, 38.3), (562, 35.9), (556, 41.5), (549, 48.5), (520, 51.0), (500, 52.8),
          (470, 55.8)]
MARGIN = mm(1.5)
BOOST = 1.7


def _window(s, box):
    c0, c1, r0, r1 = box
    u0, u1 = sorted(s * P(c, r0)[0] for c in (c0, c1))
    v0, v1 = P(c0, r1)[1] - mm(1), P(c1, r0)[1] + mm(1)
    return u0, v0, u1 - u0, v1 - v0


def _tris(points):
    from mathutils.geometry import tessellate_polygon
    return [np.array([points[i] for i in t]) for t in tessellate_polygon([[Vector((*p, 0.0)) for p in points]])]


class _Sheet(markings.Decal):

    def __init__(self, name, side, box):
        self.s = SIGN[side]
        super().__init__(PREFIX + name + side.title(), _window(self.s, box))

    def _at(self, points):
        return [(self.s * y, z) for y, z in points]

    def stroke(self, points, width):
        """A cut along (y, z) points: one width in millimetres, or a list in metres."""
        n = len(points)
        widths = width if isinstance(width, list) else [mm(width)] * n
        out = self._at(mesh.strip(points, widths))
        for k in range(n - 1):
            a, b, c, d = out[k], out[k + 1], out[-k - 2], out[-k - 1]
            self.tris += [np.array([a, b, c]), np.array([a, c, d])]

    def patch(self, points):
        self.tris += _tris(self._at(points))


def _curl(p, along, side, r, turns=1.35, shrink=0.82):
    """A spiral that leaves a stem at p in the stem's own direction and winds in on its left (1) or right (-1)."""
    out = Vector((-along.y, along.x)) * side
    c, n = p + out * r, int(24 * turns)
    start, way = math.atan2(-out.y, -out.x), side
    return c, [tuple(c + Vector((math.cos(start + way * a), math.sin(start + way * a))) * r * (1 - shrink * k / n))
               for k, a in ((k, 2 * math.pi * turns * k / n) for k in range(n + 1))]


def _leaf(d, p, along, length, bend):
    """A small pointed leaf, cut as one stroke that swells and thins."""
    n = Vector((-along.y, along.x)) * bend
    points = [tuple(p + along * length * t + n * length * 0.45 * t * t) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
    d.stroke(points, [mm(w) for w in (0.18, 0.52, 0.58, 0.40, 0.10)])


def _engrave(d):
    # a line just inside the edge of each side, round the front and back along the floor
    front = [P(384 + 10.3 * math.cos(math.radians(a)), 53.7 + 10.3 * math.sin(math.radians(a))) for a in range(-70, 41, 8)]
    d.stroke([P(349, 45.0), *front, P(368, 61.6), P(349, 63.4), P(331, 64.6)], 0.30)
    stem = action.curve(line([(388.5, 55.0), (381, 57.4), (373.5, 53.0), (366, 51.6), (358.5, 56.4), (351, 57.6), (343.5, 52.4), (336, 50.6),
                              (330.5, 53.6)]), 60)
    d.stroke(stem, [mm(0.42 - 0.10 * k / 59) for k in range(60)])
    # the picture's rows run down, so its left is this frame's right
    for k, side, r in ((3, 1, 3.6), (11, -1, 2.8), (19, 1, 3.9), (27, -1, 3.3), (34, 1, 3.6), (42, -1, 3.8), (50, 1, 3.4)):
        p = Vector(stem[k])
        along = (Vector(stem[k + 1]) - Vector(stem[k - 1])).normalized()
        c, curl = _curl(p, along, side, mm(r))
        d.stroke(curl, [mm(0.40 - 0.22 * i / (len(curl) - 1)) for i in range(len(curl))])
        for i in (5, 9, 13, 17):
            q = Vector(curl[i])
            t, away = (Vector(curl[i + 1]) - Vector(curl[i - 1])).normalized(), (q - c).normalized()
            _leaf(d, q + away * mm(0.25), (t * 0.75 + away * 0.65).normalized(), mm(1.75 - 0.05 * i), -side)
        d.dot(d.s * c.x, c.y, mm(0.42))
    # a row of short cuts beside the wood
    edge = action.curve(line(action.JOINT[4:-1]), 27)
    for a, b in zip(edge, edge[1:]):
        t = (Vector(b) - Vector(a)).normalized()
        n = Vector((-t.y, t.x)) if -t.y < 0 else Vector((t.y, -t.x))
        p = Vector(a)
        d.stroke([tuple(p + n * mm(1.3)), tuple(p + n * mm(2.0) + t * mm(0.2)), tuple(p + n * mm(2.7) + t * mm(0.5))], [mm(0.4), mm(0.28), mm(0.1)])


_made = {}


def engraving(side):
    if ("e", side) not in _made:
        d = _made["e", side] = _Sheet("_Engraving", side, SIDES)
        _engrave(d)
    return _made["e", side]


def chequering(side):
    """Red is the chequered panel with its border, green the points inside the border."""
    if ("c", side) not in _made:
        d = _made["c", side] = _Sheet("_Chequering", side, CHEQUERED)
        for outline in (GRIP, FOREND):
            points = line(outline)
            d.patch(points)
            d.fill_tris += _tris(d._at(mesh.offset(points, MARGIN)))
    return _made["c", side]


def names():
    return [PREFIX + kind + s.title() for kind in ("_Engraving", "_Chequering") for s in SIGN]


def on_sides(face):
    c, n = face.calc_center_median(), face.normal
    return abs(n.x) > 0.9 and abs(c.x) > mm(20)


__all__ = ["BOOST", "FRAME", "chequering", "engraving", "names", "on_sides"]
