"""Worn blue on the barrels, the action's steel rubbed bare and dull, and dark oiled walnut that is pale
where the stock was sawn off."""
import bpy

from weapon_kit import wear
from weapon_kit import markings as marks
from weapon_kit import shading as kit
from weapon_kit.mesh import Vector
from weapon_kit.pistol.surfaces import lattice
from weapon_kit.shotgun import surfaces

from . import furniture, markings
from .frame import MUZZLE_Y, PREFIX, P, mm

BLUE = dict(kit.FINISHES["Blued"], base=(0.0205, 0.0203, 0.0218), rough=(0.33, 0.43), metal=0.5, wear_col=(0.25, 0.247, 0.24), wear_rough=0.32,
            wear=0.7, grime=0.6, peel=0.06, micro="fine")
BARE = dict(kit.FINISHES["Blued"], base=(0.128, 0.122, 0.111), rough=(0.38, 0.48), metal=0.85, wear_col=(0.27, 0.262, 0.245), wear_rough=0.32,
            wear=0.6, grime=0.9, peel=0.06, micro="fine")
FINISHES = {
    "Blued": BLUE,
    "Action": BARE,
    "Dark": dict(BLUE, base=(0.0235, 0.0230, 0.0235), rough=(0.38, 0.48)),
    "Bright": dict(BARE, base=(0.20, 0.196, 0.188), rough=(0.34, 0.44)),
    "Trigger": dict(BARE, base=(0.180, 0.148, 0.096), rough=(0.34, 0.44)),
    "Wood": dict(base=(0.0560, 0.0262, 0.0108), rough=(0.50, 0.60), metal=0.0, wear_col=(0.105, 0.058, 0.032), wear_rough=0.55, wear=0.5, grime=0.7,
                 peel=0.05),
    "Brass": dict(kit.FINISHES["Brass"], base=(0.56, 0.40, 0.19), rough=(0.32, 0.44)),
    "Hull": dict(surfaces.HULL, base=(0.165, 0.0125, 0.0100)),
}
BLUED, ACTION, DARK, BRIGHT, TRIGGER, WOOD, BRASS, HULL = (PREFIX + "_" + n for n in FINISHES)

DEEP, FIGURE, PALE = (0.0170, 0.0080, 0.0045), (0.0270, 0.0128, 0.0068), (0.0840, 0.0425, 0.0185)
SAWN, SAWN_DARK = (0.124, 0.086, 0.056), (0.078, 0.051, 0.032)
LEAN = {"Handle": 0.36, "Forend": -0.06}  # how far the grain leans from the gun's length, in radians


def _worn(reach, level):
    def extra(g, co, m, col, rough, w):
        m["rub"] = wear.edges(g, co, m, reach, level)
        return col, rough, g.math("MULTIPLY", m["rub"], 0.95), None
    return extra


_edge, _small = _worn(mm(0.6), 0.9), _worn(mm(0.8), 0.8)


def _barrels(g, co, m, col, rough, w):
    """Old bright steel on the sawn end, with the hacksaw's lines across it."""
    col, rough, w, _ = _edge(g, co, m, col, rough, w)
    p, n = marks.world(g, co), marks.normal(g)
    cut = g.math("MULTIPLY", g.ramp(p["Y"], MUZZLE_Y + mm(0.45), MUZZLE_Y + mm(0.25)), g.ramp(g.math("MULTIPLY", n["Y"], -1.0), 0.6, 0.8))
    lines = g.noise(kit._stretched(g, co, (0.04, 1.0, 1.0)), 2600.0, detail=2.0)

    def paint(col, rough, metal):
        steel = g.mixc(lines, (0.105, 0.098, 0.088), (0.255, 0.245, 0.228))
        return g.mixc(cut, col, steel), g.mixf(cut, rough, 0.46), g.mixf(cut, metal, 0.9)
    return col, rough, w, paint


def _engraved(g, co):
    w, n = marks.world(g, co), marks.normal(g)
    cut = 0.0
    for side, s in markings.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        outer = g.ramp(g.math("MULTIPLY", w["X"], float(s)), mm(15), mm(17))  # not on the walls of the slot
        faces = g.math("MULTIPLY", outer, g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.7, 0.85))
        cut = g.math("ADD", cut, marks.project(g, markings.engraving(side), u, w["Z"], faces))
    return g.math("MULTIPLY", cut, g.attr("engraved"))


def _action(g, co, m, col, rough, w):
    """Dull steel, its engraving shallow and half filled with old oil."""
    col, rough, w, _ = _edge(g, co, m, col, rough, w)
    cut = _engraved(g, co)

    def paint(col, rough, metal):
        much = g.math("MULTIPLY", cut, 0.80)
        return g.mixc(much, col, (0.024, 0.0225, 0.020)), g.mixf(much, rough, 0.62), g.mixf(much, metal, 0.3)
    return col, rough, w, paint


def _action_height(g, co):
    return g.math("MULTIPLY", _engraved(g, co), -0.8)


def _grain(g, co):
    return g.node("ShaderNodeVectorRotate", {"Vector": co, "Angle": g.attr("lean")}, rotation_type="X_AXIS").outputs[0]


def _streaks(g, co, scale, freq, **kw):
    return g.noise(kit._stretched(g, co, scale), freq, **kw)


def _pores(g, along):
    return g.ramp(_streaks(g, along, (1.0, 0.030, 1.0), 1500.0, detail=2.0), 0.56, 0.70)


