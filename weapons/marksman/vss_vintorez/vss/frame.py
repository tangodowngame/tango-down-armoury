from weapon_kit.maker import Maker
from weapon_kit.mesh import mm_ as mm
from weapon_kit.val import sizes

WEAPON = "vss_vintorez"
# the shared sizes were traced from this rifle's own picture, so its frame serves the stock too
OVERALL = 0.894
FRAME = sizes.FRAME
px, Y, Z, P, pts = sizes.px, sizes.Y, sizes.Z, sizes.P, sizes.pts

SCOPE = "Scope_PSO1"
MAG = "Mag_Vss10"
COLLECTIONS = ("Base", MAG, SCOPE, "Cutters")
ROOT = "vss_vintorez_master"
PREFIX = "VSS"
made = Maker(PREFIX)


def picture(y, z):
    """The (column, row) of a point of the gun."""
    return FRAME.grip_col - y / px(1), FRAME.grip_row - z / px(1)
