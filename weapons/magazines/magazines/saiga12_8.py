"""The Saiga-12's 8-round black plastic box: broad, a little curved at the front, with grooves round the top, a
step down each side and steel lips over a single column of 12 gauge shells. Origin: the middle of its back edge
where it leaves the receiver. Its front is towards -Y."""
import math

from mathutils import Matrix

from weapon_kit import markings, mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.markings import Decal
from weapon_kit.shapes import across, crease, lerp_line, side_slab
from weapon_kit.shotgun import shell

mm = mesh.mm_

SET, PREFIX, COLLECTION = "Saiga12Mag8", "SAIGA12MAG", "Mag_Saiga12"
FINISH, HULL = "Saiga12Plastic", "Saiga12Hull"

SCALE = 910.0 / 1683.8  # mm a pixel in the side picture of a Saiga-12K it was read from
BACK, TOP = 754.6, 152.4  # the origin's column and row there


def at(col, row):
    return mm((BACK - col) * SCALE), mm((TOP - row) * SCALE)


# row, column
REAR = [(150, 753.0), (412, 834.8), (420, 837.3)]
FRONT = [(146, 897.7), (162, 902.3), (178, 907.0), (194, 911.7), (210, 916.5), (226, 921.3), (242, 926.4), (258, 931.6), (274, 937.3),
         (290, 943.3), (306, 949.9), (322, 957.2), (338, 965.2), (354, 974.3), (366, 981.2)]
STEP_LINE = [(140, 840.8), (165, 848.6), (190, 856.2), (215, 863.6), (240, 870.7), (265, 877.6), (290, 884.3), (320, 892.2), (350, 900.0),
             (382, 908.0), (420, 917.8)]
# rows of each section's rear and front ends
ROWS = [(153.4, 147.8), (180, 173), (206, 198), (232, 223), (258, 248), (276, 265), (294, 281), (310, 294), (326, 306), (342, 318),
        (356, 328), (369, 337), (382, 345), (394, 352), (405, 357.2), (415.2, 361.2), (416.6, 362.4)]
HALF, STEP = mm(16.6), mm(0.9)
CORNER_BACK, CORNER_FRONT = mm(2.0), mm(4.0)

# rows of the grooves at their rear ends, and the columns they run between
GROOVES = [(158.8, 773, 890), (163.6, 774, 878), (168.2, 775, 890), (173.5, 776, 878), (177.6, 765, 890)]
TILT = -0.020  # rows a column
DIMPLES = ((762.6, 161.4), (766.0, 170.4))
MARK = (781.0, 840.0, 195.0, 205.0)

# the part inside the receiver: how far ahead of the back edge and how high, in mm
TOWER = [(0.8, -4), (0.2, 21.4), (23, 21.4), (27.5, 18.4), (34, 9.6), (50, 9.0), (53, 12.4), (72.6, 11.8), (75.0, -4)]
TOWER_HALF, CAVITY = mm(12.9), mm(11.5)
LIPS = [(0.0, 6.0, 1), (0.0, 22.9, 0.6), (21.0, 22.9, 2.5), (27.0, 17.0, 3.5), (22.0, 10.0, 3.5), (0.0, 6.0, 0)]
LIP_SEAT = [(-4.0, 26, 0), (21.1, 26, 0), (21.1, 23.0, 2.5), (27.15, 17.0, 3.5), (22.1, 9.85, 3.5), (-4.0, 5.3, 0)]
LIP_TOP, LIP_IN = mm(22.9), mm(6.6)
TOP_SHELL, SHELL_BACK, SHELL_GAP, SHELL_STEP, NOSE_UP = mm(13.4), mm(3.2), mm(21.6), mm(6.8), 3.0


def _ring(rear, front, inset=0.0):
    a, b = at(lerp_line(REAR, rear), rear), at(lerp_line(FRONT, front), front)
    dy, dz = b[0] - a[0], b[1] - a[1]
    length = math.hypot(dy, dz)
    u = 0.6
    for _ in range(6):
        row = rear + (front - rear) * u
        u = (at(lerp_line(STEP_LINE, row), row)[0] - a[0]) / dy
    half, d = HALF - inset, length * u
    side = []
    for k in range(4):
        t = math.radians(30 * k)
        side.append((half - CORNER_BACK * (1 - math.sin(t)), inset + CORNER_BACK * (1 - math.cos(t))))
    side += [(half, d - mm(0.3)), (half - STEP, d + mm(0.3))]
    for k in range(6):
        t = math.radians(18 * k)
        side.append((half - STEP - CORNER_FRONT * (1 - math.cos(t)), length - inset - CORNER_FRONT * (1 - math.sin(t))))
    return [(x, a[0] + dy * s / length, a[1] + dz * s / length) for x, s in side + [(-x, s) for x, s in reversed(side)]]


def _tower(points):
    return [(-mm(p[0]), mm(p[1]), *(mm(k) for k in p[2:])) for p in points]


def _body(bm):
    mesh.loft(bm, [_ring(*rows, inset=mm(0.8) if rows is ROWS[-1] else 0.0) for rows in ROWS])
    mesh.prism(bm, _tower(TOWER), -TOWER_HALF, TOWER_HALF)


def _cavity(bm):
    mesh.prism(bm, _tower([(2.4, 40), (2.4, 0), (6.8, -11), (72.4, -11), (72.4, 40)]), -CAVITY, CAVITY)


