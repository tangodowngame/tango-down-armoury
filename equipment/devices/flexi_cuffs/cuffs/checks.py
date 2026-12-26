"""Checks on the finished files: nothing passes through anything else, no face looks inwards, and the glbs read back."""
import json
import math
import struct

import bmesh
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from . import sizes as z


def _tree(bm):
    fine = bm.copy()
    bmesh.ops.triangulate(fine, faces=fine.faces[:])
    fine.normal_update()
    tree = BVHTree.FromBMesh(fine)
    faces = [([v.co.copy() for v in f.verts], f.calc_center_median()) for f in fine.faces]
    fine.free()
    return tree, faces


def inside_out(pieces):
    """Names of the pieces that hold a closed part with its faces turned inwards."""
    wrong = []
    for name, bm in pieces.items():
        todo = set(bm.verts)
        while todo:
            part, edge = set(), [todo.pop()]
            while edge:
                v = edge.pop()
                part.add(v)
                fresh = {e.other_vert(v) for e in v.link_edges} & todo
                todo -= fresh
                edge += fresh
            faces = {f for v in part for f in v.link_faces}
            open_edges = [e for f in faces for e in f.edges if len(e.link_faces) != 2]
            size = 0.0
            for f in faces:
                a, *rest = [v.co for v in f.verts]
                size += sum(a.dot(b.cross(c)) for b, c in zip(rest, rest[1:]))
            if open_edges or size <= 0:
                wrong.append(name)
    return wrong


def crossings(pieces, lines):
    """Faces that pass through one another: strap with strap, block and band, and each strap with itself."""
    trees = {name: _tree(bm) for name, bm in pieces.items()}
    names, found = list(pieces), []

    def far_from_root(name, point):
        line = lines[name]
        return float(line.s[int(np.linalg.norm(line.world - np.array(point), axis=1).argmin())])

    for i, a in enumerate(names):
        for b in names[i + 1:]:
            hits = trees[a][0].overlap(trees[b][0])
            if b == "block" and a in lines:     # the root is moulded into the block
                hits = [h for h in hits if far_from_root(a, trees[a][1][h[0]][1]) > 6]
            if hits:
                found.append("%s through %s (%d)" % (a, b, len(hits)))
        if a in lines:
            tree, faces = trees[a]
            hits = [(p, q) for p, q in tree.overlap(tree) if p < q
                    and abs(far_from_root(a, faces[p][1]) - far_from_root(a, faces[q][1])) > 0.1
                    and not any((u - v).length < 1e-4 for u in faces[p][0] for v in faces[q][0])]
            if hits:
                found.append("%s through itself (%d)" % (a, len(hits)))
    return found


def gap(pieces, a, b):
    """The least room between two pieces, in millimetres."""
    one, two = _tree(pieces[a]), _tree(pieces[b])
    return min(tree.find_nearest(p)[3] for tree, other in ((one[0], two[1]), (two[0], one[1])) for tri, c in other for p in (*tri, c))


def read_back(path, form, tris, sockets):
    with open(path, "rb") as handle:
        data = handle.read()
    doc = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
    nodes = {n["name"]: n for n in doc["nodes"]}
    assert set(nodes) == {form, *sockets}, "%s holds %s" % (path, sorted(nodes))
    count = sum(doc["accessors"][p["indices"]]["count"] // 3 for m in doc["meshes"] for p in m["primitives"])
    assert count == tris and len(doc["materials"]) == 1 and len(doc["meshes"][0]["primitives"]) == 1, "%s: %d triangles" % (path, count)
    assert not doc["materials"][0].get("doubleSided"), "the material is double-sided"
    children = {doc["nodes"][i]["name"] for i in nodes[form].get("children", [])}
    assert children == set(sockets), "%s has %s" % (form, children)
    for name, (spot, across, up) in sockets.items():
        n = nodes[name]
        x, y, zz, w = n.get("rotation", (0, 0, 0, 1))
        m = Matrix.Translation(n.get("translation", (0, 0, 0))) @ Quaternion((w, x, y, zz)).to_matrix().to_4x4()
        assert (m.translation * 1000 - Vector(spot)).length < 0.01, "%s is at %s" % (name, m.translation * 1000)
        assert (m.col[0].to_3d() - Vector(across)).length < 1e-4 and (m.col[1].to_3d() - Vector(up)).length < 1e-4, "%s is turned" % name
    print("flexi_cuffs: %s reads back: %d triangles, %s" % (path.rsplit("/", 1)[-1], count, sorted(sockets)))
