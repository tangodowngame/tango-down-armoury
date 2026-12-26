import math

from weapon_kit import shading as kit
from weapon_kit import wear as thin
from weapon_kit.markings import (ENGRAVE, ENGRAVED, ENGRAVED_ROUGH, LIP, LIP_OFFSET,
                                 lip as _lip, normal as _normal, project as _project,
                                 world as _world, xyz as _xyz)

from . import kac_qd, markings, torch
from .frame import mm

PREFIX = "M4"

FINISHES = {
    "Anodised": dict(base=(0.035, 0.036, 0.038), rough=(0.40, 0.55), metal=0.0,
                     wear_col=(0.30, 0.30, 0.31), wear_rough=0.32, wear=0.55,
                     grime=0.5, peel=0.15, micro="fine"),
    "Parkerised": dict(base=(0.046, 0.048, 0.045), rough=(0.62, 0.80), metal=0.3,
                       wear_col=(0.11, 0.11, 0.112), wear_rough=0.40, wear=0.5,
                       grime=0.6, peel=0.2, micro="mottle"),
    "Steel": dict(base=(0.09, 0.09, 0.09), rough=(0.50, 0.66), metal=0.4,
                  wear_col=(0.16, 0.16, 0.165), wear_rough=0.34, wear=0.5,
                  grime=0.6, peel=0.2, micro="mottle"),
    "Polymer": dict(base=(0.025, 0.025, 0.025), rough=(0.60, 0.78), metal=0.0,
                    wear_col=(0.075, 0.073, 0.070), wear_rough=0.48, wear=0.5,
                    grime=0.6, peel=0.25, micro="fine"),
    "Coated": dict(base=(0.010, 0.0105, 0.0115), rough=(0.32, 0.43), metal=0.0,
                   wear_col=(0.11, 0.11, 0.115), wear_rough=0.30, wear=0.5,
                   grime=0.3, peel=0.15, micro="fine"),
    "Bore": dict(base=(0.008, 0.008, 0.008), rough=(0.85, 0.95), metal=0.0,
                 wear_col=(0.008, 0.008, 0.008), wear_rough=0.9, wear=0.0, grime=0.0,
                 peel=0.0),
    "Rubber": dict(base=(0.018, 0.018, 0.018), rough=(0.80, 0.92), metal=0.0,
                   wear_col=(0.03, 0.03, 0.03), wear_rough=0.7, wear=0.3,
                   grime=0.5, peel=0.2, micro="stipple"),
    "Lens": dict(base=(0.05, 0.09, 0.12), rough=(0.03, 0.06), metal=0.0,
                 wear_col=(0.05, 0.09, 0.12), wear_rough=0.05, wear=0.0, grime=0.0,
                 peel=0.0),
    "Clear": dict(base=(0.20, 0.22, 0.24), rough=(0.10, 0.20), metal=0.0,
                  wear_col=(0.22, 0.24, 0.26), wear_rough=0.2, wear=0.1, grime=0.3,
                  peel=0.0),
    "KACBlack": dict(base=(0.028, 0.028, 0.029), rough=(0.60, 0.76), metal=0.0,
                     wear_col=(0.08, 0.08, 0.082), wear_rough=0.45, wear=0.5,
                     grime=0.5, peel=0.2, micro="mottle"),
}

SELECTOR_FILL = (0.15, 0.15, 0.145)
CHEQUER = mm(2.4)


def _receiver_marks(g, co, channel="Red", above=0.0):
    w = _world(g, co)
    z = g.math("ADD", w["Z"], above) if above else w["Z"]
    n = _normal(g)
    on = g.ramp(g.attr("markings"), 0.4, 0.6)
    skin = g.mixf(g.ramp(g.attr("markings"), 1.4, 1.6), mm(14.9), mm(9.5))
    outer_l = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", w["X"], skin), mm(-0.3), mm(0.3)), on)
    outer_r = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", g.math("SUBTRACT", 0.0, w["X"]), skin),
                                        mm(-0.3), mm(0.3)), on)
    m16 = g.ramp(g.attr("m16"), 0.4, 0.6)
    m16a2 = g.ramp(g.attr("m16"), 1.4, 1.6)
    m733 = g.ramp(g.attr("m16"), 2.4, 2.6)

    def side(name, y, gate):
        def mark(rifle):
            return _project(g, markings.decal(name + rifle), y, z, gate, channel)
        # the 733's right side is plain
        own = mark("_m733") if name == "left" else 0.0
        return g.mixf(m733, g.mixf(m16a2, g.mixf(m16, mark(""), mark("_m16")), mark("_m16a2")),
                      own)
    left = side("left", w["Y"], g.math("MULTIPLY", g.ramp(n["X"], 0.7, 0.85), outer_l))
    right = side("right", g.math("SUBTRACT", 0.0, w["Y"]),
                 g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", 0.0, n["X"]), 0.7, 0.85),
                        outer_r))
    return g.math("ADD", left, right, clamp=True)


