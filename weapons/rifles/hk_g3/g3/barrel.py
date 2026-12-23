from weapon_kit.hk_rifle import TURNED
from weapon_kit.hk_rifle import barrel as rifle

from . import frame, shading
from .frame import FRAME, Y, made, mm

BORE_R, HIDER_BORE = mm(3.9), mm(6.4)
BARREL_R = mm(6.9)
TAPER = ((Y(150), mm(6.9)), (Y(240), mm(7.4)))
STEPS = tuple(Y(c) - frame.MUZZLE_Y for c in (62, 64, 74, 75.5, 91, 92.5))
SLOTS = (Y(13), Y(62))


def _barrel(bm):
    rifle.barrel(bm, FRAME, frame.BARREL_MUZZLE_Y, frame.BORE_Z, frame.BARREL, BORE_R, BARREL_R,
                 TAPER)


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
