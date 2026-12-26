from mathutils import Vector
from mathutils.bvhtree import BVHTree

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import round556, stanag

mm = mesh.mm_

COLLECTION = "Mag_STANAG_Window"
SPAN = (mm(-50.0), mm(-104.0))
ACROSS = (0.28, 0.58)
FLOOR_X = mm(6.0)
HALF = mm(12.9)
BASE_U = 0.97
SHOWN = (14.0, 48.0)
SIDES = 6


def _tree(verts, polys):
    return BVHTree.FromPolygons([Vector(v) for v in verts], polys)


def _edges(tree, z):
    f = tree.ray_cast(Vector((0.0, -0.3, z)), Vector((0, 1, 0)))
    r = tree.ray_cast(Vector((0.0, 0.3, z)), Vector((0, -1, 0)))
    return f[0], r[0]


def _windows(tree):
    def build(bm):
        n = 6
        zs = [SPAN[0] + (SPAN[1] - SPAN[0]) * k / n for k in range(n + 1)]
        outline = []
        for u, order in ((ACROSS[0], zs), (ACROSS[1], list(reversed(zs)))):
            for z in order:
                f, r = _edges(tree, z)
                p = f.lerp(r, u)
                outline.append((p.y, p.z))
        slot = mesh.fillet(outline, mm(2.5), segs=1)
        for x0, x1 in ((FLOOR_X, HALF + mm(3)), (-HALF - mm(3), -FLOOR_X)):
            mesh.prism(bm, slot, x0, x1)
    return build


def _rounds(tree):
    def build(bm):
        stanag.top_rounds(0, 1)(bm)
        k = 2
        while True:
            x, z = stanag.stack(k)
            k += 1
            if z > SPAN[0] - mm(2.0):
                continue
            if z < SPAN[1] - mm(4.0):
                break
            f, r = _edges(tree, z)
            if f is None or r is None:
                continue
            base = f.lerp(r, BASE_U)
            round556.build(bm, (x, base.y, base.z), f - base, (1, 0, 0), 0, 1, sides=SIDES,
                           start=SHOWN[0], end=SHOWN[1])
    return build


def place(matrix, body_mat, follower_mat, brass_mat, copper_mat, collection=COLLECTION,
          prefix="STANAGW"):
    groups = stanag.load()
    tree = _tree(*groups["Body"])
    body = part(prefix + "_Mag30", collection, lambda bm: None, body_mat)
    stanag._swap(body, stanag._mesh(prefix + "_Mag30", *groups["Body"], matrix))
    finish(body, mm(0.3), segments=1, angle=50, cut=stanag.built(_windows(tree), matrix))
    # With self-intersection on, the cut splits the slots' walls further and returns the pieces in
    # an order that varies from run to run, so the saved UVs fit only some builds.
    body.modifiers["Cut"].use_self = False
    body.modifiers.remove(body.modifiers["Bevel"])
    f = part(prefix + "_Follower", collection, lambda bm: None, follower_mat, parent=body)
    stanag._swap(f, stanag._mesh(prefix + "_Follower", *groups["Follower"], matrix))
    stanag.follower(f, matrix)
    rounds = part(prefix + "_Rounds", collection, stanag.built(_rounds(tree), matrix),
                  [brass_mat, copper_mat], parent=body)
    rounds.data.polygons.foreach_set("use_smooth", [True] * len(rounds.data.polygons))
    stanag.move(body, matrix)
    return body