def _anodised(g, co, m, col, rough, wear):
    w = _world(g, co)
    mark = _receiver_marks(g, co)
    flare = g.math("MULTIPLY", g.math("SUBTRACT", 1.0, g.ramp(w["Z"], mm(-6.0), mm(2.0))),
                   kit.band(g, w["Y"], mm(-162.0), mm(-68.0), mm(4.0)))
    latch = g.math("MULTIPLY", g.ramp(w["Y"], mm(14.0), mm(22.0)),
                   g.ramp(w["Z"], mm(78.0), mm(80.0)))
    zone = g.math("MAXIMUM", kit.handled(g, 0.45), g.math("MAXIMUM", flare, latch))
    wear = kit.zone_wear(g, co, m, wear, zone, 0.9)
    even = g.ramp(g.attr("even_wear"), 0.4, 0.6)
    line = thin.edges(g, co, m, level=0.4)
    wear, m["rub"] = g.mixf(even, wear, line), g.mixf(even, m["rub"], line)
    lip = _lip(g, mark, _receiver_marks(g, co, above=LIP_OFFSET))
    kept = g.math("SUBTRACT", 1.0, g.ramp(g.noise(co, 900.0, detail=4.0), 0.45, 0.62))
    filled = g.math("MULTIPLY", _receiver_marks(g, co, "Green"), kept)

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.8), col, ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.6), col, LIP)
        col = g.mixc(g.math("MULTIPLY", filled, 0.5), col, SELECTOR_FILL)
        return col, g.mixf(mark, rough, ENGRAVED_ROUGH), metal
    return col, rough, wear, paint


def _anodised_height(g, co):
    mark = _receiver_marks(g, co)
    xyz = _xyz(g, co)
    n = _normal(g)
    angle = g.math("ARCTAN2", xyz["Z"], xyz["X"])
    k = kit.knurl(g, angle, xyz["Y"], 40.0, mm(2.0))
    body = kit.band(g, xyz["Y"], -torch.LENGTH / 2 + mm(26.0), torch.LENGTH / 2 - mm(14.0),
                 mm(0.5))
    side = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", n["Y"]), 0.6, 0.8))
    knurl = g.math("MULTIPLY", g.math("MULTIPLY", k, g.math("MULTIPLY", body, side)),
                   g.math("MULTIPLY", g.ramp(g.attr("knurl"), 0.4, 0.6), 0.12))
    return g.math("SUBTRACT", knurl, g.math("MULTIPLY", mark, ENGRAVE))


def _coated(g, co, m, col, rough, wear):
    """The early stock's black coating, worn to a thin line along its edges."""
    wear = m["rub"] = thin.edges(g, co, m, level=0.45)
    return col, rough, wear, None


def _polymer(g, co, m, col, rough, wear):
    w = _world(g, co)
    rough = g.math("ADD", rough, g.math("MULTIPLY", _stipple(g, co), 0.06))
    y = g.math("ADD", w["Y"], g.attr("wear_shift"))
    front = g.math("SUBTRACT", 1.0, g.ramp(y, mm(-322.0), mm(-312.0)))
    butt = g.ramp(y, mm(232.0), mm(242.0))
    toe = g.math("MULTIPLY", g.ramp(y, mm(200.0), mm(215.0)),
                 g.math("SUBTRACT", 1.0, g.ramp(w["Z"], mm(-30.0), mm(-20.0))))
    zone = g.math("MAXIMUM", kit.handled(g, 0.35),
                  g.math("MAXIMUM", front, g.math("ADD", butt, toe, clamp=True)))
    wear = kit.zone_wear(g, co, m, wear, zone, 0.8)
    return col, rough, wear, None


