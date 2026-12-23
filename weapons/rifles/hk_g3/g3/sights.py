from weapon_kit.hk_rifle import sights as rifle

from . import frame, shading
from .frame import FRAME, made

APERTURE_Y = rifle.Drum(FRAME).aperture_y


def build():
    rifle.build(made, shading.STEEL, FRAME, FRAME, frame.BORE_Z, frame.TUBE_Z)
