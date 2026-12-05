import math

from mathutils import Matrix, Vector
from weapon_kit import mesh
from weapon_kit.scene import finish, part

mm = mesh.mm_

COLLECTION = "Mag_50"
LENGTH = mm(265.7)
HEIGHT = mm(21.9)
HALF = mm(23.0)
REAR = mm(1.4)
TOP = mm(11.0)
FRONT = REAR - LENGTH
MID_Z = TOP - HEIGHT / 2
HEAD_R = mm(21.0)
HEAD_T = mm(6.0)
HEAD_PROUD = mm(1.2)
ROUND = ((0.0, 0.0), (0.0, 3.95), (22.0, 3.95), (24.3, 3.25), (28.8, 3.25), (28.8, 2.85),
         (34.0, 2.6), (38.5, 1.2), (40.5, 0.0))
CASE_END = 28.8
PER_COLUMN = 25
PITCH = mm(8.4)
COLUMN_DZ = mm(4.4)
FIRST_Y = REAR - mm(2.0) - 2 * HEAD_R


def _body(bm):
    side = [(FRONT, TOP - HEIGHT), (REAR, TOP - HEIGHT), (REAR, TOP), (FRONT, TOP)]
    mesh.slab(bm, side, -HALF, HALF, mm(3.0))
    cy = REAR - mm(23.0)
    mesh.cylinder(bm, (0, cy, TOP - HEAD_T), (0, cy, TOP + HEAD_PROUD), HEAD_R, 40)


def round_positions():
    x0 = -mm(ROUND[-1][0]) / 2
    out = []
    for k in range(PER_COLUMN):
        for column, dz in ((0, COLUMN_DZ), (1, -COLUMN_DZ)):
            y = FIRST_Y - k * PITCH - column * PITCH / 2
            out.append((x0, y, MID_Z + dz))
    return out


def _rounds(bm, segs=6):
    case = [(t, r) for t, r in ROUND if t <= CASE_END and not (t == CASE_END and r < 3.0)]
    bullet = [(t, r) for t, r in ROUND if t >= CASE_END and not (t == CASE_END and r > 3.0)]
    for x, y, z in round_positions():
        with mesh.material(0):
            mesh.lathe(bm, [(mm(t), mm(r)) for t, r in case], (x, y, z), (1, 0, 0), segs)
        with mesh.material(1):
            mesh.lathe(bm, [(mm(t - CASE_END), mm(r)) for t, r in bullet],
                       (x + mm(CASE_END), y, z), (1, 0, 0), segs)


ALPHA = 0.74


def translucent(body):
    shared = body.data.materials[0]
    smoke = shared.copy()
    smoke.name = shared.name + "_Smoke"
    bsdf = next(n for n in smoke.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Alpha"].default_value = ALPHA
    smoke.surface_render_method = "BLENDED"
    body.data.materials[0] = smoke
    return smoke


def well_matrix(catch, tilt_deg=0.0):
    return Matrix.Translation(Vector(catch)) @ Matrix.Rotation(-math.radians(tilt_deg), 4, "X")


def _placed(build, matrix):
    def placed(bm):
        before = set(bm.verts)
        build(bm)
        for v in bm.verts:
            if v not in before:
                v.co = matrix @ v.co
    return placed


def place(matrix, body_mat, brass_mat, copper_mat, collection=COLLECTION, prefix="P90MAG"):
    origin = tuple(matrix @ Vector((0, 0, 0)))
    body = finish(part(prefix + "_Mag50", collection, _placed(_body, matrix), body_mat,
                       origin=origin), mm(0.4))
    rounds = part(prefix + "_Rounds", collection, _placed(_rounds, matrix),
                  [brass_mat, copper_mat], origin=origin, parent=body)
    return body, rounds
