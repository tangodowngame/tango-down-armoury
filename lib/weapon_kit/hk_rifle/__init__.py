"""Parts the HK roller-delayed rifles share. Where a part is the same on every rifle its points
are (col, row) in the G3's side picture, and `f` is the frame that maps them into the gun: the
G3's own, or one from `placed` for a gun whose part stands somewhere else."""
from ..frame import Frame
from ..maker import BEVEL_ANGLE, TURNED, Maker, points  # noqa: F401

G3_PICTURE = (2000, 443, 1.0, 1998.5, 1.025)
G3_BORE_ROW = 127.5


def placed(landmark, to):
    """The G3 picture's frame, moved so that `landmark` (col, row) lands on `to` (y, z)."""
    f = Frame(None, *G3_PICTURE, 0.0, 0.0)
    f.grip_col = landmark[0] - to[0] / f.px(1)
    f.grip_row = landmark[1] + to[1] / f.px(1)
    return f
