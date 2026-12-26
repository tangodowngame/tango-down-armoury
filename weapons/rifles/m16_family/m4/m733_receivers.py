"""The Model 733's receivers: the M16A2's forward assist and case deflector under a carry handle
with the older rear sight, which has a drum on the right side and no elevation wheel."""
import math

import bpy
from mathutils.bvhtree import BVHTree

from weapon_kit import mesh
from weapon_kit.scene import part

from . import frame, m16a2_receivers as a2, reuse
from .frame import mm

COLLECTION = "Base_M733"

# side outline in mm (y, z, corner radius), traced from a right side photograph
OUTLINE = [(-153.0, 78.0, 0), (-153.0, 117.7, 12.5), (30.0, 135.8, 0), (30.0, 88.4, 0),
           (12.0, 88.4, 0), (9.4, 85.8, 0), (9.4, 78.0, 0)]
WINDOW = [(-147.5, 90.5, 9.0), (-14.6, 90.5, 5.5), (-28.9, 115.3, 7.5), (-147.5, 115.3, 12.0)]
WINDOW_ROUND = mm(1.5)
EDGE = mm(1.0)


def _bend(a, corner, b, steps):
    """Stations round a smooth bend from a to b, whose straight ends meet at `corner`."""
    out = []
    for i in range(steps + 1):
        t = i / steps
        out.append(tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * c + t * t * q
                         for p, c, q in zip(a, corner, b)))
    return out


# height, how far back the rear edge reaches there, how deep its rounding is seen from above
REAR = [(140.0, -13.7, 2.2), *_bend((131.6, -13.7, 2.2), (131.6, -7.9, 2.2), (122.9, -3.4, 2.4), 10),
        (116.0, 0.2, 4.2), (109.0, 3.8, 6.0),
        *_bend((97.5, 9.6, 8.5), (90.3, 13.3, 10.2), (90.0, 23.9, 12.0), 8), (78.0, 23.9, 12.0)]
REAR_ARC = 24
# the hollow under the sight, open to the window
HOLLOW = [(-32.0, 91.6, 0), (8.6, 91.6, 5.5), (1.4, 108.0, 3.5), (-32.0, 108.0, 0)]
HOLLOW_DEPTH = mm(2.8)
CHANNEL = [(-4.8, 122.3), (4.8, 122.3), (7.2, 125.4), (7.2, 145.0), (-7.2, 145.0),
           (-7.2, 125.4)]
WELL = ((mm(-5.6), mm(-24.4), mm(113.2)), (mm(5.6), mm(-6.8), mm(145)))
SCOPE_HOLE = (mm(-85.0), mm(4.0))

DRUM = (mm(-15.3), mm(118.3))
DRUM_R, DRUM_OUT, DRUM_TEETH = mm(8.9), mm(3.4), 27
DRUM_HOLES, DRUM_HOLE_R = mm(6.2), mm(1.15)
LEAF_Y, LEAF_HALF = mm(-11.2), mm(4.1)
APERTURE_Z = mm(125.2)


def _pts(points):
    return [tuple(mm(v) for v in p) for p in points]


def _rear(half):
    def build(bm):
        rings = []
        for z, y, deep in REAR:
            # a little wider than the handle above its foot, so that their flat sides do not meet
            wide = half * (1.03 if z > 97 else 1.0)
            z, y, deep = mm(z), mm(y), mm(deep)
            arc = [(wide * math.cos(math.pi * i / REAR_ARC), y - deep + deep * math.sin(math.pi * i / REAR_ARC))
                   for i in range(REAR_ARC + 1)]
            rings.append([(x, v, z) for x, v in [(-wide, mm(-170)), (wide, mm(-170))] + arc])
        mesh.loft(bm, rings)
    return build


