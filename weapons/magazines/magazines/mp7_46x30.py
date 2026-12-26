"""The MP7's magazines, smoked clear plastic with the rounds showing through: 40 rounds, curved forward below the
grip, and 20 rounds, whose floor plate closes the grip flush. Origin: the middle of the front edge at the height
where the grip's side is cut away for the collar."""
import math

from weapon_kit import markings, mesh, wear
from weapon_kit.markings import Decal
from weapon_kit.scene import finish, part
from weapon_kit.shapes import lerp_line, side_slab

from . import round46

mm = mesh.mm_

FINISH = "MP7Smoke"
ALPHA = 0.80

TOP = mm(98.0)  # over the origin, straight all the way
DEPTH = 45.2
# half the section, front to back: (half width, distance from the front edge)
SECTION = [(3.6, 0.0), (6.3, 0.75), (8.3, 2.7), (9.2, 5.6), (9.4, 8.0), (9.4, 40.8), (8.9, 41.6), (7.2, 41.7), (7.2, 43.0), (7.9, 43.1), (7.9, 44.6), (7.3, DEPTH)]
# how far it leans, in degrees, at distances down the front edge below the origin
LEAN = [(-16, 0.0), (-6, 4.6), (4, 8.0), (14, 9.7), (33, 12.0), (52, 14.2), (72, 15.6), (90, 16.0)]
STEP_DOWN = mm(1.0)

COLUMN_X, HEAD_IN = mm(3.45), mm(3.4)  # the rounds' two columns, and their heads ahead of the back wall
PITCH = mm(4.41)
FIRST = TOP + mm(4.3)
FOOT_40, FOOT_20 = mm(76.0), mm(1.0)
COLLAR_HALF = mm(15.5)
COLLAR = [(10.4, -0.4, 1), (44.6, -0.4, 1), (44.6, -6.0, 1), (7.2, -6.0, 1)]
FLOOR_20 = [(10.4, -0.4, 0.8), (45.2, -0.4, 1), (45.2, -5.6, 1), (7.2, -5.6, 0.8)]


def _path():
    """(distance, y, z, lean) down the front edge."""
    out, y, z, s = [], 0.0, 0.0, -mm(16)
    z = -s
    while s < mm(92):
        a = math.radians(lerp_line(LEAN, s * 1000))
        out.append((s, y, z, a))
        y, z, s = y - math.sin(a) * STEP_DOWN, z - math.cos(a) * STEP_DOWN, s + STEP_DOWN
    return out


PATH = _path()


def at(s, d):
    """The point d behind the front edge, s down it, and the lean there."""
    if s <= PATH[0][0]:
        return d, -s, 0.0
    i = min(len(PATH) - 2, int((s - PATH[0][0]) / STEP_DOWN))
    a, b = PATH[i], PATH[i + 1]
    t = (s - a[0]) / STEP_DOWN
    y, z, lean = (p + (q - p) * t for p, q in zip(a[1:], b[1:]))
    return y + d * math.cos(lean), z - d * math.sin(lean), lean


def _ring(s, inset=0.0):
    middle = mm(DEPTH) / 2
    half = []
    for x, d in SECTION:
        k = max(-1.0, min(1.0, (mm(d) - middle) / middle * 1.25))
        y, z, _ = at(s, mm(d) - inset * k)
        half.append((mm(x) - inset, y, z))
    return half + [(-x, y, z) for x, y, z in reversed(half)]