def _stipple(g, co):
    w = _world(g, co)
    n = _normal(g)
    sides = g.ramp(g.math("ABSOLUTE", n["X"]), 0.45, 0.65)
    below = g.math("SUBTRACT", 1.0, g.ramp(w["Z"], mm(-16.0), mm(-12.0)))
    return g.math("MULTIPLY", g.math("MULTIPLY", sides, below), g.ramp(g.attr("stipple"), 0.4, 0.6))


def _polymer_height(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 1900.0, "Randomness": 0.6},
                   feature="SMOOTH_F1").outputs["Distance"]
    grain = g.math("MULTIPLY", g.math("SUBTRACT", 0.25, cells),
                   g.math("MULTIPLY", _stipple(g, co), 1.4))
    return g.math("ADD", grain, _chequer(g, co))


def _chequer(g, co):
    """The butt plate's diamonds, on its rear face only."""
    xyz = _xyz(g, co)
    a = g.math("MULTIPLY", g.math("ADD", xyz["X"], xyz["Z"]), math.pi / CHEQUER)
    b = g.math("MULTIPLY", g.math("SUBTRACT", xyz["X"], xyz["Z"]), math.pi / CHEQUER)
    ridge = g.math("MULTIPLY", g.math("ABSOLUTE", g.math("SINE", a)),
                   g.math("ABSOLUTE", g.math("SINE", b)))
    gate = g.math("MULTIPLY", g.ramp(_normal(g)["Y"], 0.90, 0.97),
                  g.ramp(g.attr("chequer"), 0.4, 0.6))
    return g.math("MULTIPLY", g.math("MULTIPLY", ridge, gate), 1.6)


def _kac_marks(g, co, above=0.0):
    xyz = _xyz(g, co)
    arc = g.math("MULTIPLY", g.math("ARCTAN2", xyz["Z"], xyz["X"]), markings.CAN_R)
    if above:
        arc = g.math("ADD", arc, above)
    r = kit.radius(g, co)
    outer = g.ramp(r, markings.CAN_R - mm(0.3), markings.CAN_R - mm(0.1))
    gate = g.math("MULTIPLY", outer, g.ramp(g.attr("kac"), 0.4, 0.6))
    return _project(g, markings.decal("kac"), xyz["Y"], arc, gate)


def _kac(g, co, m, col, rough, wear):
    mark = _kac_marks(g, co)
    lip = _lip(g, mark, _kac_marks(g, co, LIP_OFFSET))
    xyz = _xyz(g, co)
    front = g.math("SUBTRACT", 1.0, g.ramp(xyz["Y"], mm(1.0), kac_qd.CAP * 0.4))
    soot = g.math("MULTIPLY", g.math("MULTIPLY", front, g.ramp(g.attr("cap"), 0.4, 0.6)),
                  g.math("ADD", 0.5, g.math("MULTIPLY", g.noise(co, 300.0), 0.5)), clamp=True)
    col = g.mixc(g.math("MULTIPLY", soot, 0.7), col, (0.008, 0.0075, 0.007))

    def paint(col, rough, metal):
        col = g.mixc(g.math("MULTIPLY", mark, 0.7), col, ENGRAVED)
        col = g.mixc(g.math("MULTIPLY", lip, 0.5), col, LIP)
        return col, g.mixf(mark, rough, ENGRAVED_ROUGH), metal
    return col, rough, wear, paint


def _kac_height(g, co):
    xyz = _xyz(g, co)
    on = g.ramp(g.attr("kac"), 0.4, 0.6)
    turning = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", xyz["Y"], 2 * math.pi / mm(0.25))),
                     0.05)
    angle = g.math("ARCTAN2", xyz["Z"], xyz["X"])
    k = kit.knurl(g, angle, xyz["Y"], 64.0, mm(1.8))
    collar = g.math("MULTIPLY", kit.band(g, xyz["Y"], mm(-20.0), mm(-2.6), mm(0.3)),
                    g.ramp(kit.radius(g, co), mm(18.2), mm(18.35)))
    height = g.math("ADD", turning, g.math("MULTIPLY", g.math("MULTIPLY", k, collar), 0.5))
    height = g.math("SUBTRACT", height, g.math("MULTIPLY", _kac_marks(g, co), 0.5))
    return g.math("MULTIPLY", height, on)


