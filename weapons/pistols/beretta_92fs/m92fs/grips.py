from weapon_kit import mesh
from weapon_kit.pistol import TURNED, controls, grip

from . import frame, shading
from .frame import P, Y, Z, made, mm, outline

BUTTON_RELIEF = ((598, 612, 1), (566, 621, 4), (544, 646, 4), (537, 675, 4), (545, 706, 4), (566, 731, 1))
BELOW = ((562, 775, 8), (500, 1040, 20), (456, 1228, 1.2), (74, 1226, 3), (54, 1160, 12), (62, 1060, 25),
         (100, 960, 40), (232, 625, 25), (248, 545, 15), (236, 470, 12), (170, 398, 3), (163, 375, 3))
TOP = {-1: ((183, 303, 0.8), (689, 303, 1.0), (671, 392, 8), (652, 450, 8), (616, 590, 2)),
       1: ((183, 303, 0.8), (501, 303, 0.8), (503, 332, 0.8), (628, 332, 1.5), (632, 350, 2), (626, 430, 8),
           (608, 590, 2))}
EDGE = mm(2.4)
INNER = mm(12.15)
THUMB_X = mm(14.3)
SCREWS = (((438, 547), 18.0), ((287, 1083), -80.0))
SCREW_R = mm(4.0)


def _panel(side):
    def build(bm):
        grip.panel(bm, outline(TOP[side] + BUTTON_RELIEF + BELOW), side, INNER, frame.PANEL_X, EDGE)
    return build


def _thumb(side):
    """The rest for the thumb, hollowed out of the panel's upper rear."""
    pts = outline(((120, 330, 0), (396, 330, 1.5), (404, 350, 1.5), (390, 370, 2), (288, 448, 2.5),
                   (250, 432, 2), (120, 400, 0)))

    def build(bm):
        mesh.flared_cut(bm, pts, side * THUMB_X, side * frame.PANEL_X, mm(1.8), steps=3)
    return build


def _shoulder(side):
    """The panel's upper front, planed down towards the slide."""
    def build(bm):
        rings = []
        for col, low, high in ((432, 366, 14.1), (520, 366, 14.1), (610, 351, 14.2), (700, 296, 15.4)):
            y = Y(col)
            rings.append([(side * (frame.PANEL_X + mm(0.02)), y, Z(low)), (side * mm(18), y, Z(low)),
                          (side * mm(18), y, Z(290)), (side * mm(high), y, Z(290))])
        mesh.loft(bm, rings)
    return build


def _screws(bm):
    for at, slot in SCREWS:
        for side in (1, -1):
            controls.slotted_screw(bm, P(*at), side, mm(15), frame.PANEL_X + mm(0.05) + mm(1.0), SCREW_R,
                                   slot, segs=6)


def build():
    for side, name in ((1, "PanelLeft"), (-1, "PanelRight")):
        made(name, _panel(side), shading.GRIP, 0.3, segments=1, sharp=38, first=(_thumb(side),), cut=_shoulder(side))
    made("GripScrews", _screws, shading.STEEL, 0.15, angle=TURNED, segments=1)