def _handle(half):
    def body(bm):
        mesh.slab(bm, _pts(OUTLINE), -half, half, EDGE, steps=2, segs=12)

    def window(side):
        return lambda bm: mesh.flared_cut(bm, _pts(WINDOW), -side * mm(0.5), side * half,
                                          WINDOW_ROUND, steps=2, segs=8)

    def hollow(side):
        return lambda bm: mesh.flared_cut(bm, _pts(HOLLOW), side * (half - HOLLOW_DEPTH),
                                          side * half, mm(0.6), steps=1, segs=10)

    def notch(bm):
        y0, y1, x, z = a2.LATCH_NOTCH
        mesh.box(bm, (x, y0, mm(70)), (mm(20), y1, z))

    def hole(bm):
        y, r = SCOPE_HOLE
        mesh.cylinder(bm, (0, y, mm(110)), (0, y, mm(135)), r, 16)
    solid = a2._solid
    return a2._combine([
        ("", solid(body)), ("INTERSECT", solid(_rear(half))),
        ("DIFFERENCE", solid(lambda bm: mesh.extrude_y(bm, _pts(CHANNEL), mm(-175), mm(40)))),
        ("DIFFERENCE", solid(lambda bm: mesh.box(bm, *WELL))),
        ("DIFFERENCE", solid(window(1))), ("DIFFERENCE", solid(window(-1))),
        ("DIFFERENCE", solid(hollow(1))), ("DIFFERENCE", solid(hollow(-1))),
        ("DIFFERENCE", solid(notch)), ("DIFFERENCE", solid(hole))])


def even(ob):
    """Flat sides shaded flat: their normals no longer lean towards the rounded edges."""
    m = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    m.mode, m.weight, m.keep_sharp = "FACE_AREA", 50, True
    return ob


def _add(bm, other):
    me = bpy.data.meshes.new("_add")
    other.to_mesh(me)
    other.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def _sight(half):
    y, z = DRUM

    def drum(bm):
        x = -(half - mm(1.5))
        out = DRUM_OUT + mm(1.5)
        rings = mesh.lathe(bm, [(0, DRUM_R - mm(0.9)), (mm(1.7), DRUM_R - mm(0.9)),
                                (mm(2.1), DRUM_R), (out - mm(0.6), DRUM_R),
                                (out, DRUM_R - mm(0.7))], (x, y, z), (-1, 0, 0), DRUM_TEETH * 2)
        for ring in rings[2:4]:
            for v in ring[::2]:
                v.co.y = y + (v.co.y - y) * 0.97
                v.co.z = z + (v.co.z - z) * 0.97

    def holes(bm):
        x = -(half + DRUM_OUT)
        for k in range(5):
            a = math.radians(-90 + 72 * k)
            c = (y + DRUM_HOLES * math.cos(a), z + DRUM_HOLES * math.sin(a))
            mesh.cylinder(bm, (x - mm(1), *c), (x + mm(1.6), *c), DRUM_HOLE_R, 20)

    def hub(bm):
        x = -(half + DRUM_OUT)
        mesh.lathe(bm, [(0, mm(2.7)), (mm(1.9), mm(2.7)), (mm(2.4), mm(2.1))],
                   (x + mm(1.2), y, z), (-1, 0, 0), 20)

    def screw(bm):
        mesh.lathe(bm, [(0, mm(3.3)), (mm(3.4), mm(3.3)), (mm(3.9), mm(2.8))],
                   (half - mm(1.5), y, z), (1, 0, 0), 20)

    def slot(bm):
        mesh.box(bm, (half + mm(1.3), y - mm(5), z - mm(0.55)), (half + mm(4), y + mm(5), z + mm(0.55)))

    def shaft(bm):
        mesh.cylinder(bm, (-mm(7), y, mm(117.4)), (mm(7), y, mm(117.4)), mm(3.0), 20)

    def upright(bm):
        w, n = LEAF_HALF, 14
        line = [(-w, mm(116.0)), (w, mm(116.0))] + [
            (w * math.cos(math.pi * i / n), APERTURE_Z + w * math.sin(math.pi * i / n))
            for i in range(n + 1)]
        mesh.extrude_y(bm, line, LEAF_Y - mm(2.0), LEAF_Y)

    def level(bm):
        w = LEAF_HALF
        mesh.slab(bm, [(LEAF_Y - mm(1), mm(119.4)), (LEAF_Y - mm(1), mm(121.2)),
                       (mm(-23.6), mm(121.2)), (mm(-23.6), mm(119.4))], -w, w, 0)

    def peephole(bm):
        mesh.cylinder(bm, (0, LEAF_Y - mm(5), APERTURE_Z), (0, LEAF_Y + mm(5), APERTURE_Z),
                      mm(1.1), 20)

    def cup(bm):
        mesh.lathe(bm, [(0, mm(1.0)), (mm(1.0), mm(2.6)), (mm(2.0), mm(2.6))],
                   (0, LEAF_Y - mm(1.0), APERTURE_Z), (0, 1, 0), 20)

    def second(bm):
        mesh.cylinder(bm, (0, mm(-19.2), mm(110)), (0, mm(-19.2), mm(130)), mm(2.4), 16)
    solid, combine = a2._solid, a2._combine

    def build(bm):
        _add(bm, combine([("", solid(drum)), ("DIFFERENCE", solid(holes)), ("UNION", solid(hub))]))
        _add(bm, combine([("", solid(screw)), ("DIFFERENCE", solid(slot))]))
        _add(bm, combine([("", solid(upright)), ("UNION", solid(level)), ("UNION", solid(shaft)),
                          ("DIFFERENCE", solid(peephole)), ("DIFFERENCE", solid(cup)),
                          ("DIFFERENCE", solid(second))]))
    return build


