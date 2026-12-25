"""The brown plastic grips, crowned across the hand, and their screws."""
import math

import bmesh

from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls
from weapon_kit.shapes import Contour, board

from . import frame, shading
from .frame import P, Y, Z, made, mm

TOP = {-1: ((428, 296), (470, 289), (530, 287.5), (590, 295), (645, 312), (703, 346)),
       1: ((424, 306), (470, 303), (530, 303), (590, 306), (645, 319), (703, 346))}
# the side towards the trigger, hollowed round the magazine catch, and the foot, cut away round the
# mainspring housing's pin: (column, row, corner radius in mm)
REST = ((668, 480, 2), (632, 520, 4), (624, 560, 4), (624, 600, 3), (430, 1213, 1.8), (285, 1192.4, 8), (141, 1172, 1.8),
        (136, 1135, 5), (106, 1088, 1.8), (110, 1055, 3), (165, 915, 15), (225, 770, 15), (290, 635, 15),
        (345, 500, 15), (392, 395, 8))
EDGE = mm(1.3)
CROWN = mm(3.0)
SCREWS = (((540, 399), 115.0), ((277, 1073), 65.0))
SCREW_R = mm(3.4)


def middle(row):
    """The column halfway across the grip."""
    return 541 - (row - 399) * (541 - 277) / (1073 - 399)


def _x(y, z):
    row, col = 560 - z / frame.px(1), 330 - y / frame.px(1)
    off = (col - middle(row)) / 155
    foot = max(0.0, (row - 1090) / 120)
    return frame.PANEL_X - CROWN * min(1.4, off * off) - mm(1.0) * foot


def _panel(side):
    def build(bm):
        top = TOP[side]
        pts = [(*P(c, r), mm(k), EDGE) for c, r, k in
               [(*top[0], 2.0), *((*p, 8) for p in top[1:-1]), (*top[-1], 1.8), *REST]]
        grid = [P(middle(row) + off, row) for row in range(350, 1200, 135)
                for off in (-95, -40, 40, 95)]
        before = set(bm.verts)
        board(bm, Contour(pts, mm(1.0), segs=2, longest=mm(30)), (), lambda s, y, z: _x(y, z) if s > 0 else -frame.PANEL_IN,
              lambda s, y, z, r: r if s > 0 else mm(0.15), grid, steps=1)
        for v in bm.verts:
            if v not in before:
                v.co.x *= side
    return build


def _screws(bm):
    for at, slot in SCREWS:
        for side in (1, -1):
            x = _x(*P(*at))
            controls.slotted_screw(bm, P(*at), side, x - mm(1.2), x + mm(1.05), SCREW_R, slot, segs=6)


def _volume(me):
    """Negative when the faces look inward, which so hollow a shape can end up doing."""
    bm = bmesh.new()
    bm.from_mesh(me)
    volume = bm.calc_volume(signed=True)
    bm.free()
    return volume


def build():
    for side, name in ((1, "GripLeft"), (-1, "GripRight")):
        panel = made(name, _panel(side), shading.GRIP, 0.3, segments=1, angle=TURNED)
        if _volume(panel.data) < 0:
            panel.data.flip_normals()
    made("GripScrews", _screws, shading.STEEL, 0.2, angle=TURNED, segments=1)
