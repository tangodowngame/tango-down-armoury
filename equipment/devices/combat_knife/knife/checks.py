"""Checks on the finished meshes: the knife draws clear of the sheath, the strap opens clear of both, and the glbs read back."""
import json
import math
import struct

from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree

from . import sizes as z


def _tree(obj, move=Matrix()):
    m = move @ obj.matrix_world
    mesh = obj.data
    mesh.calc_loop_triangles()
    return BVHTree.FromPolygons([m @ v.co for v in mesh.vertices], [tuple(t.vertices) for t in mesh.loop_triangles])


def _turn(obj, degrees):
    at = Matrix.Translation(obj.matrix_world.translation)
    return at @ Matrix.Rotation(math.radians(degrees), 4, "Y") @ at.inverted()


def drawing(knife, sheath, halves):
    """halves maps each half of the strap to the way it opens. Returns what touches what."""
    found, body, still = [], _tree(sheath), _tree(knife)
    for step in range(0, 106, 5):
        opened = {o: _tree(o, _turn(o, way * step)) for o, way in halves.items()}
        for o, tree in opened.items():
            for name, other in ((knife.name, still), (sheath.name, body)):
                hits = len(tree.overlap(other))
                if hits:
                    found.append("%s through %s at %d degrees (%d)" % (o.name, name, step, hits))
    for back in range(0, 321, 2):
        tree = _tree(knife, Matrix.Translation((0, -back / 1000, 0)))
        for name, other in ((sheath.name, body), *((o.name, t) for o, t in opened.items())):
            hits = len(tree.overlap(other))
            if hits:
                found.append("%s through %s when drawn %d mm (%d)" % (knife.name, name, back, hits))
    return found


def read_back(path, tris, parents, sockets):
    """Names, what hangs from what, one material, and where the sockets are and point."""
    with open(path, "rb") as handle:
        data = handle.read()
    doc = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
    nodes = doc["nodes"]
    index = {n["name"]: i for i, n in enumerate(nodes)}
    above = {c: n["name"] for n in nodes for c in n.get("children", [])}
    assert {n: above.get(i) for n, i in index.items()} == parents, "%s: %s" % (path, above)
    count = sum(doc["accessors"][p["indices"]]["count"] // 3 for m in doc["meshes"] for p in m["primitives"])
    assert count == tris and len(doc["materials"]) == 1, "%s: %d triangles, %d materials" % (path, count, len(doc["materials"]))
    for name, (spot, up, out) in sockets.items():
        n = nodes[index[name]]
        x, y, zz, w = n.get("rotation", (0, 0, 0, 1))
        m = Matrix.Translation(n.get("translation", (0, 0, 0))) @ Quaternion((w, x, y, zz)).to_matrix().to_4x4()
        assert (m.translation * 1000 - Vector(spot)).length < 0.01, "%s is at %s" % (name, m.translation * 1000)
        for k, way in ((1, up), (2, out)):
            assert (m.col[k].to_3d() - Vector(way)).length < 1e-4, "%s is turned: %s" % (name, m)
    print("combat_knife: %s reads back: %d triangles, %s" % (path.rsplit("/", 1)[-1], count, sorted(index)))