FENCE = [(-79.2, 20.4, 4.5), (-62.2, 20.4, 3.0), (-62.2, 40.6, 3.0), (-79.2, 40.6, 4.5)]
FENCE_WALL, FENCE_X = mm(2.1), mm(-19.7)
PINS = ((mm(-38.0), mm(27.0), mm(2.0)), (mm(-57.0), mm(34.5), mm(2.0)))
SELECTOR_END = (mm(-9.8), mm(35.0), mm(4.6))
PROUD, SUNK = mm(1.25), mm(0.9)


def _lower(bm):
    """The fence round the magazine release and the pins' ends, which the shared lower leaves out."""
    wall = BVHTree.FromBMesh(bm)
    walls = {}
    for y, z, _ in PINS + (SELECTOR_END,):
        for side in (-1, 1):
            walls[y, side] = wall.ray_cast((side * mm(60), y, z), (-side, 0, 0))[0].x
    outer = _pts(FENCE)
    inner = [(y, z, max(r - FENCE_WALL, mm(0.8))) for (y, z), (_, _, r) in
             zip(mesh.offset([p[:2] for p in outer], FENCE_WALL), outer)]
    _add(bm, a2._combine([
        ("", a2._solid(lambda b: mesh.slab(b, outer, FENCE_X, mm(-16.2), mm(0.7), steps=2, segs=5))),
        ("DIFFERENCE", a2._solid(lambda b: mesh.slab(b, inner, mm(-25), mm(-10), 0, segs=5)))]))

    def ends(b):
        for y, z, r in PINS + (SELECTOR_END,):
            for side in (-1, 1) if r < mm(3) else (-1,):
                x = walls[y, side] - side * SUNK
                mesh.lathe(b, [(0, r), (SUNK + PROUD - mm(0.4), r),
                               (SUNK + PROUD, r - mm(0.4))], (x, y, z), (side, 0, 0),
                           12 if r < mm(3) else 24)
    _add(bm, a2._solid(ends))


def lettered(face):
    """The lower's left side, the only one with markings."""
    c = face.calc_center_median()
    return face.normal.x > 0.9 and c.z > mm(-4) and c.x > mm(15)


def inside(face):
    """The upper's own bore, seen only through the port."""
    c, n = face.calc_center_median(), face.normal
    z = c.z - frame.BORE_Z
    r = math.hypot(c.x, z)
    return r < mm(16.5) and n.x * c.x + n.z * z < -0.3 * r


HINGE = (mm(-19.7), mm(-102.0), mm(58.7))
COVER_Y = (mm(-138.8), mm(-64.0))
COVER_IN, COVER_OUT = mm(18.55), mm(19.95)
COVER_LOW, COVER_HIGH, COVER_CORNER = -9.0, 43.5, mm(3.0)
BARREL_R, ROD_R = mm(2.1), mm(1.35)
GAP = (mm(-109.5), mm(-94.0))
LATCH = (mm(-106.0), mm(-95.4))


def _on(r, degrees, y):
    a = math.radians(degrees)
    return (-r * math.cos(a), y, frame.BORE_Z + r * math.sin(a))


