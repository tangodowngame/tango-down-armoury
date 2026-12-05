import math

import bmesh
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import part

from . import round556, stanag

mm = mesh.mm_

TOP_ARCS = (((-125.0, 125.0), 6), ((-60.0, 60.0), 4))
SHARP = math.radians(40.0)
MERGE = mm(0.15)
WEAR_ZONE = "wearzone"
ZONES = {"lips": 1.0, "floor": 0.8, "lug": 0.6}


class Calibre:

    def __init__(self, cartridge, column_x, radius, depth, lean, top, length, half,
                 lips_length, wall=mm(1.2), lip_over=None, step=math.radians(3.5)):
        self.cartridge = cartridge
        self.column_x = column_x
        self.radius = radius
        self.depth = depth
        self.lean = lean
        self.top = top
        self.length = length
        self.half = half
        self.lips_length = lips_length
        self.wall = wall
        self.lip_over = lip_over
        self.step = step
        self.centre = Vector((-radius * math.cos(lean), radius * math.sin(lean)))
        self.phi0 = math.atan2(-self.centre.y, -self.centre.x)

    def at(self, l):
        if l < 0.0:
            base, n, t = self.at(0.0)
            return base + t * l, n, t
        phi = self.phi0 - l / self.radius
        radial = Vector((math.cos(phi), math.sin(phi)))
        return self.centre + radial * self.radius, -radial, Vector((math.sin(phi), -math.cos(phi)))

    def point(self, l, d, x):
        base, n, _ = self.at(l)
        p = base + n * d
        return (x, p.x, p.y)

    def l_top(self, d):
        _, n, t = self.at(0.0)
        return (self.top - n.y * d) / t.y

    def phi(self, l):
        return self.phi0 - l / self.radius


PROFILE = (-1.0, -0.5, 0.0, 0.5, 1.0)


def _round(s):
    return math.cos(math.pi / 2 * min(1.0, abs(s)))


class Rib:

    def __init__(self, d, l0, l1, width, height, end=None, coarse=False):
        self.d, self.l0, self.l1 = d, l0, l1
        self.width, self.height = width, height
        self.end = end if end is not None else width * 0.8
        self.coarse = coarse

    def d_lines(self):
        profile = (-1.0, 0.0, 1.0) if self.coarse else PROFILE
        return [self.d + k * self.width / 2 for k in profile]

    def l_lines(self):
        e = self.end
        if self.coarse:
            return [self.l0, self.l0 + e, self.l1 - e, self.l1]
        return [self.l0, self.l0 + e * 0.5, self.l0 + e, self.l1 - e, self.l1 - e * 0.5, self.l1]

    def across(self, d):
        return _round((d - self.d) / (self.width / 2))

    def along(self, l):
        if l < self.l0 - 1e-9 or l > self.l1 + 1e-9:
            return 0.0
        f = min(1.0, (l - self.l0) / self.end, (self.l1 - l) / self.end)
        return math.sin(f * math.pi / 2)

    def at(self, d, l):
        return self.height * self.across(d) * self.along(l)


class Turn:

    def __init__(self, l, d0, d1, width, height, end=None):
        self.l, self.d0, self.d1 = l, d0, d1
        self.width, self.height = width, height
        self.end = end if end is not None else width * 0.8

    def d_lines(self):
        e = self.end
        return [self.d0, self.d0 + e * 0.5, self.d0 + e, self.d1]

    def l_lines(self):
        return [self.l + k * self.width / 2 for k in PROFILE]

    def at(self, d, l):
        a = _round((l - self.l) / (self.width / 2))
        if d < self.d0 - 1e-9 or d > self.d1 + 1e-9:
            return 0.0
        f = min(1.0, (d - self.d0) / self.end)
        return self.height * a * math.sin(f * math.pi / 2)


class Bar:

    def __init__(self, l, d0, d1, width, proud):
        self.l, self.d0, self.d1 = l, d0, d1
        self.width, self.proud = width, proud


class Variant:

    def __init__(self, name, ribs=(), turns=(), bars=(), plate=None,
                 spine=(mm(3.2), mm(1.2)), seam=(mm(1.0), mm(1.1)),
                 corners=(mm(3.0), mm(4.0)),
                 rear_lug=(mm(-13.0), mm(-2.0), mm(4.0), mm(6.0)),
                 front_lug=(mm(11.0), mm(4.0), mm(4.5)),
                 floor=(mm(4.0), mm(1.6), mm(1.0), mm(2.5), mm(1.2)),
                 slots=None, witness=None, mark=None):
        self.name = name
        self.ribs, self.turns, self.bars = list(ribs), list(turns), list(bars)
        self.plate = plate
        self.spine, self.seam, self.corners = spine, seam, corners
        self.rear_lug, self.front_lug, self.floor = rear_lug, front_lug, floor
        self.slots = dict(body=0, plate=0, lips=0, rear_lug=0, front_lug=0, floor=0, bars=0)
        self.slots.update(slots or {})
        self.witness, self.mark = witness, mark


