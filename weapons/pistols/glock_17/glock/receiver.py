import bmesh
from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm
from .shading import name

OUTLINE = (
    (44, 184), (925, 184), (960, 215), (880, 350), (760, 350), (748, 338), (730, 322),
    (700, 310), (673, 306), (556, 293), (530, 306), (518, 318), (478, 318), (464, 310),
    (452, 296), (444, 291), (392, 289), (380, 286), (281, 286), (218, 283), (208, 280),
    (202, 275), (196, 281), (115, 279), (78, 275), (70, 271), (58, 258), (51, 245),
    (46, 231), (44, 207),
)
TANG = (
    (936, 184), (1173, 184), (1180, 205), (1182, 225), (1172, 241), (1143, 246),
    (1121, 254), (1099, 273), (1087, 292), (1082, 308), (1080, 322), (1077, 340),
    (836, 340), (868, 300), (900, 262), (922, 222),
)
GUARD = (
    (474, 310), (470, 331), (469, 397), (464, 423), (455, 446), (456, 454), (460, 458),
    (467, 459), (586, 465), (701, 468), (725, 461), (755, 447), (770, 446), (784, 440),
    (792, 400), (772, 372), (758, 388), (744, 403), (730, 419), (710, 431),
    (676, 436), (565, 433), (546, 431), (537, 428), (527, 421), (521, 414), (512, 397),
    (510, 339), (514, 326), (520, 310),
)
GRIP = (
    (760, 340), (1078, 326), (1082, 349), (1092, 384), (1101, 406), (1114, 447),
    (1130, 488), (1147, 523), (1166, 557), (1187, 592), (1207, 627), (1224, 655),
    (1239, 693), (1251, 726), (1257, 771), (1257, 785), (1250, 798), (1236, 812),
    (1214, 826), (1180, 832), (952, 830), (933, 822), (921, 808), (916, 790), (916, 772),
    (912, 752), (905, 734), (895, 710), (884, 690), (870, 676), (861, 664), (861, 648),
    (863, 630), (858, 610), (850, 594), (842, 583), (830, 572), (822, 560), (822, 546),
    (822, 517), (815, 497), (805, 474), (790, 452), (773, 445), (760, 420), (753, 380),
)
GRIP_ROUND = mm(4.5)
RAIL_GROOVE = (50, 372, 201, 216)
RAIL_DEPTH = mm(1.6)
LOCK_RECESS = ((524, 192), (604, 192), (612, 205), (606, 240), (590, 262), (552, 268),
               (532, 255), (522, 220))
LOCK_DEPTH = mm(1.5)


def centre_loop(bm):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=(0.0, 0.0, 0.0), plane_no=(1.0, 0.0, 0.0))


def caps(bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4],
                          quad_method="BEAUTY", ngon_method="BEAUTY")


def _upper(bm):
    mesh.slab(bm, [P(c, r) for c, r in OUTLINE], -frame.FRAME_HALF, frame.FRAME_HALF, mm(1.4))
    centre_loop(bm)
    caps(bm)


def _tang(bm):
    mesh.slab(bm, [P(c, r) for c, r in TANG], -frame.TANG_HALF, frame.TANG_HALF, mm(2.0))
    caps(bm)


def _grip(bm):
    mesh.slab(bm, [P(c, r) for c, r in GRIP], -frame.GRIP_HALF, frame.GRIP_HALF, GRIP_ROUND,
              steps=3)
    centre_loop(bm)
    caps(bm)


def _guard(bm):
    mesh.prism(bm, [P(c, r) for c, r in GUARD], -frame.GUARD_HALF, frame.GUARD_HALF)


def _both_sides(bm, outline, half, depth):
    pts = [P(c, r) for c, r in outline]
    mesh.prism(bm, pts, half - depth, half + mm(1))
    mesh.prism(bm, pts, -half - mm(1), -half + depth)


def _upper_cuts(bm):
    c0, c1, r0, r1 = RAIL_GROOVE
    _both_sides(bm, ((c0, r0), (c1, r0), (c1, r1), (c0, r1)), frame.FRAME_HALF, RAIL_DEPTH)
    _both_sides(bm, LOCK_RECESS, frame.FRAME_HALF, LOCK_DEPTH)


def build():
    polymer = name("Frame")
    upper = finish(part("G17_Frame", "Base", _upper, polymer), mm(0.4), angle=50,
                   cut=_upper_cuts)
    grip = finish(part("G17_Grip", "Base", _grip, polymer), mm(0.6), angle=50)
    tang = finish(part("G17_Tang", "Base", _tang, polymer), mm(0.5), angle=50)
    guard = finish(part("G17_Guard", "Base", _guard, polymer), mm(1.2))
    return upper, tang, grip, guard
