"""The add-ons. A rail that a sight or grip needs is linked into that add-on's collection too, so
each can be shown alone and both together show it once."""
import math

import bpy
from mathutils import Matrix

from attachments import cco, foregrip
from attachments.cans import PistolCan
from weapon_kit import mesh, rail

from . import barrel, frame, receiver, shading
from .frame import Y, Z, mm, railed

TOP = (1024.0, 684.0)
TOP_Z, TOP_FOOT = Z(54.5), Z(76.0)
SIDE = (1389.0, 1134.0)
SIDE_ROW, SIDE_X = 174.0, mm(30.2)
UNDER = (1351.0, 1134.0)
UNDER_Z, UNDER_FOOT = Z(232.5), Z(212.4)

SADDLE_TOP = TOP_Z + mm(2.6)
SIGHT_Z = SADDLE_TOP + cco.FOOT
SIGHT_Y = (Y(TOP[0]) + Y(TOP[1])) / 2 - cco.LENGTH / 2 + mm(3)
GRIP_Y = Y(1262.0)
CAN_GAP = mm(4.2)


def _turned(x, z, degrees):
    return Matrix.Translation((x, 0.0, z)) @ Matrix.Rotation(math.radians(degrees), 4, "Y")


def _top(bm):
    with mesh.transformed(bm, _turned(0.0, TOP_Z, 0.0)):
        rail.rail(bm, Y(TOP[0]), Y(TOP[1]), TOP_FOOT - TOP_Z, plain=(mm(19), mm(26)),
                  ends=(mm(2.8), mm(2.8)))


def _under(bm):
    with mesh.transformed(bm, _turned(0.0, UNDER_Z, 180.0)):
        rail.rail(bm, Y(UNDER[0]), Y(UNDER[1]), UNDER_Z - UNDER_FOOT, plain=(mm(3), mm(14)))
    for c in (1146.0, 1343.0):
        mesh.box(bm, (-mm(6), Y(c + 5), UNDER_FOOT - mm(3)), (mm(6), Y(c - 5), UNDER_FOOT + mm(2.6)))


def _sides(bm):
    for turn, s in ((90.0, 1), (-90.0, -1)):
        with mesh.transformed(bm, _turned(s * SIDE_X, Z(SIDE_ROW), turn)):
            rail.rail(bm, Y(SIDE[0]), Y(SIDE[1]), mm(18.6) - SIDE_X, plain=(mm(18), mm(18)))


def _side_cuts(bm):
    for y, z in receiver.BOLTS:
        for s in (1, -1):
            mesh.cylinder(bm, (s * mm(24.6), y, z), (s * mm(40), y, z), mm(4.7), 20)


def _side_screws(bm):
    for y, z in receiver.BOLTS:
        for s in (1, -1):
            mesh.lathe(bm, [(0, 0), (0, mm(4.2)), (mm(4.2), mm(4.2)), (mm(4.8), mm(3.6)),
                            (mm(4.8), mm(1.8)), (mm(2.0), mm(1.8)), (mm(2.0), 0)],
                       (s * mm(24.0), y, z), (s, 0, 0), 16)


def _saddle(bm):
    y0, y1 = (SIGHT_Y + y for y in cco.FOOT_Y)
    rail.saddle(bm, y0, y1, TOP_Z, SADDLE_TOP)


def build():
    metal = shading.ANODISED
    top = railed("TopRail", _top, metal, 0.25, segments=1)
    under = railed("UnderRail", _under, metal, 0.25, segments=1)
    railed("SideRails", _sides, metal, 0.25, segments=1, cut=_side_cuts)
    railed("SideRailScrews", _side_screws, shading.STEEL, 0.2, segments=1)
    saddle = railed("M68Saddle", _saddle, metal, 0.4, segments=1, angle=60)
    bpy.data.collections[frame.RAILS].objects.unlink(saddle)
    for ob in (top, saddle):
        bpy.data.collections[frame.SIGHT].objects.link(ob)
    bpy.data.collections[frame.GRIP].objects.link(under)
    cco.place(frame.SIGHT, frame.PREFIX, (0.0, SIGHT_Y, SIGHT_Z), parent=saddle)
    foregrip.place(frame.GRIP, frame.PREFIX, (0.0, GRIP_Y, UNDER_Z))
    PistolCan.place(frame.SUPPRESSOR, frame.PREFIX, (0.0, frame.MUZZLE_Y, frame.BORE_Z), CAN_GAP)
