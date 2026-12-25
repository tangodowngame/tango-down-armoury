"""The M249's 200-round plastic box, with the start of its belt running up its left side and into
the gun. The origin is the middle of the box's mounting block, where it meets the receiver."""
import math

from weapon_kit import mesh
from weapon_kit.belt_fed import M27, belt, feed
from weapon_kit.scene import finish, part
from weapon_kit.settle import settle

from . import round556

mm = mesh.mm_

COLLECTION = "Mag_M249"
RIGHT, LEFT = -mm(72.0), mm(78.0)
TOP, FOOT = -mm(12.8), -mm(181.0)
SEAM = -mm(96.0)
# (z, right side drawn in, left side drawn in, half the length along the gun, corner radius)
STATIONS = [(FOOT, 21.5, 21.5, 33.0, 9), (FOOT + mm(1.2), 18.5, 18.5, 35.6, 10),
            (FOOT + mm(4.5), 15.5, 15.5, 37.2, 11), (-mm(162), 1.4, 1.4, 38.4, 11),
            (-mm(157), 0.0, 0.0, 38.8, 11), (SEAM - mm(1.3), 0.0, 0.0, 40.0, 11),
            (SEAM, 1.3, 1.3, 38.7, 11),
            (SEAM + mm(1.3), 0.0, 0.0, 40.0, 11), (-mm(40), 0.0, 0.0, 39.0, 11),
            (-mm(35), 1.4, 1.2, 38.6, 11), (TOP - mm(4.5), 20.5, 14.0, 37.6, 11),
            (TOP - mm(1.2), 23.5, 16.6, 36.0, 10), (TOP, 26.5, 19.5, 33.4, 9)]

# where the gun's feedway stands: the rounds' centre line, the case heads and the tray's lip
FEED_Z, HEAD_Y = mm(61.0), mm(25.8)
LIP_X, LIP_R = mm(36.0), mm(12.0)
# the shared round's case without the bands the links hide
CASE = ((0.0, 4.30), (0.3, 4.80), (1.1, 4.80), (1.5, 4.20), (2.3, 4.72), (36.0, 4.60), (39.0, 3.10), (44.7, 3.10))
ROUNDS, DROP = 12, mm(76.0)
MOUTH = (LIP_X + LIP_R - mm(8.2), LIP_X + LIP_R + mm(7.4), -mm(38.5), mm(30.5))


def _section(z, right, left, half, r, corner=3):
    x0, x1, y1, r = RIGHT + mm(right), LEFT - mm(left), mm(half), mm(r)
    out = []
    for cx, cy, a0 in ((x1 - r, -y1 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90),
                       (x0 + r, -y1 + r, 180)):
        for k in range(corner + 1):
            a = math.radians(a0 + 90 * k / corner)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a), z))
    return out


def _box(bm):
    mesh.loft(bm, [_section(*s) for s in STATIONS])
    for y in (-1, 1):
        for x in (RIGHT + mm(40), LEFT - mm(40)):
            mesh.slab(bm, [(y * mm(38), SEAM - mm(7), 0), (y * mm(42.6), SEAM - mm(6), mm(0.8)),
                           (y * mm(42.6), SEAM + mm(6), mm(0.8)), (y * mm(38), SEAM + mm(7), 0)],
                      x - mm(9), x + mm(9), mm(0.8), steps=1)
    # the block that slides on to the rails under the receiver, with its catch in front
    mesh.slab(bm, [(-mm(24), TOP - mm(2), 0), (mm(24), TOP - mm(2), 0), (mm(24), -mm(7), 0.0),
                   (mm(20), -mm(1.0), mm(1)), (-mm(20), -mm(1.0), mm(1)), (-mm(24), -mm(7), 0)],
              -mm(15), mm(15), mm(1.2), steps=1)
    mesh.slab(bm, [(-mm(31), TOP - mm(2), 0), (-mm(23), TOP - mm(2), 0), (-mm(23), -mm(4), 0),
                   (-mm(26), -mm(4), mm(1)), (-mm(31), -mm(9), mm(2))],
              -mm(9), mm(9), mm(1.0), steps=1)


def _box_cuts(bm):
    x0, x1, z, y = MOUTH
    line = mesh.fillet([(-mm(38.0), x0), (y, x0), (y, x1), (-mm(38.0) + mm(1.5), x1)], mm(1.5), 2)
    line = [(max(-mm(37.0), a), b) for a, b in line]
    mesh.loft(bm, [[(b, a, h) for a, b in line] for h in (z, mm(6))])
    for side, x in ((1, LEFT), (-1, RIGHT)):
        for z0, z1 in ((-mm(66), -mm(43)), (-mm(151), -mm(127))):
            panel = [(-mm(10.5), z0, mm(1.5)), (mm(10.5), z0, mm(1.5)), (mm(10.5), z1, mm(1.5)),
                     (-mm(10.5), z1, mm(1.5))]
            mesh.prism(bm, mesh.fillet(panel, 0.0, 2),
                       *sorted((x - side * mm(1.2), x + side * mm(3))))
        for h in (-mm(48), -mm(145)):
            mesh.cylinder(bm, (x - side * mm(5), 0, h), (x + side * mm(4), 0, h), mm(1.7), 10)


def _round(bm, base, forward, up):
    round556.build(bm, base, forward, up, 1, 2, sides=8, case=CASE)
    with mesh.material(1):
        mesh.lathe(bm, [(mm(0.5), 0), (mm(0.5), mm(2.2)), (0, mm(2.5)), (0, mm(4.3)),
                        (mm(3.0), 0)], base, forward, 8)


def _belt(bm):
    path = feed.path(FEED_Z, 0.0, LIP_X, LIP_R, DROP)
    places = belt.stations(path, M27.pitch, ROUNDS)
    # hanging free, the rounds do not stand quite square under one another
    sway = (0, 0, 0, 0, 0.2, 0.4, 0.2, -0.2, -0.7, -1.1, -1.0, -0.8)
    belt.build(bm, places, lambda k: HEAD_Y + mm(sway[k]), _round, M27, 0)


def place(collection, origin, box_mat, link_mat, brass_mat, copper_mat, prefix="M249BOX",
          belt_collection=None):
    box = finish(part(prefix + "_Box200", collection, _box, box_mat), mm(0.35), segments=1,
                 angle=50.0, cut=_box_cuts)
    settle(box, sharp=40.0)
    part(prefix + "_Belt", belt_collection or collection, _belt,
         [link_mat, brass_mat, copper_mat], parent=box)
    box.location = origin
    return box
