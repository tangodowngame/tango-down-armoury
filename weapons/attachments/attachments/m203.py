"""The M203 40 mm grenade launcher, with a 9 inch and a 12 inch barrel, and its folding leaf sight.

Traced from square side pictures of both barrel lengths, scaled by the published barrels (228.6 and
304.8 mm) and checked by the overall lengths and by an M4 it is fitted to. Widths are judged from
pictures taken at an angle.

Origin: the launcher's axis at the breech face, muzzle along -Y. The rifle's bore lies BORE_UP above it.
The hand grip carries the barrel: slide the grip along -Y by up to TRAVEL and the barrel goes with it.
The sight has an origin of its own, on its underside below the leaf's hinge.
"""
import math

import bmesh

from weapon_kit import mesh, shapes


from .placing import fitted
from .shading import material

mm = mesh.mm_

SET = "M203"
BORE_UP = 56.0
TRAVEL = 120.0
BARRELS = {"Barrel9": 228.6, "Barrel12": 304.8}
R, BORE, CHAMBER, BREECH_R = 22.5, 20.3, 20.75, 22.5
SEGS = 36

HALF, WALL = 21.8, 1.9          # the bracket and the receiver above it
FLOOR, UNDER = 29.2, 26.3       # the bracket's floor and underside
REAR = 32.4
SHELL = 26.0                    # the round front of the receiver
HOUSING = 16.0
CLAMP = (-214.2, -201.6)        # the band round the rifle's barrel
CLAMP_R = 8.5

GRIP = (-164.6, -0.8)
RIBS = [-(7.0 + 15.25 * k) for k in range(11)]
VALLEY, RIB = 25.9, 29.4
GRIP_TOP = 18.6

CATCH_AT = (20.4, -65.0, 24.0)
CATCH_PRESS = -1.7              # degrees about Z, in towards the bracket
TRIGGER_AT = (0.0, 66.0, -9.0)
TRIGGER_PULL = 14.0             # degrees about X, to the rear
GUARD_AT = (0.0, 20.1, -31.8)
GUARD_OPEN = -100.0             # degrees about X, down and forward
LEAF_AT = (0.0, 0.0, 13.4)
LEAF_UP = -95.0                 # degrees about X


def _pts(points):
    return [tuple(mm(v) for v in p) for p in points]


def _slab(bm, points, x0, x1, r=0.0, steps=1, segs=2):
    mesh.slab(bm, _pts(points), mm(x0), mm(x1), mm(r), steps=steps, segs=segs)


def _box(bm, lo, hi):
    mesh.box(bm, tuple(mm(v) for v in lo), tuple(mm(v) for v in hi))


def _turn(bm, line, axis_z=0.0, segs=SEGS, closed=False, x=0.0, phase=0.0):
    y0 = line[0][0]
    mesh.lathe(bm, [(mm(y - y0), mm(r)) for y, r in line], (mm(x), mm(y0), mm(axis_z)), (0, 1, 0), segs,
               phase=phase, closed=closed)


# --- receiver ------------------------------------------------------------------------------------

TOP = [(-218.2, 40.6), (-200, 40.8), (-90.0, 41.2), (-66.0, 41.6), (-52, 42.4), (-39.0, 43.6), (-28.0, 46.0), (-15.0, 50.2),
       (-5.6, 54.2), (3.0, 58.2), (11.2, 61.4), (18.0, 64.4), (23.5, 66.0), (REAR, 66.0)]


def _section(y, top, below):
    """Half a section, from the middle of the underside out, over the wall and down to the floor.
    `below` is where the underside lies, or None where the receiver is round."""
    n = 8
    if below is None:
        e1 = math.acos(HALF / SHELL)
        out = [(SHELL * math.sin(t), -SHELL * math.cos(t)) for t in ((math.pi / 2 + e1) * k / n for k in range(n + 1))]
    else:
        out = [((HALF - 1.0) * k / (n - 1), below) for k in range(n)] + [(HALF, below + 1.0)]
    # above the bore the walls follow the rifle's round handguard
    crown = 23.4
    reach = max(0.0, top - BORE_UP)
    out += [(HALF, min(top - 1.0, BORE_UP)), (math.sqrt(crown ** 2 - reach ** 2) - 1.4 if reach > 8.3 else HALF, top - 0.8)]
    x_top = out[-1][0] - 0.8
    out += [(x_top, top), (x_top - WALL + 0.8, top)]
    inner = HALF - WALL
    out += [(inner, FLOOR + 9.0), (inner * 0.9, FLOOR + 4.2), (inner * 0.62, FLOOR + 1.0), (0.0, FLOOR)]
    return [(mm(x), mm(y), mm(z)) for x, z in out]