def _cuts(bm):
    for s in (1, -1):
        for row, c0, c1 in GROOVES:
            def line(col, off):
                return at(col, row + (col - c0) * TILT + off)
            mid = lerp_line(STEP_LINE, row)
            for a, b, x in ((c0, mid + 2, HALF), (mid - 4, c1, HALF - STEP)):
                side_slab(bm, s, [line(a, -0.85), line(b, -0.85), line(b, 0.85), line(a, 0.85)], x - mm(0.8), HALF + mm(3))
        for p in DIMPLES:
            across(bm, at(*p), mm(1.7), s * (HALF - mm(0.7)), s * (HALF + mm(3)), 14)
        # the steel lips stand in the tower's side
        side_slab(bm, s, _tower(LIP_SEAT), CAVITY - mm(0.2), TOWER_HALF + mm(2))
    # the floor's sunk middle
    a, b = (at(lerp_line(side, row), row) for side, row in zip((REAR, FRONT), ROWS[-1]))
    dy, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dy, dz)
    dy, dz = dy / n, dz / n

    def point(along, up):
        return a[0] + dy * along - dz * up * -1, a[1] + dz * along + dy * up * -1
    for s0, s1 in ((mm(7), n * 0.36), (n * 0.40, n * 0.62), (n * 0.66, n - mm(8))):
        mesh.prism(bm, [point(s0, -mm(4)), point(s1, -mm(4)), point(s1, mm(1.5)), point(s0, mm(1.5))], -mm(11.6), mm(11.6))


def _lips(bm):
    """Pressed steel let into the back of the tower and bent in over the top shell."""
    for s in (1, -1):
        side_slab(bm, s, _tower(LIPS)[:-1], CAVITY - mm(0.2), TOWER_HALF + mm(0.35), mm(0.4), steps=1)
        side_slab(bm, s, [(-mm(0.4), LIP_TOP - mm(1.3)), (-mm(0.4), LIP_TOP - mm(0.02)), (-mm(21), LIP_TOP - mm(0.02)), (-mm(23), LIP_TOP - mm(1.3))],
                  LIP_IN, CAVITY - mm(0.2))


def _shells(bm):
    for k in range(2):
        with mesh.transformed(bm, Matrix.Translation((0, -SHELL_BACK - k * SHELL_STEP, TOP_SHELL - k * SHELL_GAP)) @ Matrix.Rotation(math.radians(-NOSE_UP), 4, "X")):
            shell.build((0, 0, 0), 24 if k == 0 else 16)(bm)


_made = {}


def decal():
    """The maker's stamp in its frame, too worn to read in the picture: a guess at its letters."""
    if "mark" not in _made:
        c0, c1, top, foot = MARK
        (y0, z1), (y1, z0) = at(c0, top), at(c1, foot)
        wide, high = y0 - y1, z1 - z0
        d = Decal(PREFIX + "_Mark", (0.0, 0.0, wide, high))
        e = mm(0.28)
        for a, b, c, f in ((0, 0, wide, e), (0, high - e, wide, high), (0, 0, e, high), (wide - e, 0, wide, high)):
            d.shape([(a, b), (c, b), (c, f), (a, f)], 0, 0, 1)
        mid = wide * 0.42
        d.shape([(mid - mm(3.2), mm(0.9)), (mid - mm(2.2), mm(0.9)), (mid, high - mm(1.7)), (mid + mm(2.2), mm(0.9)), (mid + mm(3.2), mm(0.9)),
                 (mid + mm(0.6), high - mm(0.7)), (mid - mm(0.6), high - mm(0.7))], 0, 0, 1)
        d.text(["ИЖ"], wide * 0.17, high - mm(1.5), height=mm(2.6), spacing=1.1)
        d.text(["МАШ"], wide * 0.76, high - mm(1.5), height=mm(2.6), spacing=1.05)
        _made["mark"] = d
    return _made["mark"]


def _marks(g, co):
    c0, c1, top, foot = MARK
    (y0, _), (y1, z0) = at(c0, top), at(c1, foot)
    p, n = markings.xyz(g, co), markings.normal(g)
    out = 0.0
    for s in (1.0, -1.0):
        u = g.math("SUBTRACT", y0, p["Y"]) if s < 0 else g.math("SUBTRACT", p["Y"], y1)
        gate = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", n["X"], s), 0.8, 0.9), g.ramp(g.math("MULTIPLY", p["X"], s), mm(14), mm(15)))
        out = g.math("ADD", out, markings.project(g, decal(), u, g.math("SUBTRACT", p["Z"], z0), gate))
    return out


def _grain(g, co):
    """The moulded leather grain of the sides."""
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 1500.0, "Randomness": 1.0}, feature="SMOOTH_F1").outputs["Distance"]
    return g.ramp(cells, 0.10, 0.70)


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.6), 0.6)
    cut = _marks(g, co)
    col = g.mixc(g.math("MULTIPLY", _grain(g, co), 0.35), col, (0.016, 0.016, 0.0168))
    return g.mixc(g.math("MULTIPLY", cut, 0.6), col, (0.008, 0.008, 0.0085)), g.mixf(cut, rough, 0.7), g.math("MULTIPLY", m["rub"], 0.6), None


def height(g, co):
    return g.math("ADD", g.math("MULTIPLY", _marks(g, co), -0.7), g.math("MULTIPLY", _grain(g, co), -0.16))


def place(matrix, material, collection=COLLECTION, prefix=PREFIX):
    """Made at the scene's origin and then moved, so the cuts come out the same on every gun and the saved
    UVs fit."""
    made = Maker(prefix, collection)
    body = made("Mag8", _body, material(FINISH), 0.25, angle=179, sharp=34, segments=1, first=(_cavity,), cut=_cuts)
    crease(made("Lips", _lips, material("AKSteel"), 0.2, angle=179, segments=1, parent=body), 40)
    made("Shells", _shells, [material("Brass"), material(HULL)], 0.05, angle=179, segments=1, parent=body)
    body.location = Matrix(matrix).to_translation()
    return body
