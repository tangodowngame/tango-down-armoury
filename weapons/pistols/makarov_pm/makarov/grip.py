import math

import bmesh
import bpy

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .union import union
from .frame import P, mm

OUTLINE = [(175, 598), (250, 594), (330, 575), (400, 522), (470, 502), (560, 498), (650, 508),
           (720, 535), (765, 585), (780, 650), (775, 720), (745, 800), (700, 880), (665, 980),
           (640, 1100), (620, 1200), (605, 1300), (590, 1400), (578, 1480), (565, 1526),
           (500, 1530), (150, 1530), (100, 1526), (63, 1520), (25, 1482), (7, 1400),
           (10, 1300), (25, 1200), (45, 1100), (82, 1000), (110, 900), (147, 800), (180, 700),
           (188, 660), (185, 620)]
EDGE_R = mm(4.0)
SCREW = (230, 1060)
STAR = (330, 1150)
RING_R, STAR_R, STAR_INNER = mm(7.6), mm(5.6), mm(2.3)
RING_PROUD, STAR_PROUD = mm(0.5), mm(0.5)
PANEL_HALF = frame.GRIP_HALF - RING_PROUD - STAR_PROUD


def _star(bm, side):
    y, z = P(*STAR)
    x = side * PANEL_HALF
    mesh.cylinder(bm, (x - side * mm(0.4), y, z), (x + side * RING_PROUD, y, z), RING_R, 32)
    pts = []
    for i in range(10):
        a = math.radians(90 + 36 * i)
        r = STAR_R if i % 2 == 0 else STAR_INNER
        pts.append((y + r * math.cos(a), z + r * math.sin(a)))
    x0, x1 = x + side * (RING_PROUD - mm(0.1)), x + side * (RING_PROUD + STAR_PROUD)
    mesh.prism(bm, pts, min(x0, x1), max(x0, x1))


def _grip(bm):
    mesh.slab(bm, [P(c, r) for c, r in OUTLINE], -PANEL_HALF, PANEL_HALF, EDGE_R, steps=4)
    bm.normal_update()
    sides = [f for f in bm.faces if len(f.verts) > 8 and abs(f.normal.x) > 0.999]
    bmesh.ops.triangulate(bm, faces=sides, quad_method="BEAUTY", ngon_method="BEAUTY")


def _stars(bm):
    for side in (1, -1):
        _star(bm, side)


def build():
    g = part("MAK_Grip", "Base", _grip, "MAK_Bakelite", parent=bpy.data.objects["MAK_Frame"])
    union(g, _stars)
    finish(g, mm(0.4), segments=1)
    return g
