"""The tube with its cap and striking plate, the hand guard and the front handle's mountings."""
import math

from mathutils import Vector
from mathutils.geometry import convex_hull_2d

from bomb.shapes import frame, inset, rrect

from . import sizes as z
from .shapes import ALONG, BACKWARD, Solid, circle


def side_frame(side):
    """A place on the hinge line looking out to one side: its local z is the distance from the tube's middle."""
    return frame((z.HINGE_U, 0, 0), (0, 0, 1) if side > 0 else (1, 0, 0), (1, 0, 0) if side > 0 else (0, 0, 1))


def on_tube(points, side):
    """Lift local points to the tube's surface, seen from the side."""
    return [(x, y, math.sqrt(z.TUBE_R ** 2 - (x if side > 0 else y) ** 2)) for x, y, *_ in points]


def tube_dent(angle, u):
    off = 0.0
    for at, turn, reach, depth in z.TUBE_DINGS:
        round_by = (angle - math.radians(turn) + math.pi) % (2 * math.pi) - math.pi
        d = math.hypot(u - at, round_by * z.TUBE_R) / reach
        off += depth * math.exp(-2.5 * d * d)
    return off


def tube(high):
    s = Solid("tube")
    r, (back, front) = z.TUBE_R, z.GUARD_U
    if not high:
        s.turned([(0, 0), (48, 0), (51, 3), (r, 7), (r, back - 5), (r + 4.5, back + 0.5), (r + 4.5, front - 0.5),
                  (r, front + 5), (r, z.PLATE_U - 5), (r + 4.5, z.PLATE_U + 0.5)], 40, "paint", ALONG, skip=(5,))
    else:
        s.turned([(0, 0), (48, 0), (51, 3), (51, 9)], 120, "paint", ALONG)
        s.turned([(50, 5), (r, 7)] + [(r, u) for u in range(9, int(z.PLATE_U) + 2, 2)], 160, "paint", ALONG,
                 dent=tube_dent)
        for u, radius, half in ((5.2, 51.0, 2.6), (back - 0.6, r + 0.8, 3.7), (front + 0.6, r + 0.8, 3.7),
                                (z.PLATE_U - 0.6, r + 0.8, 3.7)):
            s.bead(circle(radius, 160, u), half, "paint", ALONG, pitch=3.0)
    return s


def plate_outline(high):
    steps, along = (12, 90) if high else (3, 5)
    corners = [Vector(p[:2]) for p in rrect(z.PLATE, z.PLATE, z.PLATE_CORNER, steps)]
    out = []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        parts = along if (b - a).length > 30 else 1
        out += [a.lerp(b, k / parts) for k in range(parts)]
    return out


def bruised(outline, share=1.0):
    out = []
    for p in outline:
        depth = sum(d * math.exp(-2 * ((p.x - v) ** 2 + (p.y - w) ** 2) / reach ** 2) for v, w, reach, d in z.RIM_DINGS)
        out.append(p - p.normalized() * depth * share)
    return out


def face_depth(v, w):
    depth = 0.0
    for a, b, reach, deep in z.FACE_DENTS:
        depth += deep * math.exp(-2.5 * (((v - a) ** 2 + (w - b) ** 2) / reach ** 2) ** 1.4)
    here = Vector((v, w))
    for a, b, c, d, half, deep in z.FACE_GOUGES:
        start, run = Vector((a, b)), Vector((c - a, d - b))
        t = max(0.0, min(1.0, (here - start).dot(run) / run.length_squared))
        depth += deep * math.sin(math.pi * (0.12 + 0.8 * t)) * math.exp(-((here - start - run * t).length / half) ** 2)
    return depth


