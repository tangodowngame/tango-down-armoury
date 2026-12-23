"""Parts the HK roller-delayed rifles share. Where a part is the same on every rifle its points
are (col, row) in the G3's side picture, and `f` is the frame that maps them into the gun: the
G3's own, or one from `placed` for a gun whose part stands somewhere else."""
from ..frame import Frame
from ..mesh import mm_ as mm
from ..scene import finish, part
from ..settle import settle

BEVEL_ANGLE = 50.0
TURNED = 179.0  # no bevel: a turned part whose profile already has its chamfers

G3_PICTURE = (2000, 443, 1.0, 1998.5, 1.025)
G3_BORE_ROW = 127.5


def placed(landmark, to):
    """The G3 picture's frame, moved so that `landmark` (col, row) lands on `to` (y, z)."""
    f = Frame(None, *G3_PICTURE, 0.0, 0.0)
    f.grip_col = landmark[0] - to[0] / f.px(1)
    f.grip_row = landmark[1] + to[1] / f.px(1)
    return f


def points(f, pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*f.P(c, r), mm(k)) for c, r, k in pts]


class Maker:
    """Makes a gun's parts under its prefix. A part with a cut has the cut applied and settled."""

    def __init__(self, prefix, collection="Base"):
        self.prefix, self.collection = prefix, collection

    def __call__(self, name, build, material, width, origin=(0.0, 0.0, 0.0), angle=BEVEL_ANGLE,
                 merge=mm(0.08), sharp=None, **kw):
        ob = part(self.prefix + "_" + name, self.collection, build, material, origin=origin)
        finish(ob, mm(width), angle=angle, **kw)
        return settle(ob, merge, sharp) if "cut" in kw else ob
