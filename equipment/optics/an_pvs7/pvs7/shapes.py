"""Solids in millimetres. Each face keeps its finish and its share of the texture, and hard edges become seams."""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

SHARP = 40.0


def facing(origin, out, up=(0, 0, 1)):
    """A place to build on: local z points `out`, local y as near `up` as it can."""
    z = Vector(out).normalized()
    y = (Vector(up) - z * z.dot(Vector(up))).normalized()
    m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def circle(r, n, z=0.0, turn=0.5):
    return [(r * math.cos(2 * math.pi * (k + turn) / n), r * math.sin(2 * math.pi * (k + turn) / n), z) for k in range(n)]


def rrect(hx, hy, r, n, z=0.0, centre=(0.0, 0.0), across=0):
    """A rounded rectangle, anticlockwise, with `across` more points along its top and bottom."""
    pts = []
    for (sx, sy), start in (((1, 1), 0), ((-1, 1), 1), ((-1, -1), 2), ((1, -1), 3)):
        for k in range(n + 1):
            a = math.pi / 2 * (start + k / n)
            pts.append((centre[0] + sx * (hx - r) + r * math.cos(a), centre[1] + sy * (hy - r) + r * math.sin(a), z))
        if across and start in (0, 2):
            (x0, y0, _), x1 = pts[-1], centre[0] - sx * (hx - r)
            pts += [(x0 + (x1 - x0) * k / (across + 1), y0, z) for k in range(1, across + 1)]
    return pts


class Solid:
    def __init__(self, name, hi):
        self.name, self.hi, self.keys, self.bm = name, hi, [], bmesh.new()
        self.weight = self.bm.faces.layers.float.new("weight")

    def seg(self, n):
        return n * 3 if self.hi else n

    def _finish(self, faces, key, weight, place, soft, plain, split=SHARP):
        """soft rounds the hard edges of the fine mesh; plain breaks them once on the plain one."""
        bm, width = self.bm, soft if self.hi else plain
        bm.normal_update()
        if width:
            edges = [e for e in {e for f in faces for e in f.edges}
                     if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(SHARP)]
            others = set(bm.faces) - set(faces)
            bmesh.ops.bevel(bm, geom=edges, offset=width, offset_type="OFFSET", segments=3 if self.hi else 1, profile=0.5,
                            affect="EDGES", clamp_overlap=True)
            faces = [f for f in bm.faces if f not in others]
        if place is not None:
            bmesh.ops.transform(bm, matrix=place, verts=list({v for f in faces for v in f.verts}))
        bm.normal_update()
        if key not in self.keys:
            self.keys.append(key)
        for f in faces:
            f.smooth, f.material_index, f[self.weight] = True, self.keys.index(key), weight
        for e in {e for f in faces for e in f.edges}:
            angle = e.calc_face_angle(0.0) if len(e.link_faces) == 2 else 0.0
            e.smooth = angle < math.radians(split)
            e.seam = e.seam or angle > math.radians(44.0)
        return faces

    def loft(self, rings, key, caps=(True, True), skip=(), weight=1.0, place=None, soft=0.5, plain=0.0, seam=0, split=SHARP):
        """Skin the rings, which all have the same number of points; `skip` names the sides to leave open."""
        bm, n = self.bm, len(rings[0])
        rows = [[bm.verts.new(p) for p in ring] for ring in rings]
        sides = {}
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                sides[bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))] = i
            bm.edges.get((a[seam], b[seam])).seam = True
        ends = (bm.faces.new(rows[0][::-1]), bm.faces.new(rows[-1]))
        faces = [*sides, *ends]
        volume = 0.0
        for f in faces:
            p = [v.co for v in f.verts]
            volume += sum(p[0].dot(q.cross(r)) for q, r in zip(p[1:], p[2:]))
        if volume < 0:
            bmesh.ops.reverse_faces(bm, faces=faces)
        away = [f for f, i in sides.items() if i in skip] + [f for f, keep in zip(ends, caps) if not keep]
        if away:
            faces = [f for f in faces if f not in away]
            bmesh.ops.delete(bm, geom=away, context="FACES")
        return self._finish(faces, key, weight, place, soft, plain, split)

    def block(self, lo, hi, key, **kw):
        (x0, y0, z0), (x1, y1, z1) = lo, hi
        return self.loft([[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)], key, **kw)

    def lathe(self, profile, n, key, place, weight=1.0, soft=0.4, plain=0.0, wave=None, split=SHARP):
        """profile is (radius, height): up the outside, in over the top, then down the bore. A radius of 0 closes it."""
        bm, rows, faces = self.bm, [], []
        for r, z in profile:
            pts = circle(r, n, z) if r else [(0.0, 0.0, z)]
            if wave and r:
                pts = [(x * k, y * k, z) for k, (x, y, z) in ((wave(i / n, r, z), p) for i, p in enumerate(pts))]
            rows.append([bm.verts.new(p) for p in pts])
        for a, b in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n
                faces.append(bm.faces.new(list(dict.fromkeys((a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)])))))
            if len(a) > 1 and len(b) > 1:
                bm.edges.get((a[0], b[0])).seam = True
        return self._finish(faces, key, weight, place, soft, plain, split)

    def words(self, text, height, key, place, spacing=1.0):
        """Flat lettering, on the fine mesh only."""
        curve = bpy.data.curves.new("words", "FONT")
        curve.body, curve.size, curve.space_character = text, height, spacing
        curve.align_x, curve.align_y = "CENTER", "CENTER"
        holder = bpy.data.objects.new("words", curve)
        bpy.context.scene.collection.objects.link(holder)
        mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(holder)
        bpy.data.curves.remove(curve)
        verts = [self.bm.verts.new((v.co.x, v.co.y, 0.0)) for v in mesh.vertices]
        faces = [self.bm.faces.new([verts[i] for i in p.vertices]) for p in mesh.polygons if len(set(p.vertices)) > 2]
        bpy.data.meshes.remove(mesh)
        for f in faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        return self._finish(faces, key, 1.0, place, 0.0, 0.0)

    def strip(self, w, h, key, place):
        """A painted bar, on the fine mesh only."""
        verts = [self.bm.verts.new((x * w / 2, y * h / 2, 0.0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        return self._finish([self.bm.faces.new(verts)], key, 1.0, place, 0.0, 0.0)

    def screw(self, r, depth, place, n=12, key="screw", weight=1.3):
        self.lathe([(r, -1.0), (r, depth), (0, depth + 0.15 * r)], self.seg(n), key, place, soft=0.35, plain=0.35, weight=weight)
        if self.hi:
            self.strip(r * 1.5, r * 0.34, "dark", place @ Matrix.Translation((0, 0, depth + 0.32 * r)))

    def turned(self, matrix):
        self.bm.transform(matrix)
        return self

    def mesh(self, materials):
        if not self.hi:
            bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
        out = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(out)
        for key in self.keys:
            out.materials.append(materials[key])
        return out
