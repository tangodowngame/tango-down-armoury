"""How a gun's build names, places and finishes its parts."""
from .mesh import mm_ as mm
from .scene import finish, part
from .settle import settle

BEVEL_ANGLE = 50.0
TURNED = 179.0  # no bevel: a turned part whose profile already has its chamfers


def points(f, pts):
    """(col, row, radius in mm) to (y, z, radius)."""
    return [(*f.P(c, r), mm(k)) for c, r, k in pts]


class Maker:
    """Makes a gun's parts under its prefix. A part with a cut has the cut applied and settled;
    cutters in `first` are applied one at a time before it, where they would overlap it."""

    def __init__(self, prefix, collection="Base"):
        self.prefix, self.collection = prefix, collection

    def into(self, collection):
        return Maker(self.prefix, collection)

    def __call__(self, name, build, material, width, origin=(0.0, 0.0, 0.0), angle=BEVEL_ANGLE,
                 merge=mm(0.08), sharp=None, parent=None, first=(), **kw):
        ob = part(self.prefix + "_" + name, self.collection, build, material, origin=origin,
                  parent=parent)
        for cut in first:
            finish(ob, mm(width), cut=cut)
            settle(ob, merge, dissolve=False)
            ob.modifiers.clear()
        finish(ob, mm(width), angle=angle, **kw)
        return settle(ob, merge, sharp) if "cut" in kw else ob
