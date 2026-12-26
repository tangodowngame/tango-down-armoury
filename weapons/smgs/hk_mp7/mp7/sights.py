"""The rail along the top, and the two sights clamped to its ends. Both fold flat into their blocks, with a low
notch and blade standing up while they are down."""
import math

from mathutils import Matrix

from weapon_kit import mesh, rail
from weapon_kit.shapes import crease
from weapon_kit.maker import TURNED

from . import frame, shading
from .frame import P, Y, Z, made, mm, pts, px

RAIL_COLS = (288.0, 1183.0)
SLOTS, MIDDLE_COL = 21, 737.5
RAIL_FOOT = Z(100.6)
FRONT, REAR = (287.0, 415.0), (1057.0, 1185.0)
BLOCK_ROWS = (43.0, 98.6)
BLOCK_HALF = mm(13.6)
CHAMFER = mm(2.3)
SCREWS = (P(349, 72), P(1122.5, 72))
SCREW_R = px(13.6)
RAIL_SCREWS = (609.2, 832.0)

SIGHT_LINE = 90.0  # px from each pivot to the post's tip and the aperture with the sights up
FRONT_TILT, REAR_TILT = 5.8, 3.2
FRONT_TURN, REAR_TURN = 90.0 - FRONT_TILT, -(90.0 - REAR_TILT)
DRUM_R = px(29.0)
DRUM_X = (mm(11.2), mm(18.2))


def _rail(bm):
    y0, y1 = (Y(c) for c in RAIL_COLS)
    length = rail.PITCH * (SLOTS - 1) + rail.SLOT
    first = Y(MIDDLE_COL) - length / 2
    with mesh.transformed(bm, Matrix.Translation((0, 0, frame.RAIL_TOP))):
        rail.rail(bm, y0, y1, RAIL_FOOT - frame.RAIL_TOP, plain=(first - y0, y1 - first - length))
    for ramp in ([(268, 102, 0), (268, 97, 0), (288.6, 83.4, 0), (288.6, 102, 0)], [(1195, 102, 0), (1182.4, 90, 0), (1182.4, 102, 0)]):
        mesh.prism(bm, [p[:2] for p in pts(ramp)], -rail.TOP_HALF, rail.TOP_HALF)
    mesh.box(bm, (-mm(12.4), Y(268.4), Z(102)), (mm(12.4), Y(1194.6), Z(99.6)))


def _nothing(bm):
    """A cutter clear of the part: the Boolean then only joins the part's overlapping pieces into one skin."""
    mesh.box(bm, (mm(200), 0.0, 0.0), (mm(201), mm(1), mm(1)))


def _rail_screws(bm):
    for c in RAIL_SCREWS:
        mesh.lathe(bm, [(-mm(0.4), mm(2.45)), (mm(2.1), mm(2.2)), (mm(2.1), mm(1.3)), (mm(1.0), 0)],
                   (0, Y(c), frame.RAIL_TOP - rail.DEPTH), (0, 0, 1), 12)


def _block(cols):
    top, foot = Z(BLOCK_ROWS[0]), Z(BLOCK_ROWS[1])

    def build(bm):
        h, k = BLOCK_HALF, CHAMFER
        half = [(h - mm(0.8), foot), (h, foot + mm(0.8)), (h, top - k), (h - k, top)]
        mesh.extrude_y(bm, half + [(-x, z) for x, z in reversed(half)], Y(cols[0]), Y(cols[1]))
    return build


def _clamp_cut(bm, cols):
    """The rail's section, a hair wide."""
    g, top = mm(0.2), frame.RAIL_TOP
    half = [(rail.TOP_HALF + g, Z(101)), (rail.TOP_HALF + g, top - rail.EDGE - (rail.HALF - rail.TOP_HALF) - g), (rail.HALF + g, top - rail.EDGE - g),
            (rail.HALF + g, top - rail.DEPTH + g), (rail.TOP_HALF + g, top + g * 0.6)]
    mesh.extrude_y(bm, half + [(-x, z) for x, z in reversed(half)], Y(cols[0] - 3), Y(cols[1] + 3))


