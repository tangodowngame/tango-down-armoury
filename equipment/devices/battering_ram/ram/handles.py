"""The fixed hoop at the rear and the swinging handle in front of it, which is drawn upright."""
import math

from mathutils import Vector

from bomb.shapes import frame

from . import sizes as z
from .body import side_frame
from .shapes import Solid, bent, circle


def sleeve(s, radius, half, bar, place, high):
    """A rubber grip with a lip at each end."""
    lip, hole = radius + 2, bar - 0.8  # the hole sinks into the bar, so no slit shows the inside of the rubber
    profile = [(hole, -half), (lip, -half), (lip, 4 - half), (radius, 6 - half)]
    if high:
        first, count = 10 - half, round((2 * half - 20) / 5)
        pitch = (2 * half - 20) / count
        for k in range(count):
            for part, sink in ((0.15, 0), (0.3, 0.75), (0.5, 0.9), (0.7, 0.75), (0.85, 0)):
                profile.append((radius - sink, first + (k + part) * pitch))
    profile += [(radius, half - 6), (lip, half - 4), (lip, half), (hole, half)]
    s.turned(profile, 64 if high else 18, "rubber", place, sharp=60 if not high else 40)


def bars(s, path, radius, high):
    """The bar on either side of the grip; the stretch inside the rubber is left out."""
    for half in path:
        s.tube(half, radius, 32 if high else 10, "paint")


def rear(high):
    s = Solid("rear")
    centre = Vector(z.REAR_GRIP)
    run = Vector((math.cos(z.REAR_TILT), 0, math.sin(z.REAR_TILT)))
    halves = []
    for foot, way in zip(z.REAR_FEET, (-1, 1)):
        corner = centre + run * ((foot - centre.x) / run.x)
        halves.append(bent([(foot, 0, 49), corner, centre + run * way * (z.REAR_HALF - 5)], z.REAR_BEND,
                           20 if high else 5))
        count = 96 if high else 12
        saddle = [(foot + x, y, math.sqrt(z.TUBE_R ** 2 - y * y))
                  for x, y, _ in circle(z.REAR_BAR + (0.7 if high else 4.5), count)]
        if high:
            s.bead(saddle, 3.3, "paint")
        else:
            s.skirt(saddle, [(foot + x, y, z.TUBE_R + 4.3) for x, y, _ in circle(z.REAR_BAR, count)], "paint")
    bars(s, halves, z.REAR_BAR, high)
    up = Vector((-run.z, 0, run.x))
    sleeve(s, z.REAR_SLEEVE, z.REAR_HALF, z.REAR_BAR, frame(centre, (0, 1, 0), up), high)
    return s


def front(high):
    s = Solid("front")
    u, top = z.HINGE_U, z.FRONT_UP
    halves = [bent([(u, side * z.FRONT_SIDE, 6), (u, side * z.FRONT_SIDE, top), (u, side * (z.FRONT_HALF - 5), top)],
                   z.FRONT_BEND, 20 if high else 5) for side in (-1, 1)]
    bars(s, halves, z.FRONT_BAR, high)
    sleeve(s, z.FRONT_SLEEVE, z.FRONT_HALF, z.FRONT_BAR, frame((u, 0, top), (0, 0, 1), (1, 0, 0)), high)
    inner, outer = z.EYE
    for side in (-1, 1):
        s.turned([(5, z.BOSS_OUT - 1.5), (5, inner), (z.EYE_R, inner), (z.EYE_R, outer), (8, outer)],
                 48 if high else 14, "paint", side_frame(side))
        s.turned([(9.5, outer - 1.5), (9.5, outer + 2.5), (7, outer + 4.2), (0, outer + 5)], 48 if high else 14, "steel",
                 side_frame(side))
    return s
