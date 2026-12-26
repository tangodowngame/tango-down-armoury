"""The HK21's 100-round belt: the box it hangs in with its first rounds running up over the feed cover,
and 25 rounds hanging loose without a box. No picture shows the box, so it is a plain one, sized from a
hundred linked rounds. The origin is on the bore's upright plane where the box's lid meets the gun."""
import math

from mathutils import Matrix, Vector

from weapon_kit import mesh, wear
from weapon_kit.belt_fed import M13, belt, feed
from weapon_kit.scene import finish, part
from weapon_kit.settle import settle
from weapon_kit.shapes import crease

from . import round762

mm = mesh.mm_

SET, PREFIX, COLLECTION, FINISH = "HK21Box100", "HK21BOX", "Mag_HK21", "HK21Enamel"
RIGHT, LEFT, HALF = -mm(52.0), mm(102.0), mm(42.0)
TOP, FOOT = -mm(1.5), -mm(130.0)
LID = -mm(20.0)
R = mm(9.0)

# where the gun's feedway stands: the rounds' centre line, the case heads and the cover the belt rides over
FEED_Z, HEAD_Y = mm(57.5), mm(36.5)
RAMP_X, RAMP_R = mm(16.0), mm(22.4)
FALL = RAMP_X + RAMP_R
MOUTH = (FALL - mm(8.6), FALL + mm(8.6), -mm(39.0), mm(39.0))
WELL = -mm(28.0)
CASE = ((0.0, 5.60), (0.2, 5.97), (1.1, 5.97), (1.5, 5.15), (2.4, 5.15), (3.0, 5.72), (39.6, 5.52), (43.6, 4.39), (51.18, 4.39))
ROUNDS, LOOSE = 8, 25


def _upright(bm, z0, z1, grow, r, edge):
    """A box with round upright corners, `edge` rounding its floor and roof."""
    c = [(RIGHT - grow, -HALF - grow), (LEFT + grow, -HALF - grow), (LEFT + grow, HALF + grow), (RIGHT - grow, HALF + grow)]
    line = mesh.fillet([(x, y, r) for x, y in c], 0.0, 4)
    rings = []
    for inset, z in ((edge, z0), (edge * 0.3, z0 + edge * 0.3), (0.0, z0 + edge), (0.0, z1 - edge), (edge * 0.3, z1 - edge * 0.3), (edge, z1)):
        rings.append([(x, y, z) for x, y in (mesh.offset(line, inset) if inset else line)])
    mesh.loft(bm, rings)


def _box(bm):
    _upright(bm, FOOT, LID + mm(3), 0.0, R, mm(3.0))
    _upright(bm, LID, TOP, mm(1.4), R + mm(1.4), mm(1.8))
    mid = (RIGHT + LEFT) / 2
    # a field pressed out of each long side, and the lid's catch and hinge at its two ends
    for s in (1, -1):
        pad = [(RIGHT + mm(17), FOOT + mm(17), mm(9)), (LEFT - mm(17), FOOT + mm(17), mm(9)), (LEFT - mm(17), LID - mm(15), mm(9)), (RIGHT + mm(17), LID - mm(15), mm(9))]
        with mesh.transformed(bm, mesh.SWAP_XY):
            mesh.slab(bm, pad, *sorted((s * (HALF - mm(2)), s * (HALF + mm(1.4)))), mm(1.2), steps=1, segs=3)
    mesh.slab(bm, [(-mm(11), LID - mm(24), mm(3)), (mm(11), LID - mm(24), mm(3)), (mm(11), LID + mm(9), mm(2)), (-mm(11), LID + mm(9), mm(2))],
              LEFT - mm(1), LEFT + mm(3.4), mm(1.0), steps=1)
    mesh.cylinder(bm, (LEFT + mm(3.2), -mm(12.5), LID + mm(8)), (LEFT + mm(3.2), mm(12.5), LID + mm(8)), mm(2.4), 8)
    for y in (-mm(24), mm(24)):
        mesh.cylinder(bm, (RIGHT - mm(1.6), y - mm(11), LID + mm(1)), (RIGHT - mm(1.6), y + mm(11), LID + mm(1)), mm(2.6), 8)
    # the saddle that fits under the feed housing, and the catch that holds it there
    mesh.slab(bm, [(-mm(39), -mm(4), 0), (mm(39), -mm(4), 0), (mm(39), mm(6.2), mm(1)), (-mm(39), mm(6.2), mm(1))], -mm(17), mm(17), mm(1.0), steps=1)
    mesh.slab(bm, [(-mm(16), -mm(4), 0), (mm(8), -mm(4), 0), (mm(8), mm(16), mm(3)), (-mm(16), mm(16), mm(3))], -mm(22.4), -mm(19.6), mm(0.8), steps=1)
    mesh.slab(bm, [(-mm(16), mm(9), mm(2)), (mm(8), mm(9), mm(2)), (mm(8), mm(14), mm(2)), (-mm(16), mm(14), mm(2))], -mm(24.8), -mm(22), mm(0.9), steps=1)