def _bead(bm, path):
    """A pressed rib along (degrees, y) points on the cover, its base kept inside the plate."""
    section = [(-1.4, -0.2), (-1.4, 0.3), (-0.75, 1.15), (0.75, 1.15), (1.4, 0.3), (1.4, -0.2)]
    flat = [(math.radians(a) * COVER_OUT, y) for a, y in path]
    rings = []
    for i, (s, y) in enumerate(flat):
        steps = [(q[0] - p[0], q[1] - p[1]) for p, q in zip(flat[max(i - 1, 0):i + 1],
                                                            flat[max(i - 1, 0) + 1:i + 2])]
        units = [(u / math.hypot(u, v), v / math.hypot(u, v)) for u, v in steps]
        u, v = (sum(c) for c in zip(*units))
        n = math.hypot(u, v)
        u, v = u / n, v / n
        widen = 1.0 / (u * units[0][0] + v * units[0][1])
        rings.append([_on(COVER_OUT + mm(up), math.degrees((s - v * mm(w) * widen) / COVER_OUT),
                          y + u * mm(w) * widen) for w, up in section])
    mesh.loft(bm, rings)


def _cover(bm):
    """The port's cover, shut: a curved plate with two pressed ribs, its latch and its hinge."""
    y0, y1 = COVER_Y
    turn = math.degrees(COVER_CORNER / COVER_OUT)
    places = [(COVER_LOW + (COVER_HIGH - turn - COVER_LOW) * k / 7, 0.0) for k in range(8)]
    places += [(COVER_HIGH - turn * (1 - math.sin(math.pi / 2 * k / 5)),
                COVER_CORNER * (1 - math.cos(math.pi / 2 * k / 5))) for k in range(1, 6)]
    c = mm(0.35)
    mesh.loft(bm, [[_on(COVER_IN, a, y0 + d), _on(COVER_OUT - c, a, y0 + d),
                    _on(COVER_OUT, a, y0 + d + c), _on(COVER_OUT, a, y1 - d - c),
                    _on(COVER_OUT - c, a, y1 - d), _on(COVER_IN, a, y1 - d)] for a, d in places])
    for a, b in ((y0 + mm(4.6), LATCH[0] - mm(3.4)), (LATCH[1] + mm(3.4), y1 - mm(4.6))):
        path = [(4.0, a), (14.0, a), (24.0, a), (31.0, a), (35.0, a + mm(1.2)), (36.5, a + mm(3.6)),
                (36.5, (a + b) / 2), (36.5, b - mm(3.6)), (35.0, b - mm(1.2)), (31.0, b),
                (24.0, b), (14.0, b), (4.0, b)]
        _bead(bm, path)
    low, high = 6.0, 34.0
    steps = [low + (high - low) * k / 4 for k in range(5)]
    c = mm(0.5)
    mesh.loft(bm, [[_on(COVER_OUT - mm(0.35), a, LATCH[0]), _on(COVER_OUT + mm(1.7) - c, a, LATCH[0]),
                    _on(COVER_OUT + mm(1.7), a, LATCH[0] + c), _on(COVER_OUT + mm(1.7), a, LATCH[1] - c),
                    _on(COVER_OUT + mm(1.7) - c, a, LATCH[1]), _on(COVER_OUT - mm(0.35), a, LATCH[1])]
                   for a in steps])
    x, _, z = HINGE
    inset = mm(1.2)
    for a, b in ((y0 + inset, GAP[0]), (GAP[1], y1 - inset)):
        mesh.lathe(bm, [(0, BARREL_R - mm(0.3)), (mm(0.3), BARREL_R), (b - a - mm(0.3), BARREL_R),
                        (b - a, BARREL_R - mm(0.3))], (x, a, z), (0, 1, 0), 14)
    with mesh.material(1):
        for a, b in ((mm(-147.6), y0 + 2 * inset), (GAP[0] - inset, GAP[1] + inset),
                     (y1 - 2 * inset, mm(-57.2))):
            mesh.cylinder(bm, (x, a, z), (x, b, z), ROD_R, 12)


def build():
    lower = even(reuse.smooth(reuse.copy("M4_Lower", "M733_Lower", COLLECTION, edit=_lower)))
    rail_half = []

    def handle(half):
        rail_half.append(half)
        return _handle(half)
    up = even(reuse.smooth(reuse.copy("M4_Upper", "M733_Upper", COLLECTION,
                                      edit=lambda bm: a2._forging(bm, handle))))
    even(reuse.smooth(part("M733_RearSight", COLLECTION, _sight(rail_half[0]), "M4_Steel",
                           origin=(0.0,) + DRUM, parent=up)))
    even(reuse.smooth(part("M733_PortCover", COLLECTION, _cover, ["M4_Anodised", "M4_Steel"],
                           origin=HINGE, parent=up)))
    return lower, up