def _sawn(g, co):
    """1 on the wood behind the saw's line, where the varnish is gone."""
    top, foot = (Vector(P(*furniture.HANDLE[-1][k])) for k in (0, 1))
    back = furniture.behind(top, foot)
    p = marks.xyz(g, co)
    past = g.math("ADD", g.math("MULTIPLY", g.math("SUBTRACT", p["Y"], top.x), back.x), g.math("MULTIPLY", g.math("SUBTRACT", p["Z"], top.y), back.y))
    ragged = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 130.0, detail=3.0), 0.5), mm(1.6))
    return g.math("MULTIPLY", g.ramp(g.math("ADD", past, ragged), mm(0.7), mm(1.7)), g.attr("sawn"))


def _chequer(g, co):
    """How much of a face is chequered, and the height of its points from 0 to 1."""
    w, n = marks.world(g, co), marks.normal(g)
    panel, inner = 0.0, 0.0
    for side, s in markings.SIGN.items():
        u = w["Y"] if s > 0 else g.math("MULTIPLY", w["Y"], -1.0)
        faces = g.ramp(g.math("MULTIPLY", n["X"], float(s)), 0.30, 0.42)
        panel = g.math("ADD", panel, marks.project(g, markings.chequering(side), u, w["Z"], faces))
        inner = g.math("ADD", inner, marks.project(g, markings.chequering(side), u, w["Z"], faces, "Green"))
    points = lattice(g, w["Y"], w["Z"], (mm(1.45), mm(0.80)), (mm(1.45), -mm(0.80)))
    return panel, inner, points


def _wood(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(1.4), 0.45)
    along = _grain(g, co)

    def over(col, colour, much, how):
        return g.mixc(g.math("MULTIPLY", how, much), col, colour)
    field = _streaks(g, along, (1.0, 0.13, 1.0), 20.0, detail=1.5, rough=0.4)
    rings = g.math("SINE", g.math("MULTIPLY", field, 58.0))
    streaks = _streaks(g, along, (1.0, 0.032, 1.0), 340.0, detail=4.0, distortion=0.4)
    broad = _streaks(g, along, (1.0, 0.16, 1.0), 42.0, detail=2.0)
    col = over(col, FIGURE, 0.60, g.ramp(broad, 0.42, 0.66))
    col = over(col, DEEP, 0.42, g.math("MULTIPLY", g.ramp(rings, 0.40, 1.0), g.ramp(streaks, 0.30, 0.60)))
    col = over(col, PALE, 0.34, g.ramp(streaks, 0.50, 0.32))
    col = over(col, FIGURE, 0.50, g.ramp(streaks, 0.52, 0.70))
    pores = _pores(g, along)
    col = over(col, DEEP, 0.70, pores)
    panel, inner, points = _chequer(g, co)
    hollow = g.math("SUBTRACT", panel, g.math("MULTIPLY", inner, g.ramp(points, 0.10, 0.62)), clamp=True)
    col = over(col, FIGURE, 0.35, panel)
    col = over(col, DEEP, 0.80, hollow)
    rough = g.mixf(panel, rough, 0.64)
    sawn = _sawn(g, co)
    rasp = _streaks(g, co, (0.05, 1.0, 1.0), 1500.0, detail=2.0)

    def paint(col, rough, metal):
        raw = g.mixc(g.math("MULTIPLY", g.ramp(streaks, 0.40, 0.72), 0.30), SAWN, SAWN_DARK)
        raw = g.mixc(g.math("MULTIPLY", g.ramp(rings, 0.2, 1.0), 0.45), raw, SAWN_DARK)
        raw = g.mixc(g.math("MULTIPLY", pores, 0.30), raw, (0.055, 0.034, 0.021))
        raw = g.mixc(g.math("MULTIPLY", g.ramp(rasp, 0.50, 0.70), 0.30), raw, SAWN_DARK)
        return g.mixc(sawn, col, raw), g.mixf(sawn, rough, 0.80), 0.0
    return col, rough, g.math("MULTIPLY", m["rub"], 0.55), paint


def _wood_height(g, co):
    panel, inner, points = _chequer(g, co)
    cut = g.math("MULTIPLY", g.math("SUBTRACT", g.math("MULTIPLY", inner, g.ramp(points, 0.0, 0.8)), panel), 0.75)
    sawn = _sawn(g, co)
    rasp = g.math("MULTIPLY", _streaks(g, co, (0.05, 1.0, 1.0), 1500.0, detail=2.0), 0.35)
    along = _grain(g, co)
    pores = g.math("MULTIPLY", _pores(g, along), -0.14)
    return g.math("ADD", pores, g.mixf(sawn, cut, rasp))


def _thumbed(g, co):
    """Chequering on the lever's thumb piece, on the faces turned up."""
    p, n = marks.world(g, co), marks.normal(g)
    where = g.math("MULTIPLY", g.ramp(p["Y"], P(300.5, 30)[0], P(299.5, 30)[0]), g.ramp(n["Z"], 0.35, 0.6))
    return g.math("MULTIPLY", g.math("MULTIPLY", lattice(g, p["Y"], p["X"], (mm(0.9), mm(0.6)), (mm(0.9), -mm(0.6))), where),
                  g.math("MULTIPLY", g.attr("thumb"), 0.8))


EXTRAS = {"Blued": _barrels, "Action": _action, "Dark": _small, "Bright": _small, "Trigger": _small, "Wood": _wood}
HEIGHTS = {"Action": _action_height, "Wood": _wood_height, "Dark": _thumbed}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    for name, lean in LEAN.items():
        bpy.data.objects[PREFIX + "_" + name]["lean"] = lean
    bpy.data.objects[PREFIX + "_Handle"]["sawn"] = 1.0
    bpy.data.objects[PREFIX + "_TopLever"]["thumb"] = 1.0
    bpy.data.objects[PREFIX + "_Action"]["engraved"] = 1.0
