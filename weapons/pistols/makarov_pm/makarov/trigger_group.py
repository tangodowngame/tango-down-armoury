import math

import bpy

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, grip
from .union import union
from .frame import P, mm

LEFT_MUZZLE_COL, LEFT_REAR_COL, LEFT_TOP_ROW = 95.0, 1196.0, 105.0
LEFT_MM_PER_PX = frame.OVERALL * 1000.0 / (LEFT_REAR_COL - LEFT_MUZZLE_COL)


def left_P(col, row):
    return (frame.MUZZLE_Y + mm((col - LEFT_MUZZLE_COL) * LEFT_MM_PER_PX),
            frame.SLIDE_TOP_Z - mm((row - LEFT_TOP_ROW) * LEFT_MM_PER_PX))


TRIGGER = [(1098, 478), (1094, 520), (1100, 575), (1130, 640), (1175, 690), (1225, 722),
           (1262, 735)]
TRIGGER_W = [mm(4.2), mm(3.8), mm(3.2), mm(2.8), mm(2.5), mm(2.1), mm(1.6)]
TRIGGER_HALF = mm(2.6)

HAMMER_HEAD = (68, 190)
HAMMER_R = 54
HAMMER_HALF = mm(3.2)
HAMMER_TEETH = (180, 290, 10)

SAFETY_PIVOT = (1030, 200)
SAFETY_TIP = (948, 192)
SAFETY_W = (mm(6.4), mm(3.6))
SAFETY_T = mm(1.8)
SLIDE_STOP = [(812, 300), (722, 296), (722, 318), (742, 348), (812, 330)]
SLIDE_STOP_PIVOT = (805, 315)
SLIDE_STOP_T = mm(1.4)
CATCH = [(105, 1530), (190, 1530), (190, 1562), (120, 1562)]
CATCH_HALF = mm(4.0)
LANYARD = (1145, 862)
LANYARD_RING = (mm(5.6), mm(4.0))
LANYARD_WIRE = mm(0.9)


def _trigger(bm):
    mesh.slab(bm, mesh.strip([P(c, r) for c, r in TRIGGER], TRIGGER_W), -TRIGGER_HALF,
              TRIGGER_HALF, mm(1.0))


def _hammer_outline():
    c, r = HAMMER_HEAD
    a0, a1, n = HAMMER_TEETH
    pts = []
    for k in range(48):
        a = 360.0 * k / 48
        rr = HAMMER_R
        if a0 - 4 <= a <= a1 + 4:
            phase = (a - a0) / ((a1 - a0) / (n - 1))
            rr += 7 * max(0.0, math.cos(math.pi * (phase - round(phase)))) ** 2
        pts.append(P(c + rr * math.cos(math.radians(a)), r + rr * math.sin(math.radians(a))))
    return pts


def _hammer(bm):
    c, r = HAMMER_HEAD
    mesh.slab(bm, _hammer_outline(), -HAMMER_HALF, HAMMER_HALF, mm(0.5))
    mesh.slab(bm, mesh.strip([P(c + 20, r + 30), P(100, 330), P(*frame.HAMMER_PIN)], mm(4.5)),
              -HAMMER_HALF + mm(1.2), HAMMER_HALF - mm(1.2), mm(0.6))


def _safety(bm):
    x0 = frame.SLIDE_HALF - mm(0.2)
    pivot, tip = left_P(*SAFETY_PIVOT), left_P(*SAFETY_TIP)
    mesh.slab(bm, mesh.strip([pivot, tip], list(SAFETY_W)), x0, x0 + SAFETY_T, mm(0.6))


def _safety_boss(bm):
    x0 = frame.SLIDE_HALF - mm(0.2)
    pivot = left_P(*SAFETY_PIVOT)
    mesh.cylinder(bm, (x0 + mm(0.3), pivot[0], pivot[1]), (x0 + SAFETY_T + mm(1.2), pivot[0],
                                                           pivot[1]), mm(3.4), 16)


def _slide_stop(bm):
    x0 = frame.FRAME_HALF - mm(0.2)
    mesh.slab(bm, [left_P(c, r) for c, r in SLIDE_STOP], x0, x0 + SLIDE_STOP_T, mm(0.5))


def _lanyard(bm):
    y, z = left_P(*LANYARD)
    x = grip.PANEL_HALF
    mesh.cylinder(bm, (x - mm(1.0), y, z + mm(3.0)), (x + mm(1.6), y, z + mm(3.0)), mm(2.6), 16)
    ring_r = sum(LANYARD_RING) / 2
    wire = [(LANYARD_WIRE * math.cos(math.radians(a)), ring_r + LANYARD_WIRE * math.sin(
        math.radians(a))) for a in range(0, 360, 45)]
    mesh.lathe(bm, wire, (x + mm(2.0), y, z - mm(1.5)), (1, 0, 0), 20, closed=True)


def _catch(bm):
    mesh.slab(bm, [P(c, r) for c, r in CATCH], -CATCH_HALF, CATCH_HALF, mm(0.6))


def build():
    receiver = bpy.data.objects["MAK_Frame"]
    slide = bpy.data.objects["MAK_Slide"]
    t = part("MAK_Trigger", "Base", _trigger, "MAK_Blued",
             origin=(0.0,) + P(*frame.TRIGGER_PIN), parent=receiver)
    finish(t, mm(0.3), segments=1)
    h = part("MAK_Hammer", "Base", _hammer, "MAK_Blued",
             origin=(0.0,) + P(*frame.HAMMER_PIN), parent=receiver)
    finish(h, mm(0.3), segments=1)
    s = part("MAK_Safety", "Base", _safety, "MAK_Blued",
             origin=(frame.SLIDE_HALF,) + left_P(*SAFETY_PIVOT), parent=slide)
    union(s, _safety_boss)
    finish(s, mm(0.3), segments=1)
    ss = part("MAK_SlideStop", "Base", _slide_stop, "MAK_Blued",
              origin=(frame.FRAME_HALF,) + left_P(*SLIDE_STOP_PIVOT), parent=receiver)
    finish(ss, mm(0.3), segments=1)
    lan = part("MAK_Lanyard", "Base", _lanyard, "MAK_Blued", origin=(grip.PANEL_HALF,)
               + left_P(*LANYARD), parent=receiver)
    finish(lan, mm(0.2), segments=1)
    c = part("MAK_MagCatch", "Base", _catch, "MAK_Blued",
             origin=(0.0,) + P(150, 1545), parent=receiver)
    finish(c, mm(0.3), segments=1)
    return t, h, s, ss, c