def _receiver_shell(bm):
    under = [(y, UNDER) for y, _ in TOP if y < 0] + [(0.9, UNDER)]
    rows = [(y, b) for y, b in under]
    rows += [(0.9, None), (12.6, None), (13.2, 8.4), (18.0, 11.2), (23.5, 14.4), (REAR, 19.4)]
    rings = []
    for y, below in rows:
        half = _section(y, shapes.lerp_line(TOP, y), below)
        rings.append(half + [(-x, a, z) for x, a, z in reversed(half[1:-1])])
    mesh.loft(bm, rings)


def _housing(bm):
    line = [(10.0, -25.6, 0), (28.6, -25.6, 0.6), (32.0, -21.6, 2.0), (38.5, -17.6, 2.0), (69.5, -15.4, 0.6), (73.6, -10.2, 0.6), (73.6, 19.4, 0.6),
            (67.4, 19.4, 0.4), (67.4, 22.0, 0.6), (38.0, 22.0, 0.6), (26.0, 16.4, 0.5), (10.0, 7.8, 0)]
    _slab(bm, line, -HOUSING, HOUSING, 0.7)
    # the lug the trigger guard hangs from
    _slab(bm, [(12.0, -24.0, 0), (15.6, -34.6, 3.0), (20.2, -37.2, 4.0), (25.6, -34.4, 3.0), (27.4, -21.0, 0)], 3.6, 7.4)
    _slab(bm, [(12.0, -24.0, 0), (15.6, -34.6, 3.0), (20.2, -37.2, 4.0), (25.6, -34.4, 3.0), (27.4, -21.0, 0)], -7.4, -3.6)
    shapes.across(bm, (mm(20.1), mm(-31.8)), mm(1.7), mm(-8.6), mm(8.6), 8, mm(0.3))
    # the safety, swung forward to fire
    curve = mesh.fillet(_pts([(37.5, -15.0), (33.6, -21.0), (32.0, -29.0), (33.4, -35.5), (36.6, -39.2)]), mm(6.0), 5, closed=False)
    _strap(bm, curve, [mm(3.4)] * (len(curve) - 1) + [mm(2.4)], 2.1)
    for side in (1, -1):
        shapes.stud(bm, side, mm(HOUSING), (mm(66.0), mm(-9.0)), mm(3.2), mm(1.5), 11)
        shapes.stud(bm, side, mm(HOUSING), (mm(36.0), mm(-13.5)), mm(1.5), mm(1.3), 6)


def _guides(bm):
    """The rails the barrel hangs from, and the frame of the catch's slot on the left."""
    for side in (1, -1):
        lo, hi = sorted((side * 13.4, side * 17.0))
        _box(bm, (lo, -216.4, 19.6), (hi, -2.4, UNDER + 1.2))
    _box(bm, (15.8, -141.8, 20.8), (HALF - 1.2, -57.4, 22.0))
    for a, b in ((-140.6, -135.8), (-63.4, -58.6)):
        _box(bm, (14.6, a, 21.95), (HALF - 2.4, b, UNDER + 2.6))


def _saddle(bm):
    """The seat under the rifle's barrel, the band over it and the bolts that hold the band down."""
    a, b = CLAMP
    seat = [(a - 2.6, UNDER + 1.4), (a - 2.6, 45.2), (b + 1.0, 45.2), (b + 6.4, 41.4), (b + 10.0, 40.0), (b + 10.0, UNDER + 1.4)]
    _slab(bm, seat, -11.5, 11.5, 0.6, segs=1)
    mesh.lathe(bm, [(0, mm(CLAMP_R)), (0, mm(CLAMP_R + 2.8)), (mm(b - a), mm(CLAMP_R + 2.8)), (mm(b - a), mm(CLAMP_R))], (0, mm(a), mm(BORE_UP)),
               (0, 1, 0), 28, closed=True)
    for side in (1, -1):
        lo, hi = sorted((side * 9.2, side * 12.8))
        _slab(bm, [(a + 1.3, 32.6, 1.2), (b - 1.3, 32.6, 1.2), (b - 1.3, 57.4, 2.4), (a + 1.3, 57.4, 2.4)], lo, hi, 0.4, segs=2)
        shapes.stud(bm, side, mm(12.8), (mm((a + b) / 2), mm(37.6)), mm(3.5), mm(2.6), 10)
        shapes.stud(bm, side, mm(12.8), (mm((a + b) / 2), mm(52.6)), mm(1.7), mm(1.4), 6)
    mesh.lathe(bm, [(0, mm(1.9)), (mm(7.4), mm(1.9)), (mm(7.6), mm(3.3)), (mm(10.8), mm(3.0))], (mm(-6.0), mm(a - 1.0), mm(39.0)), (0, -1, 0), 10)


