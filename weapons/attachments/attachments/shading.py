from weapon_kit import markings as marks
from weapon_kit import shading as kit

from . import day_scope_marks, pso1_marks
from . import scope_3x9_marks
from . import scope_10x_marks
from . import m203_marks

mm = marks.mm

PREFIX = "ATT"

FINISHES = {
    "Anodised": dict(base=(0.035, 0.036, 0.038), rough=(0.40, 0.55), metal=0.0,
                     wear_col=(0.30, 0.30, 0.31), wear_rough=0.32, wear=0.55,
                     grime=0.5, peel=0.15, micro="fine"),
    "Lens": dict(base=(0.06, 0.035, 0.022), rough=(0.03, 0.06), metal=0.0,
                 wear_col=(0.06, 0.035, 0.022), wear_rough=0.05, wear=0.0, grime=0.0,
                 peel=0.0),
    "CanBlack": dict(base=(0.028, 0.028, 0.029), rough=(0.58, 0.74), metal=0.0,
                     wear_col=(0.09, 0.09, 0.092), wear_rough=0.45, wear=0.55,
                     grime=0.5, peel=0.2, micro="mottle"),
    "Steel": dict(base=(0.06, 0.06, 0.062), rough=(0.42, 0.58), metal=0.4,
                  wear_col=(0.20, 0.20, 0.205), wear_rough=0.32, wear=0.6,
                  grime=0.6, peel=0.2, micro="mottle"),
    "GripBlack": dict(base=(0.022, 0.022, 0.023), rough=(0.58, 0.74), metal=0.0,
                      wear_col=(0.055, 0.055, 0.056), wear_rough=0.45, wear=0.5,
                      grime=0.6, peel=0.3, micro="stipple"),
    "Bore": dict(base=(0.008, 0.008, 0.008), rough=(0.85, 0.95), metal=0.0,
                 wear_col=(0.008, 0.008, 0.008), wear_rough=0.9, wear=0.0, grime=0.0,
                 peel=0.0),
    **pso1_marks.FINISHES,
    **day_scope_marks.FINISHES,
    **scope_3x9_marks.FINISHES,
    **scope_10x_marks.FINISHES,
    **m203_marks.FINISHES,
}

# Object properties the finishes read: how much hands rub a part, and which can it is.
PROPERTIES = {"_SightM68": {"rub": 0.5}, "_M68Riser": {"rub": 0.4},
              "_Scope4x24": {"rub": 0.5}, "_Scope4x24Rings": {"rub": 0.4},
              "_RifleCan": {"rub": 0.5, "can": 1}, "_PistolCan": {"rub": 0.5, "can": 2},
              "_PistolThread": {"rub": 0.3}, "_Foregrip": {"rub": 0.7},
              "_ForegripClamp": {"rub": 0.5}, **pso1_marks.PROPERTIES,
              **day_scope_marks.PROPERTIES}
PROPERTIES.update(scope_3x9_marks.PROPERTIES)
PROPERTIES.update(scope_10x_marks.PROPERTIES)
PROPERTIES.update(m203_marks.PROPERTIES)
SOOT = (0.008, 0.0075, 0.007)
MARKS = {}


def _decals():
    from .cans import PistolCan, RifleCan
    if not MARKS:
        for on, can, name, text in ((1, RifleCan, "Rifle", "CAL. 7.62 MM  /  5.56 MM"),
                                    (2, PistolCan, "Pistol", "CAL. 9 MM  /  .45")):
            d = marks.Decal("ATT_Marks" + name, (-can.LENGTH + mm(20.0), mm(-6.0), mm(70.0),
                                                 mm(12.0)))
            x = -can.LENGTH + mm(55.0)
            d.text([text], x, mm(3.6), height=mm(2.6))
            d.text(["SN 004127"], x, mm(-0.6), height=mm(2.0))
            MARKS[on] = (d, can.R)
    return MARKS


def _marked(g, co, above=0.0):
    xyz = marks.xyz(g, co)
    r = kit.radius(g, co)
    total = None
    for on, (decal, can_r) in _decals().items():
        arc = g.math("MULTIPLY", g.math("ARCTAN2", xyz["Z"], xyz["X"]), can_r)
        if above:
            arc = g.math("ADD", arc, above)
        gate = g.math("MULTIPLY", g.ramp(r, can_r - mm(0.4), can_r - mm(0.2)),
                      kit.band(g, g.attr("can"), on - 0.3, on + 0.3, 0.1))
        one = marks.project(g, decal, xyz["Y"], arc, gate)
        total = one if total is None else g.math("ADD", total, one, clamp=True)
    return total


def _can(g, co, m, col, rough, wear):
    from .cans import PistolCan, RifleCan
    mark = _marked(g, co)
    lip = marks.lip(g, mark, _marked(g, co, marks.LIP_OFFSET))
    y = marks.xyz(g, co)["Y"]
    length = g.mixf(g.ramp(g.attr("can"), 1.4, 1.6), RifleCan.LENGTH, PistolCan.LENGTH)
    front = g.math("SUBTRACT", 1.0, g.ramp(g.math("ADD", y, length), mm(0.5), mm(9.0)))
    soot = g.math("MULTIPLY", front, g.math("ADD", 0.5, g.math("MULTIPLY", g.noise(co, 300.0),
                                                               0.5)), clamp=True)
    col = g.mixc(g.math("MULTIPLY", soot, 0.7), col, SOOT)

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.7), col, marks.ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.5), col, marks.LIP)
        return col, g.mixf(mark, rough, marks.ENGRAVED_ROUGH), metal
    return col, rough, wear, paint


def _can_height(g, co):
    return g.math("MULTIPLY", _marked(g, co), -0.6)


EXTRAS = {"CanBlack": _can, **pso1_marks.EXTRAS, **day_scope_marks.EXTRAS}
EXTRAS.update(scope_3x9_marks.EXTRAS)
EXTRAS.update(scope_10x_marks.EXTRAS)
EXTRAS.update(m203_marks.EXTRAS)
HEIGHTS = {"CanBlack": _can_height, **pso1_marks.HEIGHTS, **day_scope_marks.HEIGHTS}
HEIGHTS.update(scope_10x_marks.HEIGHTS)
HEIGHTS.update(m203_marks.HEIGHTS)


def material(finish):
    return PREFIX + "_" + finish


def sources():
    MARKS.clear()
    pso1_marks.clear()
    day_scope_marks.clear()
    scope_3x9_marks.clear()
    scope_10x_marks.clear()
    m203_marks.clear()
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def images():
    return [d.name for d, _ in MARKS.values()] + pso1_marks.images() + day_scope_marks.images() + scope_3x9_marks.images() + scope_10x_marks.images() + m203_marks.images()


def set_properties():
    import bpy
    for ob in bpy.data.objects:
        for suffix, props in PROPERTIES.items():
            if ob.name.endswith(suffix) and not ob.name.startswith("CUT_"):
                for k, v in props.items():
                    ob[k] = v
