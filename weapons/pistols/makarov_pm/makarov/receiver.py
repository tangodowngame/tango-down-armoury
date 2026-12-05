import bmesh

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm

UPPER = [(1668, 397), (1673, 410), (1655, 419), (1550, 429), (1440, 446), (1400, 462),
         (1250, 472), (1098, 479), (1000, 484), (950, 492), (910, 510), (885, 540),
         (870, 580), (862, 620),
         (175, 610), (150, 575), (110, 543), (60, 517), (15, 497), (2, 472), (2, 422),
         (8, 402), (37, 397)]
GRIP = [(862, 560), (858, 700), (850, 770), (822, 830), (790, 860), (761, 880), (730, 920),
        (717, 960), (709, 1000), (697, 1080), (685, 1160), (674, 1240), (663, 1320),
        (651, 1400), (639, 1480), (645, 1520), (648, 1546), (150, 1546), (100, 1517), (60, 1480),
        (44, 1400), (47, 1300), (62, 1200), (82, 1100), (119, 1000), (147, 900), (184, 800),
        (217, 700), (225, 640), (220, 560)]
GUARD = [(1424, 452), (1405, 560), (1402, 660), (1390, 740), (1361, 800), (1310, 834),
         (1222, 845), (1000, 846), (905, 842), (866, 822), (848, 795)]
GUARD_W = mm(3.2)


def centre_loop(bm):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=(0.0, 0.0, 0.0), plane_no=(1.0, 0.0, 0.0))


def _receiver(bm):
    mesh.slab(bm, [P(c, r) for c, r in UPPER], -frame.FRAME_HALF, frame.FRAME_HALF, mm(1.2))
    mesh.slab(bm, [P(c, r) for c, r in GRIP], -frame.GRIP_FRAME_HALF, frame.GRIP_FRAME_HALF,
              mm(1.5))
    centre_loop(bm)


def _guard(bm):
    mesh.slab(bm, mesh.strip([P(c, r) for c, r in GUARD], GUARD_W), -frame.GUARD_HALF,
              frame.GUARD_HALF, mm(1.1))


def build():
    r = part("MAK_Frame", "Base", _receiver, "MAK_Blued")
    finish(r, mm(0.5), segments=2)
    g = part("MAK_TriggerGuard", "Base", _guard, "MAK_Blued",
             origin=(0.0,) + P(*frame.GUARD_PIN), parent=r)
    finish(g, mm(0.3), segments=1)
    return r
