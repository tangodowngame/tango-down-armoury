import math

from mathutils import Matrix, Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

mm = mesh.mm_

COLLECTION = "Mag_Steel20"
HALF = mm(13.0)
WALL = mm(0.9)
BODY = [(0.0, 14.0), (-81.8, 14.0), (-81.8, -95.0), (-2.6, -109.5), (0.0, -40.0)]
PLATE = [(1.5, -104.0), (-83.3, -89.0), (-83.3, -98.2), (-2.8, -112.8), (1.5, -112.8)]
LIP_TOP, LIP_IN, LIP_FROM, LIP_TO = 22.0, 9.5, -2.0, -62.0
RIBS = (-28.0, -55.0)
RIB_W, RIB_PROUD = 4.0, 1.2
COLUMN_X = 5.2
ROUND_HEAD_Y = -2.0
TOP_Z = LIP_TOP - 5.97
NEXT_DROP = 5.97
ROUND = [(0.0, 0.0), (0.0, 5.97), (1.4, 5.97), (1.4, 5.2), (3.0, 5.2), (3.6, 5.85),
         (39.6, 5.65), (43.0, 4.38), (51.18, 4.38), (51.18, 3.91), (58.0, 3.91),
         (66.0, 2.6), (70.0, 1.0), (71.1, 0.0)]
CASE_END = 51.18
FOLLOWER_LOADED_Z, FOLLOWER_EMPTY_Z = -88.0, 10.0


def _body(matrix):
    def build(bm):
        with mesh.transformed(bm, matrix):
            mesh.slab(bm, [(mm(y), mm(z), mm(1.0)) for y, z in BODY], -HALF, HALF, mm(1.0))
            mesh.slab(bm, [(mm(y), mm(z), mm(1.0)) for y, z in PLATE], -HALF - mm(1.5),
                      HALF + mm(1.5), mm(1.0))
            for y in RIBS:
                for side in (-1, 1):
                    x0, x1 = sorted((side * (HALF - mm(0.5)), side * (HALF + mm(RIB_PROUD))))
                    mesh.slab(bm, [(mm(y + RIB_W / 2), mm(13.0), mm(1.5)),
                                   (mm(y - RIB_W / 2), mm(13.0), mm(1.5)),
                                   (mm(y - RIB_W / 2), mm(-86.0), mm(1.5)),
                                   (mm(y + RIB_W / 2), mm(-86.0), mm(1.5))], x0, x1, mm(0.3))
            for side in (-1, 1):
                sec = [(side * mm(13.0), mm(14.0)), (side * mm(13.0 - 0.9), mm(14.0)),
                       (side * mm(13.0 - 0.9), mm(LIP_TOP - 3.0)),
                       (side * mm(LIP_IN), mm(LIP_TOP - 1.2)),
                       (side * mm(LIP_IN), mm(LIP_TOP)),
                       (side * mm(13.0), mm(LIP_TOP - 1.0))]
                if side < 0:
                    sec = sec[::-1]
                mesh.extrude_y(bm, sec, mm(LIP_FROM), mm(LIP_TO))
    return build


def _round(bm, x, z, case):
    if case:
        prof = [(t, r) for t, r in ROUND if t <= CASE_END and r != 3.91] + [(CASE_END, 0.0)]
    else:
        prof = [(CASE_END - 2.0, 0.0), (CASE_END - 2.0, 3.3), (CASE_END, 3.3),
                (CASE_END, 3.91)] + [(t, r) for t, r in ROUND if t > CASE_END]
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in prof], (mm(x), mm(ROUND_HEAD_Y), mm(z)),
               (0, -1, 0), 14)


def _rounds(matrix):
    def build(bm):
        with mesh.transformed(bm, matrix):
            for slot, case in ((0, True), (1, False)):
                with mesh.material(slot):
                    _round(bm, -COLUMN_X, TOP_Z, case)
                    _round(bm, COLUMN_X, TOP_Z - NEXT_DROP, case)
    return build


def _follower(matrix):
    def build(bm):
        with mesh.transformed(bm, matrix):
            mesh.slab(bm, [(mm(-4.0), mm(FOLLOWER_LOADED_Z + 6.0), mm(2.0)),
                           (mm(-78.0), mm(FOLLOWER_LOADED_Z + 8.0), mm(2.0)),
                           (mm(-78.0), mm(FOLLOWER_LOADED_Z), mm(2.0)),
                           (mm(-4.0), mm(FOLLOWER_LOADED_Z - 2.0), mm(2.0))],
                      -HALF + WALL + mm(0.3), HALF - WALL - mm(0.3), mm(0.8))
    return build


def well_matrix(catch, tilt_deg=0.0):
    return Matrix.Translation(Vector(catch)) @ Matrix.Rotation(-math.radians(tilt_deg), 4, "X")


def place(matrix, body_mat, follower_mat, brass_mat, copper_mat, collection=COLLECTION,
          prefix="FAL20"):
    turn = matrix.to_3x3().to_4x4()
    body = finish(part(prefix + "_Mag20", collection, _body(turn), body_mat), mm(0.4))
    f = finish(part(prefix + "_Follower", collection, _follower(turn), follower_mat,
                    parent=body), mm(0.3))
    f["offset_loaded"] = 0.0
    f["offset_empty"] = mm(FOLLOWER_EMPTY_Z - FOLLOWER_LOADED_Z)
    finish(part(prefix + "_Rounds", collection, _rounds(turn), [brass_mat, copper_mat],
                parent=body), mm(0.2))
    body.location = body.location + matrix.to_translation()
    return body