def _box(bm, c0, c1, r0, r1, x0, x1):
    mesh.box(bm, (x0, Y(c0), Z(r1)), (x1, Y(c1), Z(r0)))


def _screw_well(bm, at):
    y, z = at
    mesh.cylinder(bm, (mm(11.4), y, z), (mm(20), y, z), SCREW_R + mm(0.35), 20)


def _front_cuts(bm):
    _clamp_cut(bm, FRONT)
    _box(bm, 323, 440, 20, 65, -mm(5.5), mm(5.5))
    # the right wall is cut down behind the hinge
    line = [(373, 30), (440, 30), (440, 67), (386, 67), (373, 54)]
    mesh.prism(bm, [P(*p) for p in line], -mm(20), -mm(5.4))
    _screw_well(bm, SCREWS[0])
    y, z = P(345, 56)
    mesh.cylinder(bm, (-mm(20), y, z), (-mm(12.4), y, z), mm(1.7), 12)


def _rear_cuts(bm):
    _clamp_cut(bm, REAR)
    _box(bm, 1040, 1146, 20, 64.4, -mm(5.8), mm(5.8))
    y, z = frame.REAR_SIGHT
    mesh.cylinder(bm, (-mm(20), y, z), (-DRUM_X[0] + mm(0.2), y, z), DRUM_R + mm(0.3), 36)
    _screw_well(bm, SCREWS[1])
    # the right wall is cut down behind the drum
    _box(bm, 1156, 1190, 30, 60, -mm(20), -mm(5.8))


def _screws(bm):
    """The clamps' two crossed screws, and the two that hold the rail down."""
    with mesh.material(1):
        _rail_screws(bm)
    for at in SCREWS:
        mesh.lathe(bm, [(-mm(0.6), SCREW_R), (mm(0.6), SCREW_R), (mm(1.3), SCREW_R * 0.72), (mm(1.6), SCREW_R * 0.36), (mm(1.65), 0)],
                   (mm(12.3), *at), (1, 0, 0), 16)


def _crosses(bm):
    for (y, z), turn in zip(SCREWS, (8, -12)):
        for degrees in (turn, turn + 90):
            a = math.radians(degrees)
            line = [(s * mm(2.5), t * mm(0.55)) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            mesh.prism(bm, [(y + p * math.cos(a) - q * math.sin(a), z + p * math.sin(a) + q * math.cos(a)) for p, q in line], mm(12.6), mm(16))


def _tilted(pivot, degrees):
    """Lays a leaf drawn upright, its (x, y, z) from the pivot, down into its block."""
    turn = Matrix.Rotation(math.radians(-degrees), 4, "X")
    return Matrix.Translation((0, *pivot)) @ turn


# Both leaves are drawn as they stand when up: z is the height over the pivot and y runs back to the eye.
def _front_leaf(bm):
    h = mm(4.7)
    y0, y1 = -px(10.0), px(5.5)
    with mesh.transformed(bm, _tilted(frame.FRONT_SIGHT, FRONT_TURN)):
        foot = [(y0 * math.cos(a) if math.cos(a) > 0 else -y1 * math.cos(a), -px(8) * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))]
        for s in (1, -1):  # two ears with the post between them
            mesh.slab(bm, [(y0, px(58)), (y0, px(96)), (y0 + px(3), px(100)), (y1 - px(3), px(100)), (y1, px(96)), (y1, px(58))],
                      *sorted((s * mm(3.0), s * h)), mm(0.35), steps=1)
        mesh.slab(bm, foot[::-1] + [(y0, px(60)), (y1, px(60))], -h, h, mm(0.35), steps=1)
        post = [(-px(6), px(58)), (px(2.5), px(58)), (px(1.4), px(SIGHT_LINE)), (-px(4.6), px(SIGHT_LINE))]
        mesh.prism(bm, post, -mm(0.75), mm(0.75))
        # the low blade that serves while the leaf is down
        tab = [(y0 + px(2), px(20)), (-px(25), px(22)), (-px(27.6), px(44)), (y0 + px(2), px(55))]
        mesh.slab(bm, tab, -mm(1.4), mm(1.4), mm(0.3), steps=1)
        z = px(71)
        mesh.cylinder(bm, (0, -px(18), z), (0, -px(5.6), z), mm(0.7), 6)
        mesh.cylinder(bm, (0, -px(17), px(50)), (0, px(9), px(50)), mm(0.95), 8)