def _boss(bm):
    """The half ring that sits against the rifle's barrel nut."""
    y0, y1 = REAR - 1.6, REAR + 1.3
    prof = [(0, mm(14.6)), (0, mm(18.4)), (mm(y1 - y0), mm(18.4)), (mm(y1 - y0), mm(14.6))]
    down = mesh.axis_angle((0, 1, 0), (0, 0, -1))
    mesh.lathe_arc(bm, prof, (0, mm(y0), mm(BORE_UP)), (0, 1, 0), down - 1.9, down + 1.9, 18)


def _receiver(bm):
    for shape in (_receiver_shell, _housing, _guides, _saddle, _boss):
        shape(bm)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges)
    long = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=long, quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.4), verts=bm.verts, edges=bm.edges, delimit={"MATERIAL"})
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")


# --- barrel and hand grip ------------------------------------------------------------------------

def _barrel(length):
    def build(bm):
        e = -length
        line = [(0.0, 21.55), (0.0, BREECH_R - 0.5), (-0.5, BREECH_R), (-160.0, R), (e + 0.9, R), (e, R - 0.9), (e, BORE + 0.7), (e + 0.7, BORE),
                (-52.0, BORE), (-54.0, CHAMBER), (-1.9, CHAMBER), (-1.9, 21.55)]
        # out from the breech, down the outside and back along the bore
        _turn(bm, line, closed=True)
        for f in bm.faces:
            c = f.calc_center_median()
            if math.hypot(c.x, c.z) < mm(BORE + 0.6) and c.y > mm(e + 0.8):
                f.material_index = 1
        _box(bm, (-3.8, -166.0, 20.6), (3.8, -3.0, 25.4))
    return build


GRIP_ANGLES = 21                 # steps round the ribbed part, which ends 28 degrees above the middle


def _grip(bm):
    top, end = math.asin(GRIP_TOP / VALLEY), math.radians(28.0)
    ribbed = [-math.pi - end + (math.pi + 2 * end) * k / GRIP_ANGLES for k in range(GRIP_ANGLES + 1)]
    above = [math.radians(36.0), top]
    angles = [-math.pi - a for a in reversed(above)] + ribbed + above
    rows = [(GRIP[1], 0.0, -0.6), (GRIP[1] - 0.6, 0.0, 0.0)]
    for y in RIBS:
        for t, h in ((-4.4, 0.0), (-1.8, 1.0), (1.8, 1.0), (4.4, 0.0)):
            rows.append((y - t, h, 0.0))
    rows = sorted(rows, reverse=True) + [(GRIP[0] + 0.6, 0.0, 0.0), (GRIP[0], 0.0, -0.6)]
    rings = []
    for y, h, d in rows:
        ring = []
        for a in angles:
            up = math.degrees(math.asin(math.sin(a)))
            k = 1.0 - shapes.smooth((up - 28.0) / 8.0)
            r = VALLEY + d + (RIB - VALLEY) * h * k
            ring.append(bm.verts.new((mm(r * math.cos(a)), mm(y), mm(r * math.sin(a)))))
        rings.append(ring)
    inner = [[bm.verts.new((mm((R + 0.45) * math.cos(a)), mm(y), mm(min((R + 0.45) * math.sin(a), GRIP_TOP)))) for a in angles] for y in (GRIP[0], GRIP[1])]
    n = len(angles)
    loop = rings + inner
    for a, b in zip(loop, loop[1:] + loop[:1]):
        for i in range(n - 1):
            mesh._face(bm, (a[i], a[i + 1], b[i + 1], b[i]))
    for i in (0, n - 1):
        edge = [r[i] for r in rings] + [r[i] for r in inner]
        mesh._face(bm, edge if i else edge[::-1])
    # the flat rails along its top edges
    for side in (1, -1):
        lo, hi = sorted((side * 15.6, side * 19.6))
        _slab(bm, [(GRIP[0] + 1.4, 15.4, 0), (GRIP[1] - 5.6, 15.4, 0), (GRIP[1] - 5.6, GRIP_TOP + 0.3, 1.0), (GRIP[0] + 1.4, GRIP_TOP + 0.3, 1.0)], lo, hi, 0.4)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")