class Magazine:

    def __init__(self, set_name, prefix, collection, part_name, count, foot):
        self.set, self.prefix, self.collection = set_name, prefix, collection
        self.part, self.count, self.foot = part_name, count, foot
        self.body = prefix + part_name
        self.objects = (part_name, "_Fittings", "_Rounds")

    def _body(self, bm):
        stations = [-TOP, -mm(16)] + ([] if self.foot < mm(5) else [mm(s) for s in (-7, 2, 11, 21, 33, 47, 62)]) + [self.foot]
        rings = [_ring(-TOP - mm(0.6), mm(0.8))] + [_ring(s) for s in stations]
        if self.foot < mm(5):  # cut off level, inside the floor plate
            rings[-1] = [(x, y, -mm(3)) for x, y, _ in rings[-1]]
        mesh.loft(bm, rings)
        for s in (1, -1):
            for lip in ([(6.0, 97.0, 0.5), (6.0, 103.6, 2.5), (20.0, 105.4, 1.0), (40.6, 105.4, 0.8), (40.6, 97.0, 0)],):
                side_slab(bm, s, [(mm(y), mm(z), mm(r)) for y, z, r in lip], mm(7.5), mm(9.2), mm(0.5))
        if self.foot > mm(5):
            mesh.slab(bm, [(mm(y), mm(z), mm(r)) for y, z, r in COLLAR], -COLLAR_HALF, COLLAR_HALF, mm(1.0), steps=1)

    def _fittings(self, bm):
        if self.foot > mm(5):
            self._plate(bm)
        else:
            mesh.slab(bm, [(mm(y), mm(z), mm(r)) for y, z, r in FLOOR_20], -COLLAR_HALF, COLLAR_HALF, mm(1.0), steps=2)
        # the follower under the last round, and the spring's plate
        s = -FIRST + PITCH * (self.count - 1) + mm(4.6)
        if s + mm(5) < self.foot:
            rings = []
            for ds, inset in ((0.0, mm(0.8)), (mm(0.8), 0.0), (mm(4.4), 0.0)):
                line = []
                for x, d in ((7.6, 4.0), (7.6, 39.0)):
                    y, z, _ = at(s + ds, mm(d) + (inset if d < 20 else -inset))
                    line.append((mm(x) - inset, y, z))
                rings.append(line + [(-x, y, z) for x, y, z in reversed(line)])
            mesh.loft(bm, rings)

    def _plate(self, bm):
        """The rubber foot, its lip turned up at the front."""
        rings = []
        for s, grow, front, back in ((self.foot - mm(1.0), 0.0, 0.0, 41.8), (self.foot - mm(0.6), 0.9, -0.9, 42.4), (self.foot + mm(4.2), 1.1, -1.4, 42.6),
                                     (self.foot + mm(6.8), 0.4, -0.2, 42.0), (self.foot + mm(7.6), -0.6, 1.6, 41.0)):
            half = []
            for x, d in ((4.4, 0.0), (7.2, 0.9), (9.0, 3.2), (9.7, 6.6), (9.7, 39.0), (8.6, 41.8)):
                t = d / 41.8
                y, z, _ = at(s, mm(front + (back - front) * t))
                half.append((mm(x + grow), y, z))
            rings.append(half + [(-x, y, z) for x, y, z in reversed(half)])
        mesh.loft(bm, rings)

    def _rounds(self, bm):
        for k in range(self.count):
            s = -FIRST + PITCH * k
            side = 1 if k % 2 == 0 else -1
            y, z, lean = at(s, mm(DEPTH - 2.8) - HEAD_IN + mm(1.6))
            base = (side * COLUMN_X, y, z)
            before = set(bm.verts)
            if k < 2:
                round46.build(bm, base, 10 if k == 0 else 6)
            else:
                round46.half(bm, base, side)
            c, n = math.cos(lean), math.sin(lean)
            for v in bm.verts:
                if v not in before:
                    dy, dz = v.co.y - y, v.co.z - z
                    v.co.y, v.co.z = y + dy * c + dz * n, z - dy * n + dz * c

    def place(self, matrix, material, collection=None, prefix=None):
        """Made at the scene's origin and then moved, so that it is the same mesh wherever it goes."""
        prefix, collection = prefix or self.prefix, collection or self.collection
        body = finish(part(prefix + self.part, collection, self._body, material(FINISH)), mm(0.25), segments=1, angle=65.0)
        finish(part(prefix + "_Fittings", collection, self._fittings, material("UMPPolymer"), parent=body), mm(0.3), segments=1, angle=50.0)
        part(prefix + "_Rounds", collection, self._rounds, [material("Brass"), material("Copper")], parent=body)
        body.location = matrix.to_translation()
        return body

    def translucent(self):
        """Give the body its own copy of the set's material, seen through."""
        import bpy
        body = bpy.data.objects[self.body]
        clear = body.data.materials[0].copy()
        clear.name = body.data.materials[0].name + "_Clear"
        bsdf = next(n for n in clear.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        bsdf.inputs["Alpha"].default_value = ALPHA
        clear.surface_render_method = "BLENDED"
        body.data.materials[0] = clear
        return clear


MAG40 = Magazine("MP7Mag40", "MP7MAG40", "Mag_40", "_Mag40", 40, FOOT_40)
MAG20 = Magazine("MP7Mag20", "MP7MAG20", "Mag_20", "_Mag20", 20, FOOT_20)
MAGAZINES = (MAG40, MAG20)

WINDOW = (-mm(24), -mm(84), mm(74), mm(80))  # u0, v0, width, height of the marks on each side
_made = {}


def _outline(d, poly, line=mm(0.45)):
    for a, b in zip(poly, poly[1:] + poly[:1]):
        d.shape(mesh.strip([a, b], line), 0.0, 0.0, 1.0)


def decal(side):
    """The count windows and the maker's lines, on the side `side`: 1 for the left and -1 for the right."""
    if side in _made:
        return _made[side]
    u0, v0, w, h = WINDOW
    if side < 0:
        u0 = -(WINDOW[0] + w)
    d = Decal(FINISH + ("Left" if side > 0 else "Right"), (u0, v0, w, h))

    def spot(s, along):
        y, z, lean = at(mm(s), mm(along))
        return side * y, z, lean
    # a long window at 30 rounds and a round one at 40
    for (s0, s1, along, r) in ((11.0, 24.0, 29.0, 2.6), (46.6, 46.6, 28.6, 2.4)):
        line = []
        for s, a0 in ((s0, 0.0), (s1, 180.0)):
            u, v, lean = spot(s, along)
            for k in range(9):
                a = math.radians(a0 + 22.5 * k)
                line.append((u + mm(r) * math.cos(a), v + mm(r) * math.sin(a)))
        _outline(d, line)
    for text, s, along, size in (("30", 13.6, 17.6, 3.3), ("40", 53.6, 28.6, 3.4), ("Made in Germany", 63.4, 23.2, 2.7), ("4.6x30", 69.0, 22.4, 2.7)):
        u, v, _ = spot(s, along)
        d.text([text], u, v + mm(size) / 2, height=mm(size), spacing=1.12)
    _made[side] = d
    return d


def images():
    return [d.name for d in _made.values()]


def _marks(g, co):
    p, n = markings.xyz(g, co), markings.normal(g)
    out = 0.0
    for s in (1.0, -1.0):
        gate = g.math("MULTIPLY", g.ramp(g.math("MULTIPLY", n["X"], s), 0.8, 0.9), g.attr("marks"))
        out = g.math("ADD", out, markings.project(g, decal(int(s)), g.math("MULTIPLY", p["Y"], s), p["Z"], gate))
    return out


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.5), 0.5)
    cut = _marks(g, co)
    return g.mixc(g.math("MULTIPLY", cut, 0.75), col, (0.006, 0.006, 0.006)), g.mixf(cut, rough, 0.6), g.math("MULTIPLY", m["rub"], 0.6), None


def height(g, co):
    return g.math("MULTIPLY", _marks(g, co), -0.8)
