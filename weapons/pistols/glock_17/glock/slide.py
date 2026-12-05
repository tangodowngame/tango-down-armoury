from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, receiver
from .frame import P, Y, Z, mm
from .shading import name

STATIONS = (
    (44, 84, 184), (45.5, 72, 184), (48, 66, 184), (52, 62, 184), (58, 60, 184),
    (66, 59.5, 184), (1148, 59.5, 184), (1155, 60.5, 184), (1160, 63, 184),
    (1163.5, 67, 184), (1166, 74, 184),
)
CHAMFER_IN = mm(1.6)
CHAMFER_DOWN = mm(1.6)
GROOVES = ((907, 925), (939, 956), (970, 987), (1001, 1018), (1032, 1049), (1061, 1079),
           (1092, 1109))
GROOVE_DEPTH = mm(0.9)
GROOVE_ROWS = (68, 186)


def section(y, top, bottom):
    h = frame.SLIDE_HALF
    cd = min(CHAMFER_DOWN, (top - bottom) * 0.5)
    ci = CHAMFER_IN * cd / CHAMFER_DOWN
    pts = [(-h, bottom), (h, bottom), (h, top - cd), (h - ci, top), (-(h - ci), top),
           (-h, top - cd)]
    return [(x, y, z) for x, z in pts]


def _body(bm):
    rings = [section(Y(c), Z(t), Z(b)) for c, t, b in STATIONS]
    mesh.loft(bm, rings)


def _sights(bm):
    mesh.prism(bm, [P(84, 60.5), P(154, 60.5), P(147, 44), P(97, 42.5), P(90, 46)],
               -mm(1.8), mm(1.8))
    mesh.prism(bm, [P(1075, 60.5), P(1139, 60.5), P(1130, 37), P(1127, 35), P(1089, 35),
                    P(1081, 46)], -mm(4.0), mm(4.0))


def _notch(bm):
    mesh.box(bm, (-mm(1.7), Y(1070), Z(35) - mm(2.6)), (mm(1.7), Y(1145), Z(30)))


def _extractor(bm):
    h = frame.SLIDE_HALF
    mesh.prism(bm, [P(715, 110), P(806, 112), P(810, 122), P(806, 133), P(715, 135)],
               -h - mm(1.2), -h + mm(1.0))


def _cuts(bm):
    h = frame.SLIDE_HALF
    top = frame.SLIDE_TOP_Z
    y0, y1 = frame.PORT
    mesh.box(bm, (-h - mm(2), y0, frame.PORT_BOTTOM_Z), (mm(4.5), y1, top + mm(2)))
    r0, r1 = GROOVE_ROWS
    for c0, c1 in GROOVES:
        groove = [P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)]
        mesh.prism(bm, groove, h - GROOVE_DEPTH, h + mm(1))
        mesh.prism(bm, groove, -h - mm(1), -h + GROOVE_DEPTH)
    y0 = frame.SLIDE_FRONT_Y
    mesh.cylinder(bm, (0, y0 - mm(5), frame.BORE_Z), (0, y0 + mm(6), frame.BORE_Z),
                  frame.BARREL_R + mm(0.4), 24)
    mesh.cylinder(bm, (0, y0 - mm(5), frame.GUIDE_Z), (0, y0 + mm(6), frame.GUIDE_Z),
                  mm(3.6), 16)


def _barrel(bm):
    y0 = frame.SLIDE_FRONT_Y + mm(0.8)
    hood = frame.PORT[0] + mm(2.5)
    r = frame.BARREL_R + mm(1.0)
    mesh.box(bm, (-r, hood, frame.BORE_Z - frame.BARREL_R - mm(1.2)),
             (r, frame.BREECH_Y, frame.SLIDE_TOP_Z - mm(1.2)))
    receiver.centre_loop(bm)
    mesh.lathe(bm, [(0, frame.BARREL_R - mm(0.8)), (mm(0.8), frame.BARREL_R),
                    (hood + mm(1.0) - y0, frame.BARREL_R)], (0, y0, frame.BORE_Z), (0, 1, 0),
               24)


def _barrel_cut(bm):
    y0 = frame.SLIDE_FRONT_Y
    mesh.cylinder(bm, (0, y0 - mm(2), frame.BORE_Z), (0, y0 + mm(25), frame.BORE_Z),
                  mm(4.6), 24)


def _guide(bm):
    y0 = frame.SLIDE_FRONT_Y
    mesh.cylinder(bm, (0, y0 + mm(1.2), frame.GUIDE_Z), (0, y0 + mm(40), frame.GUIDE_Z),
                  mm(3.0), 16)


def build():
    slide = part("G17_Slide", "Base", _body, name("Slide"))
    finish(slide, mm(0.45), cut=_cuts)
    sights = part("G17_Sights", "Base", _sights, name("Sight"), parent=slide)
    finish(sights, mm(0.3), cut=_notch)
    extractor = part("G17_Extractor", "Base", _extractor, name("Steel"), parent=slide)
    finish(extractor, mm(0.3))
    tilt = (0.0, frame.BREECH_Y - mm(12), frame.BORE_Z - mm(10))
    barrel = part("G17_Barrel", "Base", _barrel, name("Barrel"), origin=tilt)
    finish(barrel, mm(0.3), cut=_barrel_cut)
    guide = part("G17_Guide", "Base", _guide, name("Steel"))
    finish(guide, mm(0.3))
    return slide, sights, extractor, barrel, guide
