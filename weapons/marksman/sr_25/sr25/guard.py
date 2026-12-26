"""The free-floating fore-end: a pierced eight-sided tube with a rail on each face, its ribbed covers and the
fluted nut that holds it to the receiver."""
import math

from mathutils import Matrix
from weapon_kit import mesh, rail
from weapon_kit.rail import PITCH, SLOT
from weapon_kit.shapes import crease, shell

from . import frame, shading
from .frame import BORE_Z, Y, made, mm, up

# half of the tube's section, x and height over the bore, from the bottom to the top
OUTER = [(11.4, -23.0), (23.0, -12.6), (23.0, 11.4), (11.6, 27.6)]
INNER = [(9.4, -18.4), (19.4, -10.8), (19.4, 9.8), (9.6, 23.6)]
SIDE, FOOT = 29.6, 27.4  # how far the side rails and the bottom rail reach from the bore
COVER_COLS = (2174.0, 2804.0)
STEP_COL = 3245.0        # the top rail stops here, short of the folded front sight
FRONT_PLAIN = mm(4.8)
HOLES = [2803.0 + 161.6 * i + d for i in range(3) for d in (0.0, 68.0)]
HOLE_R = mm(7.6)


def _ring(section, y):
    side = [(mm(x), y, up(z)) for x, z in section]
    return side + [(-x, y, z) for x, y, z in reversed(side)]


def _tube(bm):
    front, rear = Y(frame.FORE_FRONT), Y(frame.FORE_REAR)
    shell(bm, [_ring(OUTER, front), _ring(OUTER, rear)], [_ring(INNER, front), _ring(INNER, rear)])


def _holes(bm):
    for c in HOLES:
        for s in (1, -1):
            axis = Matrix.Rotation(s * math.radians(54), 3, "Y").col[2]
            mesh.lathe(bm, [(-mm(45), HOLE_R), (mm(45), HOLE_R)], (0, Y(c), BORE_Z), axis, 16)


def _placed(bm, angle, reach):
    """A rail's own frame, its top at z = 0, turned to one face of the tube."""
    turn = Matrix.Translation((0, 0, BORE_Z)) @ Matrix.Rotation(math.radians(angle), 4, "Y") @ Matrix.Translation((0, 0, mm(reach)))
    return mesh.transformed(bm, turn)


def _rail_length():
    return Y(frame.FORE_FRONT) + mm(1.2), Y(frame.FORE_REAR) - mm(2.8)


def _covered():
    return _rail_length()[1] - Y(COVER_COLS[1]) + mm(1.5)


def _top_rail(bm):
    y0, y1 = _rail_length()
    with _placed(bm, 0, frame.RAIL_TOP):
        rail.rail(bm, Y(STEP_COL), y1 + mm(1.6), -mm(7.5), plain=(mm(1), mm(1)))


def _side_rails(bm):
    y0, y1 = _rail_length()
    for angle, reach, base in ((90, SIDE, 9.0), (-90, SIDE, 9.0), (180, FOOT, 6.4)):
        with _placed(bm, angle, reach):
            rail.rail(bm, y0, y1, -mm(base), plain=(FRONT_PLAIN, _covered()))


def slots():
    """The middles of the slots left bare on the side rails, front first."""
    y0, y1 = _rail_length()
    first, last = y0 + FRONT_PLAIN, y1 - _covered()
    n = math.floor((last - first - SLOT) / PITCH + 1e-6) + 1
    start = first + (last - first - SLOT - PITCH * (n - 1)) / 2
    return [start + SLOT / 2 + PITCH * i for i in range(n)]


def _screw_places():
    return [y for i, y in enumerate(slots()) if i % 4 == 0]


def _screw_holes(bm):
    for y in _screw_places():
        for s in (1, -1):
            mesh.lathe(bm, [(mm(24.6), mm(4.9)), (mm(40), mm(4.9))], (0, y, BORE_Z), (s, 0, 0), 14)


def _screws(bm):
    for y in _screw_places():
        for s in (1, -1):
            mesh.lathe(bm, [(mm(24.3), mm(3.9)), (mm(26.4), mm(3.7)), (mm(26.4), mm(1.8)), (mm(25.5), 0.0)],
                       (0, y, BORE_Z), (s, 0, 0), 10)


# the covers: half their section, across and out from the rail's top
COVER = [(19.2, -7.8), (19.2, -1.0), (18.0, 1.8), (15.4, 3.3), (12.0, 3.8)]
RIBS = [2280.0 + 52.2 * i for i in range(10)]
RIB = mm(1.5)


