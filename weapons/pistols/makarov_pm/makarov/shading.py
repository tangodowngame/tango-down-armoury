import bpy
import numpy as np

from weapon_kit import shading as kit

from .frame import P, mm

PREFIX = "MAK"

FINISHES = {
    "Blued": dict(base=(0.040, 0.041, 0.046), rough=(0.25, 0.38), metal=0.85,
                  wear_col=(0.20, 0.20, 0.21), wear_rough=0.25, wear=0.35,
                  grime=0.5, peel=0.1, micro="fine"),
    "Bakelite": dict(base=(0.112, 0.019, 0.011), rough=(0.18, 0.32), metal=0.0,
                     wear_col=(0.20, 0.050, 0.030), wear_rough=0.18, wear=0.4,
                     grime=0.6, peel=0.15, micro="mottle"),
    "Bore": dict(base=(0.008, 0.008, 0.008), rough=(0.85, 0.95), metal=0.0,
                 wear_col=(0.008, 0.008, 0.008), wear_rough=0.9, wear=0.0, grime=0.0,
                 peel=0.0),
}


FIELD = [(160, 845), (250, 800), (330, 788), (450, 790), (560, 806), (640, 832), (628, 1000),
         (606, 1150), (588, 1300), (570, 1430), (552, 1508), (110, 1508), (60, 1440),
         (48, 1300), (62, 1150), (95, 1000), (125, 900)]
FIELD_NAME = "MAK_GripField"
FIELD_PX = mm(0.1)
CHEQUER = mm(1.3)
CHEQUER_DEPTH = 0.9


def _inside(poly, xs, ys):
    inside = np.zeros(xs.shape, bool)
    n = len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % n]
        crosses = (y0 > ys) != (y1 > ys)
        with np.errstate(divide="ignore", invalid="ignore"):
            at = x0 + (ys - y0) * (x1 - x0) / (y1 - y0)
        inside ^= crosses & (xs < at)
    return inside


def field_window():
    ys, zs = zip(*(P(c, r) for c, r in FIELD))
    return (min(ys) - mm(1.0), min(zs) - mm(1.0), max(ys) - min(ys) + mm(2.0),
            max(zs) - min(zs) + mm(2.0))


def field_image():
    img = bpy.data.images.get(FIELD_NAME)
    if img is not None:
        return img
    from . import grip
    u0, v0, w, h = field_window()
    nx, ny = int(w / FIELD_PX), int(h / FIELD_PX)
    us, vs = np.meshgrid(u0 + (np.arange(nx) + 0.5) * FIELD_PX,
                         v0 + (np.arange(ny) + 0.5) * FIELD_PX)
    mask = _inside([P(c, r) for c, r in FIELD], us, vs)
    sy, sz = P(*grip.STAR)
    mask &= np.hypot(us - sy, vs - sz) > grip.RING_R + mm(0.8)
    img = bpy.data.images.new(FIELD_NAME, nx, ny, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    rgba = np.ones((ny, nx, 4), np.float32)
    rgba[..., 0] = rgba[..., 1] = rgba[..., 2] = mask.astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    return img


def _world(g, co):
    info = g.node("ShaderNodeObjectInfo")
    add = g.node("ShaderNodeVectorMath", operation="ADD")
    g.put(add.inputs[0], co)
    g.put(add.inputs[1], info.outputs["Location"])
    return g.node("ShaderNodeSeparateXYZ", {"Vector": add.outputs[0]}).outputs


def _field(g, co):
    w = _world(g, co)
    u0, v0, uw, vh = field_window()
    uu = g.math("DIVIDE", g.math("SUBTRACT", w["Y"], u0), uw)
    vv = g.math("DIVIDE", g.math("SUBTRACT", w["Z"], v0), vh)
    vec = g.node("ShaderNodeCombineXYZ", {"X": uu, "Y": vv, "Z": 0.0})
    tex = g.node("ShaderNodeTexImage", {"Vector": vec.outputs[0]}, image=field_image(),
                 extension="CLIP", interpolation="Linear")
    geo = g.node("ShaderNodeNewGeometry")
    n = g.node("ShaderNodeSeparateXYZ", {"Vector": geo.outputs["Normal"]}).outputs
    side = g.ramp(g.math("ABSOLUTE", n["X"]), 0.8, 0.95)
    return g.math("MULTIPLY", tex.outputs["Color"], side)


def _pyramids(g, co):
    w = _world(g, co)
    k = 1.0 / (CHEQUER * 2 ** 0.5)
    a = g.math("MULTIPLY", g.math("ADD", w["Y"], w["Z"]), k)
    b = g.math("MULTIPLY", g.math("SUBTRACT", w["Y"], w["Z"]), k)
    da = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", a), 0.5))
    db = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("FRACT", b), 0.5))
    return g.math("SUBTRACT", 1.0, g.math("MULTIPLY", g.math("MAXIMUM", da, db), 2.0))


def _bakelite(g, co, m, col, rough, wear):
    field = _field(g, co)
    groove = g.math("MULTIPLY", field, g.math("SUBTRACT", 1.0, _pyramids(g, co)))
    col = g.mixc(g.math("MULTIPLY", groove, 0.5), col, (0.050, 0.009, 0.006))
    rough = g.mixf(g.math("MULTIPLY", groove, 0.6), rough, 0.55)
    return col, rough, wear, None


def _bakelite_height(g, co):
    return g.math("MULTIPLY", g.math("MULTIPLY", _field(g, co), _pyramids(g, co)),
                  CHEQUER_DEPTH)


EXTRAS = {"Bakelite": _bakelite}
HEIGHTS = {"Bakelite": _bakelite_height}


def sources():
    return kit.sources(PREFIX, FINISHES, EXTRAS, HEIGHTS)


PROPERTIES = {
    "MAK_Slide": {"rub": 0.9}, "MAK_Frame": {"rub": 0.7}, "MAK_TriggerGuard": {"rub": 0.8},
    "MAK_Trigger": {"rub": 0.8}, "MAK_Hammer": {"rub": 0.9}, "MAK_Safety": {"rub": 1.0},
    "MAK_SlideStop": {"rub": 0.7}, "MAK_MagCatch": {"rub": 0.8}, "MAK_Lanyard": {"rub": 0.6},
    "MAK_Barrel": {"rub": 0.4}, "MAK_RearSight": {"rub": 0.6}, "MAK_Magazine": {"rub": 0.7},
    "MAK_Grip": {"rub": 0.7},
}


def set_properties():
    for name, props in PROPERTIES.items():
        ob = bpy.data.objects.get(name)
        if ob is not None:
            for k, v in props.items():
                ob[k] = v


def names():
    return kit.names(PREFIX, FINISHES)


def material(finish):
    return PREFIX + "_" + finish
