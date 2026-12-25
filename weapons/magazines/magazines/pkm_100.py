"""The PKM's 100-round steel box, with the start of its belt running up from the open flap at its
right end and into the gun. The origin is the middle of the box's roof, which hangs under the
bracket on the receiver."""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.belt_fed import belt, pocket
from weapon_kit.scene import finish, part
from weapon_kit.settle import settle
from weapon_kit.shapes import crease

from . import round762r

mm = mesh.mm_

COLLECTION = "Mag_PKM"
END, HALF = mm(118.0), mm(43.0)  # half the length across the gun, half the width along it
FOOT, LID = -mm(148.0), mm(44.2)
SEAM = ((117.4, -14.0), (-36.0, -14.0), (-48.0, -21.0), (-90.0, -24.0), (-117.4, -34.0))
RIBS = ((-48.0, -22.5), (-90.0, -64.0), (-136.0, -110.0))
ROLL = (-mm(69.0), -mm(2.6))
SPRING, HINGE = (-mm(109.5), -mm(10.5)), (-mm(118.6), -mm(32.5))
FLAP_LENGTH, FLAP_OPEN = mm(35.0), 22.0
CLIPS = 19.5
STRAP = mm(13.5)

# where the gun's feedway stands: the rounds' centre line and the case heads
FEED_Z, HEAD_Y = mm(74.5), mm(36.5)
LIP_X, LIP_R = -mm(28.0), mm(16.0)
TURN = 59.0
ROUNDS, LENGTH = 7, mm(150.0)


def _across(bm, profile, y0, y1, r=0.0, steps=1, segs=3):
    """A plate of (x, z, radius) points in mm, standing along the gun from y0 to y1."""
    with mesh.transformed(bm, mesh.SWAP_XY):
        mesh.slab(bm, [(mm(x), mm(z), mm(k)) for x, z, k in profile], y0, y1, r, steps=steps, segs=segs)


def _tube(bm, at, y0, y1, r, segs=10):
    mesh.cylinder(bm, (at[0], y0, at[1]), (at[0], y1, at[1]), r, segs)


def _body(bm):
    e = END * 1000
    seam = [(x, z, 0) for x, z in SEAM[1:-1]]
    _across(bm, [(e, -13.0, 0), (e, FOOT * 1000, 24), (-e, FOOT * 1000, 13), (-e, -33.0, 0)]
            + [(x, z + 1.0, k) for x, z, k in reversed(seam)], -HALF, HALF, mm(2.4), steps=2, segs=4)
    for s in (1, -1):
        for z0, z1 in RIBS:
            pad = [(-92, z0, 8), (94, z0, 8), (94, z1, 8), (-92, z1, 8)]
            _across(bm, pad, *sorted((s * (HALF - mm(1)), s * (HALF + mm(1.3)))), mm(1.1), segs=3)
    # the end's pressed panel and the strap's two brackets
    _end_plate(bm, -mm(30), mm(30), -mm(104), -mm(62), mm(1.3), mm(6))
    for z0, z1 in ((-mm(56), -mm(42)), (-mm(137), -mm(117))):
        _end_plate(bm, -mm(17), mm(17), z0, z1, mm(2.4), mm(2))
        for y in (-mm(9), mm(9)):
            z = (z0 + z1) / 2
            mesh.lathe(bm, [(mm(1), mm(2.4)), (mm(3.2), mm(2.4)), (mm(3.9), mm(1.3))], (-END, y, z), (-1, 0, 0), 10)


def _end_plate(bm, y0, y1, z0, z1, high, r):
    mesh.slab(bm, [(y0, z0, r), (y1, z0, r), (y1, z1, r), (y0, z1, r)], -END - high, -END + mm(1), mm(0.8),
              steps=1)


def _body_cuts(bm):
    """The well the belt comes out of, with the round below it in view."""
    mesh.box(bm, (-mm(114.5), -mm(40.8), -mm(74)), (-mm(66), mm(40.8), mm(4)))


def _lid(bm):
    e = END * 1000 + 1.2
    _across(bm, [(e, -15.5, 0), (e, 0, 15), (-69, 0, 0), (-69, -20, 0), (-60, -22.4, 0), (-49, -22.4, 2),
                 (-36.6, -15.5, 2)], -LID, LID, mm(2.6), steps=2, segs=4)
    # the sides carry on round the flap's opening
    side = [(-70, -0.8, 0), (-88, -1.4, 14), (-109, -11.5, 6), (-e, -34.5, 0), (-92, -25.6, 0), (-70, -22.6, 0)]
    for s in (1, -1):
        _across(bm, side, *sorted((s * mm(41.4), s * LID)), mm(0.7))
    # the end plate between the two hinges
    a, b = Vector(SPRING), Vector(HINGE)
    d = (b - a).normalized()
    n = Vector((-d.y, d.x))
    n = n if n.x < 0 else -n
    quad = [a, b, b - n * mm(1.6), a - n * mm(1.6)]
    _across(bm, [(p.x * 1000, p.y * 1000, 0) for p in quad], -mm(41.6), mm(41.6))
    _tube(bm, ROLL, -mm(42.8), mm(42.8), mm(3.2), 12)
    for at, spans in ((SPRING, ((-42.8, -20), (-19, 19), (20, 42.8))), (HINGE, ((-42.8, -18), (-17, 17), (18, 42.8)))):
        for y0, y1 in spans:
            _tube(bm, at, mm(y0), mm(y1), mm(2.0))
    # the clips that hook over the receiver's bracket, and the panel pressed into the roof
    for x in (CLIPS, -CLIPS):
        s = math.copysign(1, x)
        for y in (-mm(29), mm(29)):
            clip = [(x + s * 1.8, -1, 0), (x + s * 1.8, 4.6, 1.2), (x - s * 1.4, 4.6, 0.4), (x - s * 1.4, 3.2, 0.2),
                    (x + s * 0.2, 3.2, 0.2), (x + s * 0.2, -1, 0)]
            _across(bm, clip, y - mm(12), y + mm(12))
    _roof_pad(bm, 40, 96, 31, 1.2, 5)
    _roof_pad(bm, -58, -28, 10, 2.4, 4)


