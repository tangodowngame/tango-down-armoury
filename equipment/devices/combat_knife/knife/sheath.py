"""The leather sheath: a folded and sewn body, the strip that hangs it, and the two halves of the retaining strap."""
import functools
import math

import numpy as np
from mathutils import Vector

from bomb.shapes import curve, frame

from . import sizes as z
from .shapes import Part, facing

LONG = z.RIBS[0][1] - z.RIBS[0][3]


@functools.lru_cache(maxsize=None)
def _ribs(per):
    """The outline's pairs of points, with `per` steps between those listed."""
    p = np.array(z.RIBS, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for t in (k / per for k in range(per)):
            m1, m2 = _slope(a, b, c), _slope(b, c, d)
            out.append((2 * t ** 3 - 3 * t ** 2 + 1) * b + (t ** 3 - 2 * t ** 2 + t) * m1
                       + (3 * t ** 2 - 2 * t ** 3) * c + (t ** 3 - t ** 2) * m2)
    return np.array(out + [p[-2]])


def _slope(a, b, c):
    """A tangent that does not overshoot where one stretch is much longer than the next."""
    one, two = b - a, c - b
    same = one * two > 0
    return np.where(same, 2 * one * two / np.where(same, one + two, 1), 0.0)


@functools.lru_cache(maxsize=None)
def _sewn():
    """The sewn edge as one line, from the mouth round the point to where the fold begins."""
    p = _ribs(24)
    up = [(x, h) for x, h in p[:, :2][::-1] if x > 172]
    return np.array([*map(tuple, p[:, 2:]), *up])


def _in_from_edge(points):
    line = _sewn()
    a, d = line[:-1], np.diff(line, axis=0)
    size = (d ** 2).sum(1)
    out = []
    for p in np.asarray(points, float):
        t = np.clip(((p - a) * d).sum(1) / size, 0, 1)
        out.append(math.sqrt((((a + t[:, None] * d) - p) ** 2).sum(1).min()))
    return np.array(out)


def _thick(q, rib, points, high):
    """Half the thickness at each point across one rib; q runs from 0 on the fold to 1 on the sewn edge."""
    away = _in_from_edge(points)
    out = []
    for share, d in zip(q, away):
        t = 5.1 + 1.05 * z.smooth((d - 12.2) / 6)
        if high:
            t -= 0.42 * math.exp(-((d - 12.3) / 0.9) ** 2)
            t -= 0.55 * math.exp(-((d - z.STITCH_IN) / 0.75) ** 2)
            t -= 0.12 * math.exp(-((d - 1.9) / 0.25) ** 2)
        if d < 1.0:
            t -= 1.0 - math.sqrt(max(0.0, 1 - (1 - d) ** 2))
        fold = 1 - z.smooth((rib[0] - 160) / 18)
        r = 6.5 / LONG
        if share < r:
            t *= 1 - fold + fold * math.sqrt(max(0.0, 1 - (1 - share / r) ** 2))
        out.append(t)
    return out


def _across(rib, share):
    return rib[0] + (rib[2] - rib[0]) * share, rib[1] + (rib[3] - rib[1]) * share


def surface(x, h):
    """How far out the front of the sheath stands at a point near its sewn edge."""
    return _thick([0.9], [0, 0, 0, 0], [(x, h)], False)[0]


def edge_path(inwards, step):
    """A line that keeps its distance from the sewn edge."""
    line = [Vector((x, h, 0)) for x, h in _sewn()]
    out = []
    for a, b in zip(line, line[1:]):
        d = (b - a).normalized()
        out.append((a + b) / 2 + Vector((-d.y, d.x, 0)) * inwards)
    return curve(out[::6] + [out[-1]], step)


def rivets():
    """Where the seam's rivets sit: x and h."""
    path = edge_path(z.RIVET_IN, 0.5)
    out = []
    for x in z.RIVETS_X:
        p = min((p for p in path if p.y < -2), key=lambda p: abs(p.x - x))
        out.append((p.x, p.y))
    return out


def _cavity():
    """Room for the blade, a little larger than it all round."""
    rings = []
    for x in (z.MOUTH, 108, 118, 130, 142, 154, 166, 174, 180.5):
        near = min(x, z.BLADE)
        up, down, t = z.top(near) + 1.1, z.edge(max(near, 12) if x < 12 else near) - 1.1, z.CAVITY
        k = min(1.0, (up - down) / 8)
        side = [(up, 1.1), (up - 0.7 * k, 2.5), (up - 2.2 * k, t), (down + 1.4 * k, t), (down, 1.7)]
        rings.append([(h, w) for h, w in side] + [(h, -w) for h, w in reversed(side)])
        rings[-1] = [(z.ROOT + x, h, w) for h, w in rings[-1]]
    return rings


def _stitch(s, a, b, out, skew):
    """One stitch, sunk at both ends; out points away from the leather."""
    side = (b - a).normalized().cross(out) * skew
    path = [a - side - out * 0.9]
    for k in range(1, 8):
        t = k / 8
        path.append(a.lerp(b, t) + side * (2 * t - 1) + out * (0.42 * math.sin(math.pi * t) ** 0.6 - 0.42))
    path.append(b + side - out * 0.9)
    s.tube(path, 0.62, 10, "thread")


def body(high):
    s = Part("body")
    if high:
        q = [6.5 / LONG * (1 - math.cos(math.pi / 2 * k / 10)) for k in range(11)]
        q += [6.5 / LONG + (1 - 6.5 / LONG) * k / 120 for k in range(1, 118)] + [1 - 0.6 / LONG, 1 - 0.3 / LONG, 1 - 0.1 / LONG, 1]
        q = sorted(set(q))
        ribs = _dense(1.0)
    else:
        q = [6.5 / LONG * (1 - math.cos(math.radians(a))) for a in (0, 25, 48, 70, 90)] + [1 - 18 / LONG, 1 - 12.3 / LONG, 1 - 1.0 / LONG, 1]
        ribs = _ribs(1)
    rings = []
    for rib in ribs:
        points = [_across(rib, share) for share in q]
        t = _thick(q, rib, points, high)
        front = [(z.ROOT + x, h, w) for (x, h), w in zip(points, t)]
        rings.append(front + [(a, b, -c) for a, b, c in reversed(front)])
    s.skin(rings, "hide", last=True, lay=False, sharp=50)
    hole = _cavity()
    s.skin(hole, "lining", last=True, weight=0.3, inward=True)
    lip = frame((z.ROOT + z.MOUTH, 0, 0), (0, -1, 0), (0, 0, 1))
    if high:
        # the mouth shows the cut edge of the leather, and of the welt between its two layers
        s.sheet([(t, h, 0) for _, h, t in _tidy(rings[0])], [[(t, h, 0) for _, h, t in hole[0]]], "cut", place=lip)
        for side in (1, -1):
            path = edge_path(z.STITCH_IN, z.STITCH)[:-1]
            for a, b in zip(path, path[1:]):
                ends = [Vector((z.ROOT + p.x, -side * (surface(p.x, p.y) - 0.05), p.y)) for p in (a, b)]
                _stitch(s, *ends, Vector((0, -side, 0)), 0.22 * side)
        for x, h in rivets():              # each rivet is closed over a flat burr behind
            s.turned([(3.1, -0.4), (3.1, 0.2), (2.9, 0.38), (1.6, 0.38), (1.3, 0.55), (0, 0.6)], 36, "brass",
                     facing(z.ROOT + x, h, -surface(x, h), True))
    else:
        s.sheet([(t, h, 0) for _, h, t in _tidy(rings[0])], [[(t, h, 0) for _, h, t in hole[0]]], "cut", place=lip)
        s.weld()
    return s


def _tidy(ring):
    return list(dict.fromkeys(tuple(round(c, 5) for c in p) for p in ring))


def _dense(step):
    fine = _ribs(60)
    out, last = [fine[0]], fine[0]
    for rib in fine[1:]:
        if max(math.dist(rib[:2], last[:2]), math.dist(rib[2:], last[2:])) >= step:
            out.append(rib)
            last = rib
    return out + ([fine[-1]] if out[-1] is not fine[-1] else [])


def _band(path, half, thick, wide_at, high, rounded=0.6, plain=False):
    """Rings for a strap whose middle follows path in two of the three directions; wide_at(share) narrows its ends."""
    rings, n = [], len(path)
    run = [0.0]
    for a, b in zip(path, path[1:]):
        run.append(run[-1] + math.dist(a, b))
    for i, p in enumerate(path):
        before, after = path[max(i - 1, 0)], path[min(i + 1, n - 1)]
        d = Vector((after[0] - before[0], after[1] - before[1])).normalized()
        out = Vector((d.y, -d.x))
        w = half * wide_at(run[i], run[-1] - run[i])
        c = min(rounded, thick * 0.45)
        if high:
            turn = [(math.pi / 2 * k / 5) for k in range(6)]
            quarter = [(c * math.sin(a), c * math.cos(a)) for a in turn]
        else:
            quarter = [(0.0, c), (c, 0.0)] if not plain else [(c, c)]
        section = [(w - c + a, thick / 2 - c + b) for a, b in quarter]
        section += [(w - c + a, -(thick / 2 - c + b)) for a, b in reversed(quarter)]
        if high:                 # points across the flats, so grooves and dents have something to move
            flats = [w - c - (2 * w - 2 * c) * k / 40 for k in range(1, 40)]
            section += [(x, -thick / 2) for x in flats]
            section += [(-a, b) for a, b in reversed(section[:12])]
            section += [(-x, thick / 2) for x in flats]
        else:
            section += [(-a, b) for a, b in reversed(section)]
        rings.append([(p[0] + out.x * b, p[1] + out.y * b, a) for a, b in section])
    return rings, run


def _path(points, step):
    return [(p.x, p.y) for p in curve([(a, b, 0) for a, b in points], step)]


def hanger(high):
    """One strip of leather: up behind the grip, over to make the belt loop, and down to two rivets on the back."""
    s = Part("hanger")
    fine = _path(z.HANGER, 0.8)
    if high:
        path = fine
    else:                        # points where the line bends, by how far a straight run would leave it
        path = _simplify(fine, 0.17, (9, 4, 2))
    rounded = lambda a, b: math.sqrt(max(0.0, 1 - (max(0.0, 11 - b) / 11) ** 2 * 0.72))
    rings, _ = _band(path, z.STRIP_HALF, z.LEATHER, rounded, high)
    rings = [[(a, c, b) for a, b, c in ring] for ring in rings]
    s.skin(rings, "strip", first=True, last=True, lay=False, sharp=60)
    if not high:                 # nobody sees the face that lies on the sheath
        s.bm.normal_update()
        s.drop(lambda c, n: n.x > 0.9 and c.y > 0.086 and c.x > -0.0095)
    # the strap runs across the back of the strip
    s.box((z.STRAP_S - z.STRAP_HALF, 16.1, -z.STRIP_HALF + 0.2), (z.STRAP_S + z.STRAP_HALF, 18.1, z.STRIP_HALF - 0.2), "strap", drop=("-y",))
    if high:
        for h in (11.4, -11.4):
            _sew(s, [(x, h) for x in (103, 125)], fine)
        _sew(s, [(103, h) for h in (-11.4, 11.4)], fine)
    return s


def _sew(s, ends, fine):
    """A straight row of stitches on the strip's outer face, where it lies on the back of the sheath."""
    a, b = (Vector((x, h, 0)) for x, h in ends)
    count = round((b - a).length / z.STITCH)
    down = [p for p in fine if p[1] < -7 and p[0] > 60][-60:]
    spots = []
    for k in range(count + 1):
        p = a.lerp(b, k / count)
        _, t = min((abs(q[0] - p.x), q[1]) for q in down)
        spots.append(Vector((p.x, -t + z.LEATHER / 2 - 0.02, p.y)))
    for p, q in zip(spots, spots[1:]):
        _stitch(s, p, q, Vector((0, 1, 0)), 0.22)


def _simplify(path, off, near_end):
    """The points a line needs to stay within off of its curve, and some near its end where it narrows."""
    keep = {0, *(len(path) - 1 - k for k in near_end)}

    def split(i, j):
        a, d = Vector(path[i]), Vector(path[j]) - Vector(path[i])
        far, at = 0.0, None
        for k in range(i + 1, j):
            v = Vector(path[k]) - a
            gap = abs(v.x * d.y - v.y * d.x) / d.length
            if gap > far:
                far, at = gap, k
        if far > off:
            split(i, at)
            split(at, j)
        else:
            keep.add(j)
    split(0, len(path) - 1)
    return [path[k] for k in sorted(keep)]


def studs(high):
    """The domed heads of the rivets, on the seam and on the strip."""
    s = Part("rivets")
    spots = [facing(z.ROOT + x, h, surface(x, h)) for x, h in rivets()]
    spots += [facing(s_, h, z.HANGER[-1][1] - z.LEATHER / 2, True) for s_, h in z.HANGER_RIVETS]
    for spot in spots:
        if high:
            s.turned([(3.35, -0.5), (3.35, 0.15), *((3.35 * math.cos(a), 0.15 + 1.4 * math.sin(a)) for a in (math.pi / 2 * k / 12 for k in range(1, 12))),
                      (0, 1.55)], 48, "brass", spot)
        else:
            s.turned([(3.35, -0.5), (3.0, 0.85), (0, 1.55)], 14, "brass", spot, sharp=70)
    return s


def _strap(upper):
    """The middle of one half of the strap, h and t: from its hinge line round the grip to the front."""
    a, b = z.grip(z.STRAP_S)
    side = 1 if upper else -1
    out = [(z.PIVOT[0] - 0.1, z.PIVOT[1] - 0.9), (z.PIVOT[0] + 0.3, z.PIVOT[1] + 1.6), (a + 2.0, -11.0), (a + 2.15, -5.5)]
    for deg in range(0, 126, 9):
        turn = math.radians(deg)
        gap = 2.15
        if upper:                # this half lies over the other
            h = (a + gap) * math.cos(turn)
            gap += 2.15 * z.smooth((15.0 - h) / 6.0) if deg > 0 else 0.0
        h, t = z.oval(a + gap, b + gap, turn)
        if h < z.STUD_H - 8.6 if upper else h < -z.STUD_H - 7.4:
            break
        out.append((h, t))
    return [(side * h, t) for h, t in out]


def strap(upper, high):
    s = Part("strap_cap" if upper else "strap_stud")
    fine = _path(_strap(upper), 0.6)
    path = fine if high else _simplify(fine, 0.09, (6, 3))
    narrow = lambda a, b: math.sqrt(max(0.0, 1 - (max(0.0, 6 - b) / 6) ** 2 * 0.62))
    rings, _ = _band(path, z.STRAP_HALF, z.STRAP_THICK, narrow, high, 0.5, plain=True)
    s.skin([[(z.STRAP_S + c, a, b) for a, b, c in ring] for ring in rings], "strap", first=True, last=True, lay=False, sharp=60)
    _, t = min((abs(p[0] - z.STUD_H), p[1]) for p in fine)
    spot = facing(z.STRAP_S, z.STUD_H, t + z.STRAP_THICK / 2)
    if upper:
        if high:
            s.turned([(6.2, -0.4), (6.2, 0.5), *((6.2 - 0.9 + 0.9 * math.cos(a), 0.5 + 0.9 * math.sin(a)) for a in (math.pi / 2 * k / 6 for k in range(1, 7))),
                      (4.6, 1.62), (3.0, 2.0), (1.5, 2.2), (0, 2.25)], 72, "brass", spot)
        else:
            s.turned([(6.2, -0.4), (6.1, 0.8), (5.1, 1.5), (0, 2.25)], 16, "brass", spot, sharp=70)
    else:
        if high:
            s.turned([(3.2, -0.3), (3.0, 0.3), (2.8, 0.6), (3.0, 1.1), (2.6, 1.6), (0, 1.8)], 48, "brass", spot)
        else:
            s.turned([(3.2, -0.3), (2.9, 1.3), (0, 1.8)], 12, "brass", spot, sharp=50)
    return s
