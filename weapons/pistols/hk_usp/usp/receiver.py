import bmesh
from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, mm
from .shading import name

OUTLINE = (
    (134, 219), (170, 234), (1082, 234), (1092, 255), (1100, 273), (1106, 290), (1108, 300),
    (1104, 316), (1084, 323), (1064, 330), (1044, 338), (1030, 350), (760, 350), (716, 330),
    (712, 311), (448, 311), (400, 302), (392, 297), (146, 297), (134, 286),
)
GUARD = ((401, 300), (450, 308), (472, 410), (480, 430), (500, 438), (680, 436), (700, 422),
         (715, 400), (717, 335), (730, 335), (734, 430), (746, 452), (752, 462), (455, 462),
         (442, 450))
GUARD_HALF = mm(5.0)
GRIP = (
    (726, 330), (1020, 330), (1016, 362), (1010, 380), (1012, 410), (1024, 445),
    (1044, 489), (1064, 541), (1084, 600), (1100, 660), (1108, 700), (1110, 745),
    (1106, 765), (1052, 766), (1048, 732), (822, 732), (818, 700), (812, 640), (790, 570),
    (770, 505), (752, 460), (726, 444),
)
GUARD_OPENING = (
    (448, 311), (712, 311), (717, 335), (715, 400), (700, 422), (680, 436), (500, 438),
    (480, 430), (472, 410),
)
RAIL_GROOVE = (167, 467, 257, 280)
FRONT_STRAP = ((768, 488), (790, 570), (812, 640), (818, 704))
BACK_STRAP = ((1020, 436), (1044, 489), (1064, 541), (1084, 600), (1100, 660), (1106, 700))
GUARD_FRONT = ((403, 318), (438, 440))
RELIEF = ((898, 733), (900, 726), (912, 700), (942, 688), (972, 700), (984, 726), (986, 733))
HAMMER_SLOT = (1030, 1115, 230, 300)


def teeth(bm, line, count, depth, half, outward):
    pts = mesh.resample([P(c, r) for c, r in line], 2 * count + 1)
    for i in range(count):
        a, m, b = pts[2 * i], pts[2 * i + 1], pts[2 * i + 2]
        dy, dz = b[0] - a[0], b[1] - a[1]
        n = (dz, -dy) if outward < 0 else (-dz, dy)
        k = depth / max(1e-9, (n[0] ** 2 + n[1] ** 2) ** 0.5)
        sink = 0.4
        tip = (m[0] + n[0] * k, m[1] + n[1] * k)
        base_a = (a[0] - n[0] * k * sink, a[1] - n[1] * k * sink)
        base_b = (b[0] - n[0] * k * sink, b[1] - n[1] * k * sink)
        mesh.prism(bm, [base_a, tip, base_b], -half, half)


def centre_loop(bm):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=(0.0, 0.0, 0.0), plane_no=(1.0, 0.0, 0.0))


def _upper(bm):
    mesh.slab(bm, [P(c, r) for c, r in OUTLINE], -frame.FRAME_HALF, frame.FRAME_HALF, mm(1.6))
    centre_loop(bm)


def _grip(bm):
    mesh.slab(bm, [P(c, r) for c, r in GRIP], -frame.GRIP_HALF, frame.GRIP_HALF, mm(3.0))
    centre_loop(bm)


def _guard(bm):
    mesh.prism(bm, [P(c, r) for c, r in GUARD], -GUARD_HALF, GUARD_HALF)


def _pins(bm):
    y = Y(frame.MUZZLE_COL)
    mesh.cylinder(bm, (0, y, frame.GUIDE_Z), (0, Y(560), frame.GUIDE_Z), mm(3.2), 16)
    h = frame.FRAME_HALF
    for y, z in (frame.SLIDE_STOP_PIN, frame.CONTROL_PIN):
        mesh.cylinder(bm, (-h - mm(1.2), y, z), (-h + mm(1.5), y, z), mm(2.6), 16)


def _upper_cuts(bm):
    c0, c1, r0, r1 = HAMMER_SLOT
    mesh.box(bm, (-mm(5.0), Y(c0), frame.Z(r1)), (mm(5.0), Y(c1), frame.Z(r0)))
    c0, c1, r0, r1 = RAIL_GROOVE
    groove = [P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)]
    h = frame.FRAME_HALF
    mesh.prism(bm, groove, h - mm(2.0), h + mm(1))
    mesh.prism(bm, groove, -h - mm(1), -h + mm(2.0))


def _grip_cuts(bm):
    relief = [P(c, r) for c, r in RELIEF]
    g = frame.GRIP_HALF
    mesh.prism(bm, relief, g - mm(4.7), g + mm(1))
    mesh.prism(bm, relief, -g - mm(1), -g + mm(4.7))


def _ridges(bm):
    strap = frame.GRIP_HALF - mm(2.8)
    teeth(bm, FRONT_STRAP, 18, mm(0.9), strap, -1)
    teeth(bm, BACK_STRAP, 22, mm(0.9), strap, 1)
    teeth(bm, GUARD_FRONT, 7, mm(0.6), GUARD_HALF - mm(1.0), -1)


def build():
    polymer = name("Frame")
    upper = finish(part("USP_Frame", "Base", _upper, polymer), mm(0.4), cut=_upper_cuts)
    grip = finish(part("USP_Grip", "Base", _grip, polymer), mm(0.6), cut=_grip_cuts)
    guard = finish(part("USP_Guard", "Base", _guard, polymer), mm(1.0))
    pins = finish(part("USP_FramePins", "Base", _pins, name("Steel")), mm(0.2))
    ridges = part("USP_FrameRidges", "Base", _ridges, polymer)
    for p in ridges.data.polygons:
        p.use_smooth = False
    return upper, grip, guard, pins, ridges