def _cover_ring(y, grow, side_grow=None):
    line = []
    for x, z in COVER:
        k = 0.0 if z < -2 else 1.0 if z > 1 else 0.6
        line.append((mm(x) + grow * k * 0.5, y, mm(z) + grow * k))
    return line + [(-x, y, z) for x, y, z in reversed(line)]


def _cover(bm):
    a, b = Y(COVER_COLS[1]), Y(COVER_COLS[0])
    rings = [_cover_ring(a, -mm(0.8)), _cover_ring(a + mm(0.8), 0.0)]
    for c in reversed(RIBS):
        y = Y(c)
        rings += [_cover_ring(y - mm(2.3), 0.0), _cover_ring(y - mm(0.7), RIB), _cover_ring(y + mm(0.7), RIB), _cover_ring(y + mm(2.3), 0.0)]
    rings += [_cover_ring(b - mm(0.8), 0.0), _cover_ring(b, -mm(0.8))]
    mesh.loft(bm, rings)


CLIP_COL = 2200.0


def _clip_slot(bm):
    y = Y(CLIP_COL)
    mesh.box(bm, (-mm(15.4), y - mm(3.0), mm(1.4)), (mm(15.4), y + mm(3.0), mm(12)))
    mesh.lathe(bm, [(mm(1.4), mm(6.0)), (mm(9), mm(6.0))], (0, y, 0), (0, 0, 1), 18)


def _clip(bm):
    """The spring clip that holds a cover: a strip bowed up through its slot."""
    y, rings = Y(CLIP_COL), []
    for i in range(7):
        t = i / 6 * 2 - 1
        z = mm(1.1 + 2.0 * (1 - t * t))
        rings.append([(mm(14.6 * t), y - mm(2.0), z), (mm(14.6 * t), y + mm(2.0), z), (mm(14.6 * t), y + mm(2.0), z + mm(0.9)), (mm(14.6 * t), y - mm(2.0), z + mm(0.9))])
    mesh.loft(bm, rings)


FACES = (("Right", -90, SIDE), ("Left", 90, SIDE), ("Bottom", 180, FOOT))


def _turned_to(build, angle, reach):
    def b(bm):
        with _placed(bm, angle, reach):
            build(bm)
    return b


NUT_COLS = (2058.5, 2167.0)
NUT_R, FLUTES = 29.6, 18


def _nut(bm):
    y0, y1 = Y(NUT_COLS[1]), Y(NUT_COLS[0])
    n = FLUTES * 4

    def ring(y, r, cut):
        out = []
        for i in range(n):
            a = 2 * math.pi * (i + 0.5) / n
            k = r - (cut if i % 4 in (1, 2) else 0.0)
            out.append((mm(k * math.sin(a)), y, BORE_Z + mm(k * math.cos(a))))
        return out
    mesh.loft(bm, [ring(y0, NUT_R - 6, 0), ring(y0 + mm(0.05), NUT_R, 1.7), ring(y1 - mm(5.2), NUT_R, 1.7), ring(y1 - mm(3.8), NUT_R, 0),
                   ring(y1 - mm(0.9), NUT_R, 0), ring(y1, NUT_R - 0.9, 0)])


def build():
    tube = crease(made("ForeEnd", _tube, shading.FORE, 0.25, angle=179, sharp=30, segments=1, cut=_holes), 30)
    made("TopRail", _top_rail, shading.FORE, 0.2, angle=179, sharp=30, segments=1, parent=tube, cut=_nothing)
    made("SideRails", _side_rails, shading.FORE, 0.2, angle=179, sharp=30, segments=1, parent=tube, cut=_screw_holes)
    crease(made("RailScrews", _screws, shading.STEEL, 0.2, angle=179, segments=1, parent=tube), 34)
    for name, angle, reach in FACES:
        made("Cover" + name, _turned_to(_cover, angle, reach), shading.PLASTIC, 0.2, angle=179, sharp=38, segments=1, parent=tube,
             cut=_turned_to(_clip_slot, angle, reach))
    clips = [_turned_to(_clip, angle, reach) for _, angle, reach in FACES]
    crease(made("CoverClips", lambda bm: [c(bm) for c in clips], shading.CLIP, 0.2, angle=179, segments=1, parent=tube), 40)
    crease(made("BarrelNut", _nut, shading.NUT, 0.2, angle=179, segments=1, parent=tube), 24)
    return tube


def _nothing(bm):
    """A cutter clear of the rail: the cut only merges the flat faces between its slots."""
    mesh.box(bm, (mm(200), 0, 0), (mm(201), mm(1), mm(1)))
