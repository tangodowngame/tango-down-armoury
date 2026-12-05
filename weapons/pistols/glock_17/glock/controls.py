from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm
from .shading import name

TRIGGER = ((676, 296), (680, 309), (690, 331), (696, 357), (680, 413), (681, 425), (692, 433),
           (702, 431), (718, 415), (731, 396), (738, 380), (741, 367), (747, 354), (742, 330),
           (722, 302))
TRIGGER_HALF = mm(3.6)
BLADE = ((690, 331), (696, 357), (680, 413), (684, 420))
BLADE_PROUD = mm(1.2)
BLADE_HALF = mm(1.0)
SLIDE_STOP = ((798, 187), (866, 186), (872, 200), (868, 216), (858, 226), (800, 228),
              (794, 210))
SLIDE_LOCK = ((552, 206), (580, 206), (582, 230), (578, 262), (556, 262), (552, 236))
MAG_RELEASE = ((800, 372), (858, 350), (876, 408), (816, 428))
RELEASE_OUT = mm(1.8)


def _trigger(bm):
    mesh.prism(bm, [P(c, r) for c, r in TRIGGER], -TRIGGER_HALF, TRIGGER_HALF)


def _blade(bm):
    face = [P(c, r) for c, r in BLADE]
    front = [(y - BLADE_PROUD, z) for y, z in face]
    back = [(y + mm(2.5), z) for y, z in face]
    mesh.prism(bm, front + back[::-1], -BLADE_HALF, BLADE_HALF)


def _slide_stop(bm):
    h = frame.FRAME_HALF
    mesh.prism(bm, [P(c, r) for c, r in SLIDE_STOP], h - mm(1.3), frame.TANG_HALF + mm(0.6))


def _slide_lock(bm):
    h = frame.FRAME_HALF
    pts = [P(c, r) for c, r in SLIDE_LOCK]
    mesh.prism(bm, pts, -h + mm(0.3), h - mm(0.3))


def _mag_release(bm):
    g = frame.GRIP_HALF
    mesh.prism(bm, [P(c, r) for c, r in MAG_RELEASE], g - mm(4.0), g + RELEASE_OUT)


def build():
    steel = name("Steel")
    polymer = name("Frame")
    trigger = part("G17_Trigger", "Base", _trigger, polymer, origin=(0.0,) + frame.TRIGGER_PIN)
    finish(trigger, mm(0.6))
    blade = part("G17_TriggerBlade", "Base", _blade, polymer, parent=trigger)
    finish(blade, mm(0.3))
    stop = part("G17_SlideStop", "Base", _slide_stop, steel,
                origin=(frame.FRAME_HALF,) + frame.TRIGGER_PIN)
    finish(stop, mm(0.4))
    lock = part("G17_SlideLock", "Base", _slide_lock, steel)
    finish(lock, mm(0.3))
    release = part("G17_MagRelease", "Base", _mag_release, polymer,
                   origin=(frame.GRIP_HALF,) + frame.MAG_RELEASE_PIN)
    finish(release, mm(0.5))
    return trigger, blade, stop, lock, release
