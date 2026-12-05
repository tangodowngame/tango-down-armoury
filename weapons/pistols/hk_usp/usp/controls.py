from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm
from .shading import name

TRIGGER_LINE = ((618, 303), (642, 333), (660, 370), (662, 405), (649, 428), (634, 439))
TRIGGER_WIDTHS = (mm(6.0), mm(5.0), mm(4.2), mm(3.6), mm(3.0), mm(2.4))
HAMMER_COCKED = ((1060, 258), (1080, 205), (1100, 190), (1125, 195), (1160, 214),
                 (1162, 232), (1140, 240), (1100, 250), (1088, 282), (1064, 282))
HAMMER_FALL = 48.0
SLIDE_STOP = ((560, 250), (600, 247), (760, 241), (800, 236), (806, 244), (805, 268),
              (790, 272), (700, 268), (600, 272), (570, 276), (558, 270))
CONTROL_LEVER = ((870, 250), (900, 236), (980, 232), (1008, 236), (1017, 256), (1010, 278),
                 (990, 286), (940, 282), (880, 272))
MAG_RELEASE = ((706, 412), (740, 404), (752, 430), (748, 456), (722, 452), (706, 430))


def _trigger(bm):
    pts = [P(c, r) for c, r in TRIGGER_LINE]
    mesh.prism(bm, mesh.strip(pts, list(TRIGGER_WIDTHS)), -mm(3.0), mm(3.0))


def _hammer(bm):
    pin = (0.0,) + frame.HAMMER_PIN
    with mesh.transformed(bm, mesh.about(pin, (1, 0, 0), HAMMER_FALL)):
        mesh.prism(bm, [P(c, r) for c, r in HAMMER_COCKED], -mm(4.0), mm(4.0))
        mesh.cylinder(bm, (-mm(5.2), pin[1], pin[2]), (mm(5.2), pin[1], pin[2]), mm(2.2), 12)


def _slide_stop(bm):
    h = frame.FRAME_HALF
    mesh.prism(bm, [P(c, r) for c, r in SLIDE_STOP], h - mm(0.2), h + mm(2.2))
    y, z = frame.SLIDE_STOP_PIN
    mesh.cylinder(bm, (h + mm(1.0), y, z), (h + mm(3.4), y, z), mm(3.0), 16)


def _control_lever(bm):
    h = frame.FRAME_HALF
    mesh.prism(bm, [P(c, r) for c, r in CONTROL_LEVER], h - mm(0.2), frame.LEVER_OUT)


def _mag_release(bm):
    w = frame.FRAME_HALF + mm(1.0)
    mesh.prism(bm, [P(c, r) for c, r in MAG_RELEASE], -w, w)


def build():
    steel = name("Steel")
    parts = [
        part("USP_Trigger", "Base", _trigger, name("Frame"), origin=(0.0,) + frame.TRIGGER_PIN),
        part("USP_Hammer", "Base", _hammer, steel, origin=(0.0,) + frame.HAMMER_PIN),
        part("USP_SlideStop", "Base", _slide_stop, steel,
             origin=(frame.FRAME_HALF,) + frame.SLIDE_STOP_PIN),
        part("USP_ControlLever", "Base", _control_lever, steel,
             origin=(frame.FRAME_HALF,) + frame.CONTROL_PIN),
        part("USP_MagRelease", "Base", _mag_release, name("Frame"),
             origin=(0.0,) + frame.MAG_RELEASE_PIN),
    ]
    for ob in parts:
        finish(ob, mm(0.5))
    return parts
