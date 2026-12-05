import bpy

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import mm

OUTER_R = mm(6.6)
BORE_R = mm(4.6)


def _barrel(bm):
    y0, y1 = frame.MUZZLE_Y, frame.MUZZLE_Y + frame.BARREL
    z = frame.BORE_Z
    with mesh.material(0):
        mesh.lathe(bm, [(0.0, BORE_R), (0.0, OUTER_R - mm(0.6)), (mm(0.6), OUTER_R),
                        (frame.BARREL, OUTER_R), (frame.BARREL, BORE_R)],
                   (0, y0, z), (0, 1, 0), 24, closed=True)
    with mesh.material(1):
        mesh.lathe(bm, [(mm(0.4), BORE_R - mm(0.05)), (mm(30.0), BORE_R - mm(0.05)),
                        (mm(30.0), 0.0)], (0, y0, z), (0, 1, 0), 16)
    return y1


def build():
    b = part("MAK_Barrel", "Base", _barrel, ["MAK_Blued", "MAK_Bore"],
             origin=(0.0, frame.MUZZLE_Y, frame.BORE_Z), parent=bpy.data.objects["MAK_Frame"])
    finish(b, mm(0.2), segments=1)
    return b
