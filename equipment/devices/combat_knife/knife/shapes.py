"""Rings of points in s, h and t joined into skins, on the battering ram's Solid."""
import math

import bmesh
from mathutils import Matrix, Vector

from bomb.shapes import frame
from ram.shapes import Solid

# from s, h, t to the objective bomb's u, v, w
LIE = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def facing(s, h, t, back=False):
    """A flat place whose z looks out of the sheath's front, or its back."""
    return frame((s, -t, h), (1, 0, 0) if not back else (-1, 0, 0), (0, 0, 1))


class Part(Solid):
    def skin(self, rings, key, first=False, last=False, weight=1.0, sharp=40, lay=True, creases=(), keys=None,
             inward=False):
        """Closed rings with the same number of points. Points that coincide become one, and what they leave flat is dropped.

        creases names the places in the ring whose lines stay hard; keys gives a place its own finish."""
        bm, faces, bands = self.bm, [], {}
        n = len(rings[0])
        made, run = [], [0.0]
        for ring in rings:
            seen, row = {}, []
            for p in ring:
                k = tuple(round(c, 4) for c in p)
                if k not in seen:
                    seen[k] = bm.verts.new(p)
                row.append(seen[k])
            made.append(row)
        if len(set(made[-1])) == 1:
            last = False
        around = [0.0]
        for i in range(n):
            around.append(around[-1] + max(math.dist(r[i], r[(i + 1) % n]) for r in rings))
        for a, b in zip(rings, rings[1:]):
            run.append(run[-1] + sum(math.dist(p, q) for p, q in zip(a, b)) / n)
        for k, (a, b) in enumerate(zip(made, made[1:])):
            for i in range(n):
                j = (i + 1) % n
                corners, spots = [], []
                for v, uv in ((a[i], (i, k)), (a[j], (i + 1, k)), (b[j], (i + 1, k + 1)), (b[i], (i, k + 1))):
                    if v not in corners:
                        corners.append(v)
                        spots.append(uv)
                if len(corners) < 3:
                    continue
                f = bm.faces.new(corners)
                if lay:
                    f[self.laid] = 1
                    for loop, (p, q) in zip(f.loops, spots):
                        loop[self.own].uv = (around[p], run[q])
                bands.setdefault(keys(i, k) if keys else key, []).append(f)
        caps = [list(dict.fromkeys(row)) for row, wanted in ((made[0][::-1], first), (made[-1], last)) if wanted]
        for cap in caps:
            bands.setdefault(key, []).append(bm.faces.new(cap))
        faces = [f for band in bands.values() for f in band]
        out = 0.0
        for k, row in enumerate(made[:-1]):
            middle = sum((v.co for v in row + made[k + 1]), Vector()) / (2 * n)
            for i in range(n):
                for f in set(row[i].link_faces) & set(made[k + 1][i].link_faces):
                    f.normal_update()
                    out += f.normal.dot(f.calc_center_median() - middle) * f.calc_area()
        if (out < 0) != inward:
            bmesh.ops.reverse_faces(bm, faces=faces)
        hard = [(a[i], b[i]) for i in creases for a, b in zip(made, made[1:]) if a[i] != b[i]]
        self._finish(faces, key, weight, LIE, sharp, flip=False)
        for name, band in bands.items():
            slot = self._slot(name)
            for f in band:
                f.material_index = slot
        for a, b in hard:
            e = bm.edges.get((a, b))
            if e:
                e.smooth = False
        return faces

    def drop(self, unseen):
        """Leave out faces by their centre and normal."""
        bmesh.ops.delete(self.bm, geom=[f for f in self.bm.faces if unseen(f.calc_center_median(), f.normal)], context="FACES")

    def weld(self):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[:], dist=2e-6)
        self.bm.normal_update()
        for e in self.bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(50):
                e.smooth = False
        return self