class Magazine:

    def __init__(self, calibre, variant):
        self.c = calibre
        self.v = variant

    @property
    def half(self):
        return self.c.half

    def top(self):
        return self.c.top


    def plate_at(self, l):
        if self.v.plate is None:
            return 0.0
        edge, proud = self.v.plate
        return proud if l < edge - MERGE else 0.0

    def height(self, d, l):
        up = self.plate_at(l)
        down = 0.0
        for f in self.v.ribs + self.v.turns:
            h = f.at(d, l)
            up, down = max(up, h), min(down, h)
        return up + down

    def d_lines(self):
        rc, fc = self.v.corners
        lo, hi = rc, self.c.depth - fc
        lines = {round(lo, 6), round(hi, 6)}
        for f in self.v.ribs + self.v.turns:
            lines.update(round(d, 6) for d in f.d_lines() if lo < d < hi)
        return sorted(lines)

    def stations(self):
        end = self.c.length
        n = max(2, math.ceil(end / self.c.radius / self.c.step))
        ls = [end * k / n for k in range(n + 1)]
        for f in self.v.ribs + self.v.turns:
            ls += f.l_lines()
        if self.v.plate is not None:
            edge = self.v.plate[0]
            ls += [edge - MERGE * 2, edge]
        ls = sorted(l for l in ls if 0.0 <= l <= end)
        out = []
        for l in ls:
            if not out or l - out[-1] > MERGE:
                out.append(l)
        out[-1] = end
        return out

    def section(self, l):
        half = self.c.half
        rc, fc = self.v.corners
        sw, sp = self.v.spine
        fw, fp = self.v.seam
        depth = self.c.depth
        wrap = self.plate_at(l)
        side = []
        for k in range(3):
            a = math.radians(-90 + 45 * k)
            side.append((half + wrap - rc + rc * math.cos(a), rc + rc * math.sin(a)))
        lines = self.d_lines()
        side += [(half + self.height(d, l), d) for d in lines[1:-1]]
        for k in range(3):
            a = math.radians(45 * k)
            side.append((half + wrap - fc + fc * math.cos(a), depth - fc + fc * math.sin(a)))
        ring = [(-sw, -sp), (sw, -sp), (sw, 0.0)] + side + [(fw, depth), (fw, depth + fp),
                                                            (-fw, depth + fp), (-fw, depth)]
        ring += [(-x, d) for x, d in reversed(side)] + [(-sw, 0.0)]
        return ring

    def build_body(self, bm):
        zone = bm.faces.layers.float.get(WEAR_ZONE) or bm.faces.layers.float.new(WEAR_ZONE)
        slots = self.v.slots
        before = set(bm.faces)
        with mesh.material(slots["body"]):
            self._loft(bm)
        self._tidy(bm, [f for f in bm.faces if f not in before])
        for name, build in (("bars", self._bars), ("rear_lug", self._rear_lug),
                            ("front_lug", self._front_lug), ("floor", self._floor),
                            ("lips", self._lips)):
            before = set(bm.faces)
            with mesh.material(slots[name]):
                build(bm)
            value = ZONES.get(name.split("_")[-1], ZONES.get(name, 0.0))
            for f in bm.faces:
                if f not in before:
                    f[zone] = value
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > SHARP:
                e.smooth = False

    def _loft(self, bm):
        c = self.c
        ring = self.section(-c.top)
        rings = [[c.point(c.l_top(d), d, x) for x, d in ring]]
        for l in self.stations():
            rings.append([c.point(l, d, x) for x, d in self.section(l)])
        mesh.loft(bm, rings)

    def _tidy(self, bm, faces):
        bm.normal_update()
        verts = {v for f in faces for v in f.verts}
        edges = {e for f in faces for e in f.edges}
        bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.05),
                                 verts=[v for v in bm.verts if v in verts],
                                 edges=[e for e in bm.edges if e in edges],
                                 delimit={"MATERIAL"})
        big = [f for f in bm.faces if len(f.verts) > 4]
        bmesh.ops.triangulate(bm, faces=big, quad_method="BEAUTY", ngon_method="BEAUTY")

    def _box(self, bm, l0, l1, d0, d1, half, chamfer=mm(0.5)):
        k = chamfer
        sec = [(half - k, d0), (half, d0 + k), (half, d1 - k), (half - k, d1),
               (-half + k, d1), (-half, d1 - k), (-half, d0 + k), (-half + k, d0)]
        mesh.loft(bm, [[self.c.point(l, d, x) for x, d in sec] for l in (l0, l1)])

    def _rear_lug(self, bm):
        l0, l1, out, half = self.v.rear_lug
        self._box(bm, l0, l1, -out, mm(2.0), half)

    def _front_lug(self, bm):
        height, out, half = self.v.front_lug
        d = self.c.depth
        l0 = self.c.l_top(d) + mm(0.8)
        self._box(bm, l0, l0 + height, d - mm(2.0), d + out, half)

    def _floor(self, bm):
        up, below, rear, front, proud = self.v.floor
        end = self.c.length
        half = self.c.half + proud
        d0, d1 = -self.v.spine[1] - rear, self.c.depth + front
        k = mm(0.7)

        def ring(inset):
            r = mm(1.5)
            pts = []
            for cx, cd, a0 in ((half - r, d1 - r, 0), (-half + r, d1 - r, 90),
                               (-half + r, d0 + r, 180), (half - r, d0 + r, 270)):
                for s in range(3):
                    a = math.radians(a0 + 45 * s)
                    pts.append((cx + (r - inset) * math.cos(a), cd + (r - inset) * math.sin(a)))
            return pts
        rings = [(end - up, 0.0), (end + below - k, 0.0), (end + below, k)]
        mesh.loft(bm, [[self.c.point(l, d, x) for x, d in ring(i)] for l, i in rings])

    def _bars(self, bm):
        half = self.c.half
        for b in self.v.bars:
            w = b.width
            ds = [b.d0, b.d0 + w * 0.4, b.d1 - w * 0.4, b.d1]
            line = [self.c.point(b.l, d, 0.0)[1:] for d in ds]
            profile = mesh.strip(line, [w * 0.45, w, w, w * 0.45])
            base = half + self.plate_at(b.l)
            for s in (1, -1):
                x0, x1 = sorted((s * (base - mm(1.05)), s * (base + b.proud)))
                mesh.slab(bm, profile, x0, x1, b.proud * 0.6, steps=2)

    def centres(self):
        c = self.c
        r = c.cartridge["diameter"] / 2.0
        top = c.top + mm(r * 0.6)
        stagger = math.sqrt(c.cartridge["diameter"] ** 2 - (2 * c.column_x * 1000) ** 2)
        return [(-c.column_x, top), (c.column_x, top - mm(stagger))]

    def lips_rear(self):
        return self.c.point(self.c.l_top(0.0), 0.0, 0.0)[1] - mm(1.5)

    def _lips(self, bm):
        c = self.c
        r = c.cartridge["diameter"] / 2.0
        z0 = c.top - mm(0.5)
        centre = self.centres()[0][1]
        if c.lip_over is None:
            reach = c.column_x + mm(r + 0.5)
            z1 = centre + mm(1.0)
        else:
            reach = c.column_x + mm(r) - c.lip_over
            dx = reach - c.column_x
            z1 = centre + math.sqrt(mm(r) ** 2 - dx ** 2) + c.wall + mm(0.3)
        w = c.wall
        y0 = self.lips_rear()
        y1 = y0 - c.lips_length
        for s in (1, -1):
            section = [(s * (c.half - w), z0), (s * c.half, z0),
                       (s * c.half, z1), (s * reach, z1), (s * reach, z1 - w),
                       (s * (c.half - w), z1 - w)]
            with mesh.transformed(bm, mesh.SWAP_XY):
                mesh.slab(bm, section, y1, y0, mm(0.3), steps=1)

    def build_rounds(self, bm, case_slot=0, bullet_slot=1):
        c = self.c.cartridge
        y = self.lips_rear() - mm(0.5)
        for (x, z), (arc, sides) in zip(self.centres(), TOP_ARCS):
            round556.build(bm, (x, y, z), (0, -1, 0), (0, 0, 1), case_slot, bullet_slot,
                           sides=sides, arc=arc, end=c["length"], case=c["case"],
                           bullet=c["bullet"])

    def place(self, matrix, body_mats, case_mat, bullet_mat, collection, prefix):
        mats = [body_mats] if isinstance(body_mats, str) else list(body_mats)
        body = part(prefix + "_Mag30", collection, stanag.built(self.build_body, matrix), mats)
        wn = body.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        wn.mode, wn.weight, wn.keep_sharp = "FACE_AREA", 50, True
        part(prefix + "_Rounds", collection, stanag.built(self.build_rounds, matrix),
             [case_mat, bullet_mat], parent=body)
        stanag.move(body, matrix)
        return body
