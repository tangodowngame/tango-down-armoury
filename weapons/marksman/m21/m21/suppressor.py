"""The Sionics silencer made for this rifle. It screws on where the flash hider was, so it is shown in
place of the hider, its nut and the front sight that stands on it. Origin: the middle of the rear face,
on the bore, with the tube along -Y."""
import math

import bpy
from weapon_kit import build as kit
from weapon_kit import mesh

from . import shading
from .frame import BORE_Z, PREFIX, SUPPRESSOR, Y, made, mm

HIDES = tuple(PREFIX + "_" + n for n in ("FlashHider", "HiderNut", "FrontSight"))
LENGTH, R = mm(323.9), mm(21.15)  # published: 12.75 in long, 1.665 in across
REAR = Y(4343)
SOCKET_R, SOCKET = mm(7.35), mm(46.0)
BORE_R, BORE = mm(4.8), mm(40.0)
COLLAR, COLLAR_R = mm(33.0), mm(19.6)
VALVE = mm(24.0)
SEGS = 40


def _body(bm):
    cap = LENGTH - mm(13.0)
    # along the bore, radius
    line = [(SOCKET, SOCKET_R), (mm(0.9), SOCKET_R), (0, SOCKET_R + mm(0.9)), (0, mm(12.6)), (mm(0.9), mm(13.5)), (mm(9.0), mm(13.5)),
            (mm(10.0), mm(14.2)), (mm(15.5), COLLAR_R - mm(0.5)), (mm(16.4), COLLAR_R), (COLLAR - mm(1.6), COLLAR_R), (COLLAR - mm(1.2), COLLAR_R - mm(0.8)),
            (COLLAR, COLLAR_R - mm(0.8)), (COLLAR + mm(0.1), R - mm(0.9)), (COLLAR + mm(1.0), R), (cap - mm(0.9), R), (cap - mm(0.4), R - mm(0.7)),
            (cap + mm(0.4), R - mm(0.7)), (cap + mm(0.9), R), (LENGTH - mm(2.2), R), (LENGTH, R - mm(2.2)), (LENGTH, mm(9.0)), (LENGTH - mm(1.8), mm(7.4)),
            (LENGTH - mm(1.8), BORE_R + mm(0.6)), (LENGTH - mm(2.4), BORE_R), (LENGTH - BORE, BORE_R)]
    rings = [[(r * math.cos(a), -t, r * math.sin(a)) for a in (2 * math.pi * i / SEGS for i in range(SEGS))] for t, r in line]
    mesh.loft(bm, rings)
    for f in bm.faces:
        r = max(math.hypot(v.co.x, v.co.z) for v in f.verts)
        if r < SOCKET_R + mm(0.05) and all(-v.co.y < SOCKET + mm(1) or -v.co.y > LENGTH - BORE - mm(1) for v in f.verts):
            f.material_index = 1


def _cuts(bm):
    """Two flats for a spanner on the collar's neck, the gas valve's ports round it, and two pin holes in the cap."""
    for side in (1, -1):
        x0, x1 = sorted((side * mm(11.6), side * mm(20)))
        mesh.box(bm, (x0, -mm(8.0), -mm(20)), (x1, mm(2.0), mm(20)))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        u = (math.cos(a), 0.0, math.sin(a))
        mesh.lathe(bm, [(mm(17.4), mm(1.7)), (mm(23), mm(1.7))], (0, -VALVE, 0), u, 12)
    for side in (1, -1):
        mesh.lathe(bm, [(-mm(4), mm(1.5)), (mm(3), mm(1.5))], (side * mm(14.0), -LENGTH, 0), (0, 1, 0), 12)


def build():
    ob = made.into(SUPPRESSOR)("Suppressor", _body, [shading.CAN, shading.CAN_BORE], 0.2, (0.0, 0.0, 0.0), 179, sharp=32, segments=1, cut=_cuts)
    ob.location = (ob.location[0], ob.location[1] + REAR, ob.location[2] + BORE_Z)


def fit(shown):
    """Shows the silencer in place of the flash hider and front sight, or takes it off."""
    kit.show([SUPPRESSOR], shown)
    for name in HIDES:
        ob = bpy.data.objects[name]
        ob.hide_render = ob.hide_viewport = shown
