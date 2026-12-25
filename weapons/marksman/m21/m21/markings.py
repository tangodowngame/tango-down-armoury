"""The stamps on top of the receiver's heel, read from behind the rifle. The number is invented and no
maker's name is shown."""
from weapon_kit import markings
from weapon_kit.markings import Decal

from .frame import PREFIX, Y, Z, mm

BOOST = 1.7
FRONT, REAR, HALF = 1492.0, 1392.0, mm(12.6)
TEXT = (("US RIFLE", 3.0), ("7.62-MM  M14", 2.6), ("NATIONAL MATCH", 2.1), ("1 209 646", 2.9))
_made = {}


def decal():
    if "heel" not in _made:
        d = Decal(PREFIX + "_MarkingsHeel", (-HALF, -Y(REAR), 2 * HALF, Y(REAR) - Y(FRONT)))
        top = -Y(FRONT) - mm(1.6)
        for line, size in TEXT:
            d.text([line], 0.0, top, height=mm(size), spacing=1.05)
            top -= mm(size + 2.0)
        _made["heel"] = d
    return _made["heel"]


def names():
    return [PREFIX + "_MarkingsHeel"]


def on_markings(face):
    c, n = face.calc_center_median(), face.normal
    return n.z > 0.9 and Y(1500) < c.y < Y(1380) and c.z > Z(155)


def _marks(g, co, above=0.0):
    w, n = markings.world(g, co), markings.normal(g)
    u = g.math("MULTIPLY", w["X"], -1.0)
    v = g.math("MULTIPLY", w["Y"], -1.0)
    if above:
        v = g.math("ADD", v, above)
    gate = g.math("MULTIPLY", g.ramp(n["Z"], 0.75, 0.9), g.ramp(w["Z"], Z(156), Z(153)))
    return g.math("MULTIPLY", markings.project(g, decal(), u, v, gate), g.ramp(g.attr("markings"), 0.4, 0.6))


def paint(g, co, m, col, rough, wear):
    mark = _marks(g, co)
    lip = markings.lip(g, mark, _marks(g, co, markings.LIP_OFFSET))

    def over(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.85), col, markings.ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.7), col, markings.LIP)
        return col, g.mixf(mark, rough, markings.ENGRAVED_ROUGH), g.mixf(mark, metal, 0.0)
    return col, rough, wear, over


def height(g, co):
    return g.math("MULTIPLY", _marks(g, co), -markings.ENGRAVE)