def _rear_leaf(bm):
    h = mm(4.4)
    y0, y1 = -px(3.0), px(6.0)
    with mesh.transformed(bm, _tilted(frame.REAR_SIGHT, REAR_TURN)):
        rings = []
        for y, grow in ((y0, -mm(0.35)), (y0 + mm(0.35), 0.0), (y1 - mm(0.35), 0.0), (y1, -mm(0.35))):
            w = h + grow
            top = px(SIGHT_LINE)
            ring = [(w, y, -px(6) - grow)] + [(w * math.cos(a), y, top + w * math.sin(a)) for a in (math.pi * k / 8 for k in range(9))] + [(-w, y, -px(6) - grow)]
            rings.append(ring)
        mesh.loft(bm, rings)
        for s in (1, -1):  # the low notch that serves while the leaf is down
            tab = [(y1 - px(2), px(16.6)), (px(37), px(16.6)), (px(36), px(39)), (px(13), px(44)), (y1 - px(2), px(45))]
            mesh.slab(bm, tab, *sorted((s * mm(1.1), s * mm(4.4))), mm(0.3), steps=1)
        mesh.box(bm, (-mm(2), y1 - px(2), px(17)), (mm(2), px(32), px(42)))


def _aperture(bm):
    with mesh.transformed(bm, _tilted(frame.REAR_SIGHT, REAR_TURN)):
        z = px(SIGHT_LINE)
        mesh.lathe(bm, [(-px(20), mm(1.1)), (px(3.4), mm(1.1)), (px(6.6), mm(2.6)), (px(9), mm(2.6))], (0, 0, z), (0, 1, 0), 18)


def _drum(bm):
    y, z = frame.REAR_SIGHT
    x0, x1 = DRUM_X
    r = DRUM_R
    prof = [(0, 0), (0, r), (x1 - x0 - mm(1.1), r), (x1 - x0, r - mm(1.1)), (x1 - x0, r - mm(1.7)),
            (x1 - x0 - mm(0.9), r - mm(1.8)), (x1 - x0 - mm(0.1), r - mm(2.6)), (x1 - x0 - mm(0.1), 0)]
    mesh.lathe(bm, prof, (-x0, y, z), (-1, 0, 0), 36)


def _drum_cuts(bm):
    y, z = frame.REAR_SIGHT
    x = DRUM_X[1]
    mesh.box(bm, (-x - mm(2), y - mm(4.6), z - mm(1.0)), (-x + mm(1.3), y + mm(4.6), z + mm(1.0)))
    mesh.cylinder(bm, (-x - mm(2), y, z), (-x + mm(2.0), y, z), mm(1.7), 10)


def build():
    steel = shading.SIGHT
    made("Rail", _rail, shading.RAIL, 0.25, segments=1, angle=TURNED, sharp=25, cut=_nothing)
    front = made("FrontSight", _block(FRONT), steel, 0.4, segments=1, angle=35, cut=_front_cuts)
    rear = made("RearSight", _block(REAR), steel, 0.4, segments=1, angle=35, cut=_rear_cuts)
    made("Screws", _screws, [shading.PIN, shading.PIN_BLACK], 0.2, segments=1, angle=TURNED, sharp=35, cut=_crosses)
    made("FrontSightLeaf", _front_leaf, steel, 0.15, (0.0, *frame.FRONT_SIGHT), segments=1, parent=front, cut=_nothing)
    made("RearSightLeaf", _rear_leaf, steel, 0.15, (0.0, *frame.REAR_SIGHT), segments=1, parent=rear, cut=_aperture)
    drum = made("RearSightDrum", _drum, steel, 0.2, (0.0, *frame.REAR_SIGHT), segments=1, angle=TURNED, parent=rear, cut=_drum_cuts)
    drum.data.set_sharp_from_angle(angle=math.radians(35))
