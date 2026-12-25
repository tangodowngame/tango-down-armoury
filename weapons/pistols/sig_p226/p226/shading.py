import bpy

from weapon_kit import engraving
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.pistol import surfaces

from . import markings
from .frame import PREFIX, Y, Z, mm

BLACK = kit.FINISHES["Steel"]
FINISHES = {
    # the slide is blued carbon steel, a shade greyer than the frame's black anodising
    "SlideBlack": dict(BLACK, base=(0.025, 0.0252, 0.0262), rough=(0.46, 0.58), wear=0.7, peel=0.3,
                       micro="mottle"),
    "Barrel": dict(BLACK, base=(0.034, 0.0345, 0.036), rough=(0.32, 0.44), metal=0.3, wear=0.6, peel=0.1,
                   micro="fine"),
    "FrameBlack": dict(BLACK, base=(0.0180, 0.0186, 0.0205), rough=(0.50, 0.62), wear=0.5, peel=0.3,
                       micro="mottle"),
    "ControlBlack": dict(BLACK, base=(0.024, 0.0245, 0.026), rough=(0.40, 0.52), wear=0.8, peel=0.2,
                         micro="fine"),
    "GripPlastic": dict(kit.FINISHES["Polymer"], base=(0.0150, 0.0148, 0.0150), rough=(0.44, 0.56)),
    "Magazine": dict(kit.FINISHES["MagSteel"], rough=(0.34, 0.46)),
    "Brass": dict(base=(0.55, 0.38, 0.12), rough=(0.26, 0.40), metal=1.0, wear_col=(0.66, 0.48, 0.20),
                  wear_rough=0.2, wear=0.3, grime=0.5, peel=0.1),
    "Copper": dict(base=(0.50, 0.24, 0.12), rough=(0.28, 0.42), metal=1.0, wear_col=(0.60, 0.32, 0.18),
                   wear_rough=0.22, wear=0.3, grime=0.5, peel=0.1),
}
SLIDE, BARREL, FRAME, STEEL, GRIP, MAGAZINE, BRASS, COPPER = (PREFIX + "_" + n for n in FINISHES)

WHITE = (0.72, 0.72, 0.69)
FRONT_DOT, DOT_R = ((0.0, Z(39)),), mm(1.0)
BAR = (mm(0.85), Z(52), Z(42.5))
CHEQUER = (mm(1.85), mm(2.05))
RIB_PITCH = mm(0.95)
STRAP, GUARD_FRONT, BACK_STRAP = (Z(790), Z(545)), (Z(474), Z(350)), (Z(850), Z(640))

GUARD_REAR = (Y(520), Y(540))

ENGRAVING = engraving.Engraving(markings.decal, mm(11.7), -1.0)


def _bar(g, co):
    """The white bar under the rear sight's notch, which the front dot stands on."""
    w, n = marks.world(g, co), marks.normal(g)
    half, z0, z1 = BAR
    across = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", w["X"]), half - mm(0.05), half + mm(0.05)))
    bar = g.math("MULTIPLY", across, kit.band(g, w["Z"], z0, z1, mm(0.1)))
    return g.math("MULTIPLY", g.math("MULTIPLY", bar, g.ramp(n["Y"], 0.6, 0.8)), g.attr("rear_bar"))


def _slide(g, co, m, col, rough, wear):
    col, rough, wear, engrave = ENGRAVING.paint(g, co, m, col, rough, wear)
    white = g.math("MAXIMUM", surfaces.sight_dots(g, co, FRONT_DOT, DOT_R, prop="front_dot"), _bar(g, co))

    def paint(col, rough, metal):
        col, rough, metal = engrave(col, rough, metal)
        return g.mixc(white, col, WHITE), g.mixf(white, rough, 0.5), g.mixf(white, metal, 0.0)
    return col, rough, wear, paint


def _frame_height(g, co):
    ahead = g.math("SUBTRACT", 1.0, g.ramp(marks.world(g, co)["Y"], *GUARD_REAR))
    ribs = g.math("ADD", surfaces.cross_ribs(g, co, *STRAP, RIB_PITCH, -1),
                  g.math("MULTIPLY", surfaces.cross_ribs(g, co, *GUARD_FRONT, RIB_PITCH, -1), ahead))
    return g.math("ADD", ENGRAVING.height(g, co), g.math("MULTIPLY", ribs, -0.7))


def _panel(g, co, channel):
    w, n = marks.world(g, co), marks.normal(g)
    total = 0.0
    for side, s in engraving.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        gate = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.3, 0.5)
        total = g.math("ADD", marks.project(g, markings.panel(side), u, w["Z"], gate, channel), total)
    return total


def _field(g, co):
    return g.math("MULTIPLY", _panel(g, co, "Green"), g.math("SUBTRACT", 1.0, _panel(g, co, "Blue")),
                  clamp=True)


def _points(g, co):
    w = marks.world(g, co)
    return surfaces.diamonds(g, w["Y"], w["Z"], *CHEQUER)


def _grip(g, co, m, col, rough, wear):
    points = _points(g, co)
    low = g.math("MULTIPLY", _field(g, co), g.math("SUBTRACT", 1.0, g.ramp(points, 0.05, 0.4)))
    tips = g.math("MULTIPLY", _field(g, co), g.ramp(points, 0.6, 0.9))
    col = g.mixc(g.math("MULTIPLY", tips, 0.5), g.mixc(g.math("MULTIPLY", low, 0.7), col, (0.006, 0.006, 0.006)),
                 (0.032, 0.032, 0.031))
    return col, g.mixf(low, rough, 0.8), wear, None


def _grip_height(g, co):
    field = _field(g, co)
    raised = g.math("MULTIPLY", field, g.math("SUBTRACT", g.math("MULTIPLY", _points(g, co), 1.7), 1.2))
    ribs = surfaces.cross_ribs(g, co, *BACK_STRAP, RIB_PITCH, 1)
    return g.math("ADD", raised, g.math("MULTIPLY", ribs, g.math("MULTIPLY", g.math("SUBTRACT", 1.0, field), -0.6)))


EXTRAS = {"SlideBlack": _slide, "FrameBlack": ENGRAVING.paint, "GripPlastic": _grip}
HEIGHTS = {"SlideBlack": ENGRAVING.height, "FrameBlack": _frame_height, "GripPlastic": _grip_height}
RUB = {"Slide": 0.8, "FrontSight": 0.6, "RearSight": 0.7, "Barrel": 0.6, "Frame": 0.6, "Hammer": 0.9,
       "Trigger": 0.9, "Decocker": 0.9, "SlideCatch": 0.9, "TakedownLever": 0.7, "MagazineCatch": 0.8,
       "GripLeft": 0.5, "GripRight": 0.5, "GripScrews": 0.8, "Pins": 0.6, "Magazine": 0.7, "Floorplate": 0.8}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    def put(name, prop, value=1.0):
        bpy.data.objects[PREFIX + "_" + name][prop] = value
    for name, rub in RUB.items():
        put(name, "rub", rub)
    for name in ("Slide", "Frame"):
        put(name, "markings")
    for name in ("Frame", "GripLeft", "GripRight"):
        put(name, "cross_ribs")
    put("FrontSight", "front_dot")
    put("RearSight", "rear_bar")