def _box_cuts(bm):
    x0, x1, y0, y1 = MOUTH
    line = mesh.fillet([(x0, y0, mm(3)), (x1, y0, mm(3)), (x1, y1, mm(3)), (x0, y1, mm(3))], 0.0, 3)
    mesh.loft(bm, [[(x, y, z) for x, y in line] for z in (WELL, mm(6))])


def _round(sides):
    def make(bm, base, forward, up):
        round762.round556.build(bm, base, forward, up, 1, 2, sides=sides, case=CASE, bullet=round762.BULLET)
        base, f, u = Vector(base), Vector(forward), Vector(up)
        s = f.cross(u)
        angles = [2 * math.pi * k / sides for k in range(sides)]
        rings = [[bm.verts.new(base + f * mm(d) + (u * math.cos(a) + s * math.sin(a)) * mm(r)) for a in angles] for d, r in ((0.0, 5.60), (0.0, 2.7), (0.45, 2.3))]
        with mesh.material(1):
            for outer, inner in zip(rings, rings[1:]):
                for i in range(sides):
                    j = (i + 1) % sides
                    mesh._face(bm, (outer[j], outer[i], inner[i], inner[j]))
            mesh._face(bm, rings[-1][::-1])
    return make


def _belt(bm):
    path = feed.path(FEED_Z, 0.0, RAMP_X, RAMP_R, mm(80))
    sway = (0, 0, 0, 0.1, 0.3, 0.2, -0.2, -0.4)
    belt.build(bm, belt.stations(path, M13.pitch, ROUNDS), lambda k: HEAD_Y + mm(sway[k]), _round(8), M13, 0, segs=8)


def _loose(bm):
    """Hanging free, it swings a little out from the gun and back."""
    turn = feed.path(FEED_Z, 0.0, RAMP_X, RAMP_R, 0.0)[:-1]
    x, z = turn[-1]
    drop = [(x + mm(5.0) * math.sin(k * 0.21) * (k / 16), z - mm(20) * k) for k in range(1, 17)]
    head = lambda k: HEAD_Y + mm(0.9) * math.sin(max(0, k - 4) * 0.42)
    belt.build(bm, belt.stations(turn + drop, M13.pitch, LOOSE), head, _round(7), M13, 0, segs=7)


def paint(g, co, m, col, rough, w):
    m["rub"] = g.math("MULTIPLY", wear.edges(g, co, m, mm(0.5), 0.6), g.attr("rub"))
    return col, rough, g.math("MULTIPLY", m["rub"], 0.8), None


def place(at, mat, prefix=PREFIX, collection=COLLECTION, belt_collection=None, loose_collection=None):
    """`at` is the matrix of the origin. The loose belt takes the place of the box and its belt."""
    origin = Matrix(at).to_translation()
    metals = [mat("LinkSteel"), mat("Brass"), mat("Copper")]
    box = finish(part(prefix + "_Box100", collection, _box, mat(FINISH)), mm(0.35), segments=1, angle=50.0, cut=_box_cuts)
    settle(box, sharp=40.0)
    made = [box]
    for name, build, home in (("_Belt", _belt, belt_collection), ("_LooseBelt", _loose, loose_collection)):
        made.append(crease(finish(part(prefix + name, home or collection, build, metals), mm(0.2), segments=1, angle=179.0), 50))
    for ob in made:
        ob.location = origin
    return box