def _strap(bm, line, widths, half):
    """A flat strap bent along a side view line, its sides in quads."""
    n = len(line)
    outline = mesh.strip(line, widths)
    left, right = outline[:n], outline[n:][::-1]
    rows = [[bm.verts.new((mm(x), *p)) for x, p in ((-half, a), (half, a), (half, b), (-half, b))] for a, b in zip(left, right)]
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            mesh._face(bm, (r0[i], r0[j], r1[j], r1[i]))
    mesh._face(bm, rows[0][::-1])
    mesh._face(bm, rows[-1])


# --- controls ------------------------------------------------------------------------------------

def _catch(bm):
    x, y, z = CATCH_AT
    # an arm in the slot, bent out past the slot's frame to the plate
    line = [(19.65, y + 0.8), (19.65, y - 34.0), (20.8, y - 37.0), (24.6, y - 39.4), (25.3, y - 41.0)]
    path = mesh.strip(_pts(line), [mm(w) for w in (1.7, 1.7, 1.6, 1.0, 0.5)])
    lo = [bm.verts.new((px, py, mm(22.7))) for px, py in path]
    hi = [bm.verts.new((px, py, mm(24.9))) for px, py in path]
    n = len(path)
    mesh._face(bm, lo[::-1])
    mesh._face(bm, hi)
    for i in range(n):
        mesh._face(bm, (lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    _slab(bm, [(-126.6, 20.7, 1.2), (-103.6, 20.7, 1.2), (-103.6, 35.4, 4.0), (-126.6, 35.4, 4.0)], 24.0, 26.7, 0.5, segs=3)


def _trigger(bm):
    line = _pts([(64.2, -9.0), (64.4, -17.0), (64.8, -23.5), (63.2, -30.0), (58.6, -36.2)])
    curve = mesh.fillet(line, mm(14.0), 12, closed=False)
    widths = [mm(6.4 - 2.8 * i / (len(curve) - 1)) for i in range(len(curve))]
    _strap(bm, curve, widths, 3.4)


def _guard(bm):
    """A flat strap from its hinge round to a clip in front of the magazine well."""
    line = [(20.1, -31.8), (27.0, -35.2), (32.0, -43.0), (39.0, -47.6), (60.0, -47.9), (69.2, -45.6), (75.4, -33.0), (77.2, -24.6), (79.0, -20.6), (77.4, -17.4), (79.4, -14.6)]
    radii = [0, 9.0, 9.0, 9.0, 14.0, 12.0, 6.0, 2.0, 1.4, 1.4, 0]
    curve = mesh.fillet([(mm(y), mm(z), mm(r)) for (y, z), r in zip(line, radii)], 0.0, 6, closed=False)
    half = 2.2
    _strap(bm, curve, mm(1.9), half)
    mesh.cylinder(bm, (mm(-half - 1.1), mm(20.1), mm(-31.8)), (mm(half + 1.1), mm(20.1), mm(-31.8)), mm(3.4), 14)


# --- leaf sight ----------------------------------------------------------------------------------

def _sight_base(bm):
    _box(bm, (-10.4, -84.7, 0.0), (10.4, 7.1, 7.4))
    wall = [(-86.0, 6.0, 0), (8.4, 6.0, 0), (6.6, 21.0, 2.0), (-12.0, 21.0, 4.0), (-17.4, 17.4, 4.0), (-86.0, 17.4, 9.0)]
    for side in (1, -1):
        lo, hi = sorted((side * 9.0, side * 11.6))
        _slab(bm, wall, lo, hi, 0.5, segs=3)
    shapes.across(bm, (0.0, mm(LEAF_AT[2])), mm(2.0), mm(-12.9), mm(0.0), 8)
    # the wide screw head on the left, and the bolt through the foot
    mesh.lathe(bm, [(0, mm(5.0)), (mm(1.6), mm(5.0)), (mm(2.2), mm(4.4))], (mm(11.4), 0.0, mm(LEAF_AT[2])), (1, 0, 0), 14)
    for side in (1, -1):
        shapes.stud(bm, side, mm(10.4), (mm(-39.0), mm(3.9)), mm(2.4), mm(2.0), 10)


def _leaf(bm):
    """Lying forward in its base: a framed plate with a long window, and the block it turns on."""
    z0, z1 = 14.0, 15.4
    outer = [(-7.4, -23.0), (7.4, -23.0), (7.4, -72.0), (5.4, -75.6), (-5.4, -75.6), (-7.4, -72.0)]
    windows = [[(-4.6, -31.0), (4.6, -31.0), (4.6, -48.0), (-4.6, -48.0)], [(-4.6, -51.0), (4.6, -51.0), (4.6, -70.0), (-4.6, -70.0)]]
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    pts, edges = [Vector(p) for p in outer], []
    for w in windows:
        n = len(pts)
        pts += [Vector(p) for p in w]
        edges += [(n + i, n + (i + 1) % 4) for i in range(4)]
    _, _, tris, source, *_ = delaunay_2d_cdt(pts, edges, [list(range(len(outer)))], 1, 1e-6)
    lo = [bm.verts.new((mm(p.x), mm(p.y), mm(z0))) for p in pts]
    hi = [bm.verts.new((mm(p.x), mm(p.y), mm(z1))) for p in pts]
    for t in tris:
        ids = [source[i][0] for i in t]
        c = sum((pts[i] for i in ids), Vector((0, 0))) / 3
        if any(abs(c.x) < 4.6 and w[2][1] < c.y < w[0][1] for w in windows):
            continue
        mesh._face(bm, [lo[i] for i in ids])
        mesh._face(bm, [hi[i] for i in ids])
    start = 0
    for ring in [outer] + windows:
        n = len(ring)
        for i in range(n):
            j = (i + 1) % n
            mesh._face(bm, (lo[start + i], lo[start + j], hi[start + j], hi[start + i]))
        start += n
    block = [(4.0, 10.0, 2.4), (4.0, 16.6, 1.4), (-26.0, 17.4, 0.8), (-26.0, 15.0, 0.4), (-14.0, 9.6, 1.0)]
    _slab(bm, block, -8.6, 8.6, 0.5)


# --- placing -------------------------------------------------------------------------------------

def _ob(name, collection, build, finishes, at, pivot=(0.0, 0.0, 0.0), parent=None, crease=35.0, bevel=0.0):
    from weapon_kit.scene import finish, world
    p = tuple(mm(v) for v in pivot)
    mats = [material(f) for f in finishes]

    def about(bm):
        build(bm)
        bmesh.ops.translate(bm, verts=bm.verts, vec=tuple(-c for c in p))
    ob = fitted(name, collection, about, mats, tuple(a + c for a, c in zip(at, p)), parent)
    if bevel:
        finish(ob, mm(bevel), segments=1, angle=50)
    return shapes.crease(ob, crease)


def place(collection, prefix, at, parent=None, barrels=None):
    """`at` is the breech face on the launcher's axis. Returns the receiver, which carries the rest."""
    n = prefix + "_M203"
    r = _ob(n + "Receiver", collection, _receiver, ["M203Black"], at, parent=parent)
    g = _ob(n + "Grip", collection, _grip, ["M203Grip"], at, parent=r, crease=62.0)
    for name, length in BARRELS.items():
        _ob(n + name, (barrels or {}).get(name, collection), _barrel(length), ["M203Barrel", "Bore"], at, parent=g)
    _ob(n + "Trigger", collection, _trigger, ["M203Steel"], at, TRIGGER_AT, r, 50.0)
    _ob(n + "Guard", collection, _guard, ["M203Steel"], at, GUARD_AT, r, 40.0)
    _ob(n + "Catch", collection, _catch, ["M203Steel"], at, CATCH_AT, r, 40.0)
    return r


def place_sight(collection, prefix, at, parent=None):
    """`at` is the flat it stands on, below the leaf's hinge; it reaches 86 mm forward and 9 back."""
    b = _ob(prefix + "_M203Sight", collection, _sight_base, ["M203Black"], at, parent=parent)
    _ob(prefix + "_M203Leaf", collection, _leaf, ["M203Black"], at, LEAF_AT, b)
    return b