EXTRAS = {"Anodised": _anodised, "Coated": _coated, "Polymer": _polymer, "KACBlack": _kac}
HEIGHTS = {"Anodised": _anodised_height, "Polymer": _polymer_height, "KACBlack": _kac_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


PROPERTIES = {
    "M4_Lower": {"rub": 0.8, "markings": 1}, "M4_Upper": {"rub": 0.6, "markings": 2},
    "M4_Rail": {"rub": 0.5}, "M4_ChargingHandle": {"rub": 1.0}, "M4_TriggerGuard": {"rub": 0.7},
    "M4_BoltCatch": {"rub": 0.8}, "M4_MagRelease": {"rub": 0.9}, "M4_Selector": {"rub": 1.0},
    "M4_Trigger": {"rub": 0.6}, "M4_ForwardAssist": {"rub": 0.9},
    "M4_PortCover": {"rub": 0.5}, "M4_Grip": {"rub": 0.7, "stipple": 1},
    "M4_HandguardTop": {"rub": 0.7}, "M4_HandguardBottom": {"rub": 0.8},
    "M4_StockSlide": {"rub": 0.8}, "M4_ReceiverExtension": {"rub": 0.6},
    "M4_Barrel": {"rub": 0.3}, "M4_FrontSightBase": {"rub": 0.6}, "M4_FlashHider": {"rub": 0.4},
    "M4_CarryHandle": {"rub": 0.8}, "M4_CarryHandleKnobs": {"rub": 0.9},
    "M4_M68Mount": {"rub": 0.6},
    "M4_KACCan": {"rub": 0.4, "kac": 1}, "M4_KACCap": {"rub": 0.4, "kac": 1, "cap": 1},
    "M16_M203Cover": {"rub": 0.7}, "M4_KACHider": {"rub": 0.3}, "M4_Torch": {"rub": 0.8, "knurl": 1},
    "M4_TorchClamp": {"rub": 0.6},
    "M16_Lower": {"rub": 0.8, "markings": 1, "m16": 1}, "M16_Barrel": {"rub": 0.3},
    "M16_FlashHider": {"rub": 0.4}, "M16_FrontSightBase": {"rub": 0.6},
    "M16_HandguardCap": {"rub": 0.4}, "M16_BarrelNut": {"rub": 0.5},
    "M16_HandguardTop": {"rub": 0.7, "wear_shift": mm(139.7)},
    "M16_HandguardBottom": {"rub": 0.8, "wear_shift": mm(139.7)},
    "M16_Stock": {"rub": 0.7, "wear_shift": mm(-71.5)},
    "M16_ButtPlate": {"rub": 0.8, "wear_shift": mm(-71.5), "chequer": 1},
    "M16A2_Lower": {"rub": 0.8, "markings": 1, "m16": 2},
    "M16A2_Upper": {"rub": 0.6, "markings": 2, "m16": 2}, "M16A2_RearSight": {"rub": 0.9},
    "M16A2_Trigger": {"rub": 0.6}, "M16A2_PortCover": {"rub": 0.5},
    "M16A2_ChargingHandle": {"rub": 1.0}, "M16A2_BarrelNut": {"rub": 0.5},
    "M16A2_HandguardCap": {"rub": 0.4},
    "M733_Lower": {"rub": 0.8, "markings": 1, "m16": 3, "even_wear": 1},
    "M733_Upper": {"rub": 0.6, "even_wear": 1}, "M733_PortCover": {"rub": 0.5, "even_wear": 1},
    "M733_RearSight": {"rub": 0.9}, "M733_Barrel": {"rub": 0.3},
    "M733_FlashHider": {"rub": 0.4}, "M733_HandguardCap": {"rub": 0.4},
    "M733_HandguardTop": {"rub": 0.7}, "M733_HandguardBottom": {"rub": 0.8},
    "M733_Tube": {"rub": 0.6}, "M733_StockSlide": {"rub": 0.8}, "M733_StockLatch": {"rub": 0.9},
    "M16_ButtScrews": {"rub": 0.6}, "M16_SlingSwivel": {"rub": 0.7},
}


def set_properties():
    import bpy
    for name, props in PROPERTIES.items():
        ob = bpy.data.objects.get(name)
        if ob is not None:
            for k, v in props.items():
                ob[k] = v
