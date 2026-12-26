"""Solids for the prop, in millimetres: u to the player's right, v away from the player, w up.

The player stands on the +X side of the finished model, so u is Blender +Y and v is Blender -X.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

MM = 0.001
TO_WORLD = Matrix(((0, -MM, 0, 0), (MM, 0, 0, 0), (0, 0, MM, 0), (0, 0, 0, 1)))


def world(u, v, w):
    return TO_WORLD @ Vector((u, v, w))


def frame(origin, across, up):
    """A flat place to build on: local x runs across, y up it and z out of it."""
    a, b = Vector(across).normalized(), Vector(up).normalized()
    m = Matrix((a, b, a.cross(b))).transposed().to_4x4()
    m.translation = Vector(origin)
    return m


def rrect(half_x, half_y, radius, steps, z=0.0):
    pts = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
        for k in range(steps + 1):
            a = math.pi / 2 * (start + k / steps)
            pts.append((sx * (half_x - radius) + radius * math.cos(a),
                        sy * (half_y - radius) + radius * math.sin(a), z))
    return pts


def inset(outline, by):
    """An anticlockwise outline moved inwards by the same distance on every side."""
    out, n = [], len(outline)
    for i in range(n):
        a, b, c = (Vector(outline[j % n]) for j in (i - 1, i, i + 1))
        d, e = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-d.y, d.x)), Vector((-e.y, e.x))
        out.append(tuple(b + (n1 + n2) * (by / (1.0 + n1.dot(n2)))))
    return out


def curve(points, step):
    """A Catmull-Rom curve through the points, resampled at an even step."""
    pts = [Vector(p) for p in points]
    pts = [2 * pts[0] - pts[1]] + pts + [2 * pts[-1] - pts[-2]]
    fine = []
    for a, b, c, d in zip(pts, pts[1:], pts[2:], pts[3:]):
        for k in range(24):
            t = k / 24
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                               + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(pts[-2])
    lengths = [0.0]
    for a, b in zip(fine, fine[1:]):
        lengths.append(lengths[-1] + (b - a).length)
    count = max(2, round(lengths[-1] / step))
    out, i = [], 0
    for k in range(count + 1):
        want = lengths[-1] * k / count
        while i < len(fine) - 2 and lengths[i + 1] < want:
            i += 1
        out.append(fine[i].lerp(fine[i + 1], (want - lengths[i]) / (lengths[i + 1] - lengths[i])))
    return out


class Shape:
    """One mesh in the making. Faces carry their material, their share of the texture and,
    for tubes, a layout of their own."""

    def __init__(self, name):
        self.name, self.keys, self.bm = name, [], bmesh.new()
        self.weight = self.bm.faces.layers.float.new("weight")
        self.laid = self.bm.faces.layers.int.new("laid")
        self.own = self.bm.loops.layers.uv.new("own")

    def _slot(self, key):
        if key not in self.keys:
            self.keys.append(key)
        return self.keys.index(key)

    def _finish(self, faces, key, weight, place, sharp, flip=None):
        bm = self.bm
        faces = [f for f in faces if f.is_valid]
        verts = {v for f in faces for v in f.verts}
        if flip is None:
            bmesh.ops.recalc_face_normals(bm, faces=faces)
        elif flip:
            bmesh.ops.reverse_faces(bm, faces=faces)
        bmesh.ops.transform(bm, matrix=TO_WORLD @ (place or Matrix()), verts=list(verts))
        bm.normal_update()
        for f in faces:
            f.smooth = True
            f[self.weight] = weight
            f.material_index = self._slot(key)
        for e in {e for f in faces for e in f.edges}:
            e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(sharp)
        return faces

    def share(self, weight, wanted):
        """Give the faces that look the wanted way another share of the texture."""
        for f in self.bm.faces:
            if wanted(f.normal):
                f[self.weight] = weight

    def loft(self, rings, key, first=True, last=True, weight=1.0, place=None, sharp=40, skip=()):
        bm = self.bm
        made = [[bm.verts.new(p) for p in ring] for ring in rings]
        faces, n = [], len(rings[0])
        for a, b in zip(made, made[1:]):
            faces += [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)
                      if i not in skip]
        if first:
            faces.append(bm.faces.new(made[0][::-1]))
        if last:
            faces.append(bm.faces.new(made[-1]))
        # rings run anticlockwise and climb, or turn inwards at the top, so the faces already look out
        return self._finish(faces, key, weight, place, sharp, flip=False)

    def box(self, lo, hi, key, chamfer=0.0, drop=(), weight=1.0, place=None):
        """drop names sides to leave out, such as "-z"."""
        bm, size = self.bm, Vector(hi) - Vector(lo)
        verts = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((Vector(lo) + Vector(hi)) / 2)
                                      @ Matrix.Diagonal((*size, 1.0)))["verts"]
        faces = list({f for v in verts for f in v.link_faces})
        bm.normal_update()
        away = [f for f in faces for side in drop
                if f.normal["xyz".index(side[1])] * (1 if side[0] == "+" else -1) > 0.9]
        if chamfer:
            edges = list({e for f in faces for e in f.edges if not any(g in away for g in e.link_faces)})
            before = set(bm.faces) - set(faces)
            bmesh.ops.bevel(bm, geom=edges, offset=chamfer, offset_type="OFFSET", segments=1, profile=0.5,
                            affect="EDGES")
            faces = [f for f in bm.faces if f not in before]
            bm.normal_update()
            away = [f for f in faces for side in drop
                    if f.normal["xyz".index(side[1])] * (1 if side[0] == "+" else -1) > 0.99]
        bmesh.ops.delete(bm, geom=away, context="FACES")
        return self._finish(faces, key, weight, place, 40, flip=False)

    def lathe(self, profile, sides, key, place, weight=1.0, cap=False, sharp=50):
        """profile is (radius, z) from the foot up; a radius of 0 closes it to a point."""
        bm, rings, faces = self.bm, [], []
        for r, z in profile:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides), z))
                          for k in range(sides if r else 1)])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                quad = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]
                faces.append(bm.faces.new(list(dict.fromkeys(quad))))
        if cap:
            faces.append(bm.faces.new(rings[-1]))
        return self._finish(faces, key, weight, place, sharp, flip=False)

    def tube(self, path, radius, sides, key, weight=1.0, ends=(False, False), place=None, flat=1.0):
        """A round bar along the path with its texture laid out as one straight strip."""
        bm, faces = self.bm, []
        path = [Vector(p) for p in path]
        along = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
        side = along[0].cross(Vector((0, 0, 1)))
        side = (side if side.length > 0.1 else along[0].cross(Vector((0, 1, 0)))).normalized()
        rings, run = [], [0.0]
        for i, (p, t) in enumerate(zip(path, along)):
            side = (side - t * side.dot(t)).normalized()
            up = t.cross(side)
            rings.append([bm.verts.new(p + radius * (math.cos(a) * side * flat + math.sin(a) * up))
                          for a in (2 * math.pi * k / sides for k in range(sides))])
            if i:
                run.append(run[-1] + (p - path[i - 1]).length)
        around = 2 * math.pi * radius / sides
        for i, (a, b) in enumerate(zip(rings, rings[1:])):
            for k in range(sides):
                j = (k + 1) % sides
                f = bm.faces.new((a[k], a[j], b[j], b[k]))
                for loop, uv in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))):
                    loop[self.own].uv = (uv[0] * around, run[uv[1]])
                f[self.laid] = 1
                faces.append(f)
        if ends[0]:
            faces.append(bm.faces.new(rings[0][::-1]))
        if ends[1]:
            faces.append(bm.faces.new(rings[-1]))
        return self._finish(faces, key, weight, place, 50, flip=False)

    def sheet(self, outline, holes, key, weight=1.0, place=None):
        """A flat face, looking along local +z, with holes through it."""
        bm, edges = self.bm, []
        for loop in [outline, *holes]:
            verts = [bm.verts.new(p) for p in loop]
            edges += [bm.edges.new((a, b)) for a, b in zip(verts, verts[1:] + verts[:1])]
        made = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)["geom"]
        faces = [g for g in made if isinstance(g, bmesh.types.BMFace)]
        for f in faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        return self._finish(faces, key, weight, place, 40, flip=False)

    def text(self, words, height, key, place):
        """Flat lettering 0.35 mm proud; only the high source carries it."""
        curve_data = bpy.data.curves.new("words", "FONT")
        curve_data.body, curve_data.size = words, height
        curve_data.align_x, curve_data.align_y = "CENTER", "CENTER"
        holder = bpy.data.objects.new("words", curve_data)
        bpy.context.scene.collection.objects.link(holder)
        mesh = bpy.data.meshes.new_from_object(holder.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(holder)
        bpy.data.curves.remove(curve_data)
        verts = [self.bm.verts.new((v.co.x, v.co.y, 0.35)) for v in mesh.vertices]
        faces = []
        for poly in mesh.polygons:
            try:
                faces.append(self.bm.faces.new([verts[i] for i in poly.vertices]))
            except ValueError:
                pass
        bpy.data.meshes.remove(mesh)
        for f in faces:
            f.normal_update()
            if f.normal.z < 0:
                f.normal_flip()
        return self._finish(faces, key, 1.0, place, 40, flip=False)

    def mesh(self, materials, tidy=False):
        if tidy:
            bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
        out = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(out)
        for key in self.keys:
            out.materials.append(materials[key])
        return out
