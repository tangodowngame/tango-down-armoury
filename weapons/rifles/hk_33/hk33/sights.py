from weapon_kit.hk_rifle import sights as rifle

from . import frame, shading

APERTURE_Y = rifle.Drum(frame.REAR_SIGHT).aperture_y
POST_Y = frame.FRONT.Y(rifle.POST_COL)


def build():
    rifle.build(frame.made, shading.STEEL, frame.FRONT, frame.REAR_SIGHT, frame.BORE_Z,
                frame.TUBE_Z)