def _roof_pad(bm, x0, x1, half, high, r):
    c = [(mm(x), mm(y)) for x, y in ((x0, -half), (x1, -half), (x1, half), (x0, half))]
    base = mesh.fillet([(*p, mm(r)) for p in c], 0.0, 3)
    top = mesh.offset(base, mm(1.1))
    mesh.loft(bm, [[(x, y, z) for x, y in ring] for ring, z in ((base, -mm(1)), (base, mm(high - 0.9)), (top, mm(high)))])


def _flap(bm):
    """The spring flap over the belt's way out, stood open."""
    a = math.radians(FLAP_OPEN)
    d, o = Vector((-math.cos(a), math.sin(a))), Vector(SPRING)
    n = Vector((d.y, -d.x))
    curve = [(0.0, 0.0), (0.35, 1.6), (0.7, 2.0), (1.0, 1.0)]
    under = [o + d * FLAP_LENGTH * t - n * mm(k) for t, k in curve]
    over = [p + n * mm(1.3) for p in under]
    line = under + over[::-1]
    mesh.extrude_y(bm, [(p.x, p.y) for p in line], -mm(40.4), mm(40.4))
    tip = o + d * FLAP_LENGTH
    _tube(bm, (tip.x, tip.y - mm(0.2)), -mm(41.6), mm(41.6), mm(1.5), 8)


def _strap(bm):
    """The canvas carrying strap, bowed between its brackets."""
    x = -END * 1000
    line = [(x - 1.6, -53), (x - 3.4, -45), (x - 10, -32), (x - 19, -26.5), (x - 25, -32), (x - 26, -50), (x - 22, -78),
            (x - 14, -103), (x - 6, -118), (x - 2.6, -132)]
    path = mesh.fillet([(mm(a), mm(b)) for a, b in line], mm(14), 3, closed=False)
    mesh.extrude_y(bm, mesh.strip(path, mm(2.0)), -STRAP, STRAP)


def _round(bm, base, forward, up, sides=10):
    round762r.build(bm, base, forward, up, 1, 2, sides=sides)
    # the case head and its primer
    base, f, u = Vector(base), Vector(forward), Vector(up)
    s = f.cross(u)
    angles = [2 * math.pi * i / sides for i in range(sides)]
    rings = [[bm.verts.new(base + f * mm(d) + (u * math.cos(a) + s * math.sin(a)) * mm(r)) for a in angles]
             for d, r in ((0.0, 6.9), (0.0, 2.8), (0.5, 2.4))]
    with mesh.material(1):
        for outer, inner in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                mesh._face(bm, (outer[j], outer[i], inner[i], inner[j]))
        mesh._face(bm, rings[-1][::-1])


def path():
    """Level through the feedway, over the tray's lip and straight down to the box."""
    a = math.radians(TURN)
    arc = [(LIP_X - LIP_R * math.sin(t), FEED_Z - LIP_R + LIP_R * math.cos(t))
           for t in (a * k / 6 for k in range(7))]
    x, z = arc[-1]
    return [(0.0, FEED_Z)] + arc + [(x - LENGTH * math.cos(a), z - LENGTH * math.sin(a))]


def _belt(bm):
    # the rounds do not hang quite square under one another
    sway = (0, 0, 0.1, -0.2, -0.5, -0.3, 0.2)
    pocket.build(bm, belt.stations(path(), pocket.PK.pitch, ROUNDS), lambda k: HEAD_Y + mm(sway[k]), _round,
                 pocket.PK, 0, side=-1)


def place(collection, origin, box_mat, strap_mat, link_mat, brass_mat, copper_mat, prefix="PKMBOX",
          belt_collection=None):
    box = finish(part(prefix + "_Box100", collection, _body, box_mat), mm(0.3), segments=1, angle=50.0,
                 cut=_body_cuts)
    settle(box, sharp=35.0)
    crease(finish(part(prefix + "_Lid", collection, _lid, box_mat, parent=box), mm(0.2), segments=1, angle=179.0), 35)
    at = (SPRING[0], 0.0, SPRING[1])
    crease(finish(part(prefix + "_Flap", collection, _flap, box_mat, origin=at, parent=box), mm(0.2), segments=1,
                  angle=179.0), 35)
    crease(finish(part(prefix + "_Strap", collection, _strap, strap_mat, parent=box), mm(0.2), segments=1,
                  angle=179.0), 40)
    crease(finish(part(prefix + "_Belt", belt_collection or collection, _belt, [link_mat, brass_mat, copper_mat],
                       parent=box), mm(0.2), segments=1, angle=179.0), 40)
    box.location = origin
    return box