def plate(high):
    s = Solid("plate")
    square = plate_outline(high)
    at = lambda ring, u: [(p[0], p[1], u) for p in ring]
    top, c = z.LENGTH, z.PLATE_CHAMFER
    hurt = bruised(square)
    lip = [Vector(p) for p in inset(square, c)]
    lip = bruised(lip, 0.8)
    if high:
        rings = [at(square, z.PLATE_U), at(square, z.PLATE_U + 9), at(hurt, top - c), at(lip, top)]
        for k in range(1, 120):
            ring = [p * (1 - k / 120) for p in lip]
            rings.append([(p.x, p.y, top - face_depth(p.x, p.y) * min(1.0, k / 7)) for p in ring])
        s.loft(rings, "paint", first=False, place=ALONG)
    else:
        s.loft([at(square, z.PLATE_U), at(square, z.PLATE_U + 9), at(hurt, top - c), at(lip, top)], "paint",
               first=False, weight=1.25, place=ALONG)
    back = BACKWARD.copy()
    back.translation = Vector((z.PLATE_U, 0, 0))
    s.sheet(at(square, 0), [circle(z.TUBE_R + (0 if high else 1), 24)], "paint", place=back)
    return s


def guard_outline(high):
    count = 120 if high else 28
    pts = [Vector((x, y)) for x, y, _ in circle(z.GUARD_R, count)]
    lift = z.GUARD_TOP - z.GUARD_HALF
    pts += [Vector((x, y + lift)) for x, y, _ in rrect(z.GUARD_HALF, z.GUARD_HALF, z.GUARD_CORNER, 24 if high else 5)]
    order = convex_hull_2d(pts)
    ring = [pts[i] for i in order]
    area = sum(a.x * b.y - b.x * a.y for a, b in zip(ring, ring[1:] + ring[:1]))
    return [(p.x, p.y, 0) for p in (ring if area > 0 else ring[::-1])]


def guard(high):
    s = Solid("guard")
    ring, (back, front) = guard_outline(high), z.GUARD_U
    s.loft([[(x, y, u) for x, y, _ in ring] for u in (back, front)], "paint", first=False, last=False, place=ALONG)
    for place, u in ((ALONG, front), (BACKWARD, back)):
        spot = place.copy()
        spot.translation = Vector((u, 0, 0))
        s.sheet(ring, [circle(z.TUBE_R + (0 if high else 2), 24)], "paint", place=spot)
    for side in (-1, 1):
        v, foot = side * z.GUSSET_V, math.sqrt(z.TUBE_R ** 2 - (z.GUSSET_V + 3) ** 2) - 1
        web = [(front - 0.5, foot), (front + z.GUSSET_LONG, foot), (front + z.GUSSET_LONG, foot + 8),
               (front + 5, z.GUSSET_TOP), (front - 0.5, z.GUSSET_TOP)]
        s.loft([[(u, w, d) for u, w in web] for d in (-z.GUSSET_HALF, z.GUSSET_HALF)], "paint",
               place=frame((0, v, 0), (1, 0, 0), (0, 0, 1)), skip=(0, 4))
    return s


def mountings(high):
    """The round bosses the front handle hangs from, with the two stops on each side that limit its swing."""
    s = Solid("mountings")
    for side in (-1, 1):
        place, count = side_frame(side), 48 if high else 14
        s.turned([(z.BOSS_R, 50), (z.BOSS_R, z.BOSS_OUT - 1), (z.BOSS_R - 1, z.BOSS_OUT), (0, z.BOSS_OUT)], count, "paint",
                 place)
        foot = on_tube(circle(z.BOSS_R + (0.8 if high else 4), count * (3 if high else 1)), side)
        if high:
            s.bead(foot, 3.0, "paint", place)
        else:
            s.skirt(foot, [(x, y, h + 3.2) for x, y, h in on_tube(circle(z.BOSS_R, count), side)], "paint", place)
        for turn in (-z.SWING_BACK - z.STOP_GAP, z.SWING_FORWARD + z.STOP_GAP):
            u, w = z.STOP_AT * math.sin(math.radians(turn)), z.STOP_AT * math.cos(math.radians(turn))
            peg = side_frame(side)
            peg.translation = Vector((z.HINGE_U + u, 0, w))
            s.turned([(z.STOP_R, 42), (z.STOP_R, z.STOP_OUT - 1), (z.STOP_R - 1, z.STOP_OUT), (0, z.STOP_OUT)],
                     32 if high else 8, "paint", peg)
    return s
