from weapon_kit.hk_rifle import TURNED
from weapon_kit.hk_rifle import barrel as rifle

from . import frame, shading
from .frame import Y, made, mm

BORE_R, HIDER_BORE = mm(2.85), mm(5.4)
BARREL_R = mm(6.2)
TAPER = ((Y(106.5), mm(6.3)), (Y(108), mm(7.4)))
STEPS = tuple(mm(d) for d in (28.4, 29.4, 34.0, 34.7, 41.8, 42.5))
SLOTS = (Y(8), Y(30.5))


def _barrel(bm):
    rifle.barrel(bm, frame.FRONT, frame.BARREL_MUZZLE_Y, frame.BORE_Z, frame.BARREL, BORE_R,
                 BARREL_R, TAPER)


def _hider(bm):
    rifle.flash_hider(bm, frame.MUZZLE_Y, frame.BORE_Z, frame.HIDER_R, frame.HIDER_LENGTH,
                      HIDER_BORE, STEPS)


def _hider_cuts(bm):
    rifle.flash_hider_cuts(bm, frame.MUZZLE_Y, frame.BORE_Z, frame.HIDER_R, frame.HIDER_LENGTH,
                           *SLOTS)


def build():
    made("Barrel", _barrel, shading.BLUED, 0.35, segments=1)
    made("FlashHider", _hider, shading.BLUED, 0.3, (0.0, frame.MUZZLE_Y, frame.BORE_Z), TURNED,
         sharp=40, segments=1, cut=_hider_cuts)
