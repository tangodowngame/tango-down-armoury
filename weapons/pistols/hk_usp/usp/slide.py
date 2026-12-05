from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame, receiver
from .frame import P, Y, Z, mm
from .shading import name

STATIONS = (
    (131, 140, 217), (133, 112, 218), (137, 101, 219), (148, 98, 222), (170, 98, 234),
    (1040, 98, 234), (1046, 100, 234), (1050, 112, 234), (1060, 145, 234),
    (1070, 182, 234), (1078, 212, 234), (1082, 226, 234),
)
CHAMFER_IN = mm(4.5)
CHAMFER_DOWN = mm(6.0)
PORT = (515, 650)
SERRATIONS = tuple(822 + 26.5 * i for i in range(10))
SERRATION_WIDTH = mm(2.0)
SERRATION_DEPTH = mm(0.8)
FLAT_DEPTH = mm(0.5)


def section(y, top, bottom):
    h = frame.SLIDE_HALF
    cd = min(CHAMFER_DOWN, (top - bottom) * 0.8)
    ci = CHAMFER_IN * cd / CHAMFER_DOWN
    pts = [(-h, bottom), (h, bottom), (h, top - cd), (h - ci, top), (-(h - ci), top),
           (-h, top - cd)]
    return [(x, y, z) for x, z in pts]


def _body(bm):
    rings = [section(Y(c), Z(t), Z(b)) for c, t, b in STATIONS]
    mesh.loft(bm, rings)


def _notch(bm):
    mesh.box(bm, (-mm(1.8), Y(945), Z(75) - mm(2.6)), (mm(1.8), Y(1002), Z(70)))


def _sights(bm):
    mesh.prism(bm, [P(176, 99.5), P(221, 99.5), P(210, 80), P(179, 80)], -mm(1.8), mm(1.8))
    mesh.prism(bm, [P(950, 99.5), P(997, 99.5), P(997, 75), P(957, 75)], -mm(6.5), mm(6.5))


def _cuts(bm):
    h = frame.SLIDE_HALF
    top = frame.SLIDE_TOP_Z
    mesh.box(bm, (-h - mm(2), Y(PORT[0]), frame.BORE_Z - mm(1.0)),
             (mm(5.0), Y(PORT[1]), top + mm(2)))
    flat = [P(128, 130), P(655, 130), P(655, 200), P(128, 200)]
    mesh.prism(bm, flat, h - FLAT_DEPTH, h + mm(1))
    mesh.prism(bm, flat, -h - mm(1), -h + FLAT_DEPTH)
    for c in SERRATIONS:
        groove = [P(c, 136), P(c + 30, 230), P(c + 30 + px_(SERRATION_WIDTH), 230),
                  P(c + px_(SERRATION_WIDTH), 136)]
        mesh.prism(bm, groove, h - SERRATION_DEPTH, h + mm(1))
        mesh.prism(bm, groove, -h - mm(1), -h + SERRATION_DEPTH)
    y0 = frame.SLIDE_FRONT_Y
    mesh.cylinder(bm, (0, y0 - mm(5), frame.BORE_Z), (0, y0 + mm(6), frame.BORE_Z),
                  frame.BARREL_R + mm(0.4), 24)
    mesh.cylinder(bm, (0, y0 - mm(5), frame.GUIDE_Z), (0, y0 + mm(6), frame.GUIDE_Z),
                  mm(4.0), 16)


def px_(length):
    return length / frame.px(1)


def _barrel(bm):
    y0 = frame.SLIDE_FRONT_Y + mm(0.8)
    hood = Y(PORT[0]) - mm(2)
    r = frame.BARREL_R
    mesh.box(bm, (-r, hood, frame.BORE_Z - r), (r, frame.BREECH_Y, frame.SLIDE_TOP_Z - mm(1.2)))
    receiver.centre_loop(bm)
    mesh.lathe(bm, [(0, frame.BARREL_R - mm(0.8)), (mm(0.8), frame.BARREL_R),
                    (hood + mm(1.0) - y0, frame.BARREL_R)], (0, y0, frame.BORE_Z), (0, 1, 0),
               24)


def _barrel_cut(bm):
    y0 = frame.SLIDE_FRONT_Y
    mesh.cylinder(bm, (0, y0 - mm(2), frame.BORE_Z), (0, y0 + mm(25), frame.BORE_Z),
                  mm(5.1), 24)


def build():
    slide = part("USP_Slide", "Base", _body, name("Slide"))
    finish(slide, mm(0.5), cut=_cuts)
    sights = part("USP_Sights", "Base", _sights, name("Slide"), parent=slide)
    finish(sights, mm(0.3), cut=_notch)
    tilt = (0.0, frame.BREECH_Y - mm(12), frame.BORE_Z - mm(10))
    barrel = part("USP_Barrel", "Base", _barrel, name("Barrel"), origin=tilt)
    finish(barrel, mm(0.3), cut=_barrel_cut)
    return slide, sights, barrel
