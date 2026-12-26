"""The shield's sizes in millimetres, and the curve that everything is laid on.

Every part is built flat, in Blender's axes: X to the bearer's right along the curve, Y out of the front, Z up from
the bottom edge. `bend` then rolls it round the upright axis of the shield's curve.
"""
import math

import bmesh
from mathutils import Matrix, Vector

NAME = "ballistic_shield"
MM = 0.001

RADIUS = 900.0
HEIGHT = 910.0
HALF_U = 256.3
CORNER = 45.0
FACE = 9.0
EDGE = 12.5
TRIM_WIDTH = 20.5

WINDOW_V = 715.0
FRAME_INNER = (142.0, 52.0)
FRAME_OUTER = (168.0, 78.0)
FRAME_TOP = 14.5
GLASS = (148.0, 58.0)
GLASS_HALF = 11.0
HOLE = (152.0, 62.0)
FRAME_BOLTS = [(u, v) for v in (-65.0, 65.0) for u in (-128.0, -64.0, 0.0, 64.0, 128.0)] + [(-155.0, 0.0), (155.0, 0.0)]

LEAN = math.radians(55.0)
FORE = (math.cos(LEAN), math.sin(LEAN))
BAR = (math.sin(LEAN), -math.cos(LEAN))
HAND = (70.0, 440.0)
STRAP_BACK = 288.0

KNUCKLE_TOP = -21.0
CLEAR = 45.0
GRIP_HALF = (18.0, 15.0)
BAR_D = KNUCKLE_TOP - CLEAR - GRIP_HALF[1]
LEG_A = 74.0
FOOT = (15.0, 38.0)
FOOT_BOLT_B = 27.0

PAD_TOP = -29.0
PAD_B = (-370.0, -72.0)
PAD_HALF_A = 70.0
ANCHOR_A = 90.0
ANCHOR_BOLT_B = 37.0
ANCHOR_D = -21.0
STRAP_TOP = -122.0
WEB_HALF = 25.0

LABEL = (142.0, 245.0, 48.0, 29.0)
PANEL = (0.0, 574.0, 190.0, 50.0)
PANEL_TOP = 11.4

COLUMNS = (0.0, 50.0, 100.0, HOLE[0], 205.0)


def at_hand(a, b):
    """A point `a` along the grip and `b` along the forearm from the hand, on the flat shield."""
    return HAND[0] + a * BAR[0] + b * FORE[0], HAND[1] + a * BAR[1] + b * FORE[1]


def at_strap(a, b):
    return at_hand(a, b - STRAP_BACK)


def shifted(u, v):
    return lambda a, b: (u + a, v + b)


def _rolled(u, d, v):
    t = u / RADIUS
    return Vector(((RADIUS + d) * math.sin(t), (RADIUS + d) * math.cos(t) - RADIUS, v)) * MM


ORIGIN = _rolled(HAND[0], BAR_D, HAND[1])


def bend(u, d, v):
    """From the flat shield in millimetres to metres, with the origin at the middle of the grip."""
    return _rolled(u, d, v) - ORIGIN


def outwards(p):
    """The direction straight out of the front at a point in metres."""
    return Vector((p.x + ORIGIN.x, p.y + ORIGIN.y + RADIUS * MM, 0.0)).normalized()


def axes(place):
    """The rotation of a socket at place(0, 0): in the game's axes X runs along the grip, Y up the forearm
    towards the hand, and Z out of the back towards the bearer."""
    u, v = place(0.0, 0.0)
    t = u / RADIUS
    across, front, up = Vector((math.cos(t), -math.sin(t), 0)), Vector((math.sin(t), math.cos(t), 0)), Vector((0, 0, 1))
    return Matrix((across * BAR[0] + up * BAR[1], front, across * FORE[0] + up * FORE[1])).transposed()


def cut_columns(bm, step=None):
    """Cut a flat part into upright columns, so that it can follow the curve."""
    us = [v.co.x for v in bm.verts]
    if step:
        planes = [k * step for k in range(math.ceil(min(us) / step), math.floor(max(us) / step) + 1)]
    else:
        planes = sorted({s * c for c in COLUMNS for s in (-1, 1)})
    for u in planes:
        if min(us) + 2.0 < u < max(us) - 2.0:
            bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=0.05,
                                   plane_co=(u, 0, 0), plane_no=(1, 0, 0))
