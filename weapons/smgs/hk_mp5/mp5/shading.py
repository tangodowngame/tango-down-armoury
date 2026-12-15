import bpy

from weapon_kit import shading as kit

PREFIX = "MP5"

OD_GREEN = (0.068, 0.066, 0.045)
SLING_PLATE = (0.2128, 0.0237, 0.0493, 0.0227)
SLING_DEPTH = (0.0159, 0.0021 / 0.1104)
RED_PAINT = (0.24, 0.024, 0.014)
WHITE_PAINT = (0.52, 0.51, 0.47)
PAINT_ROUGH = 0.55
ENGRAVE = 0.9


def _furniture(g, co, m, col, rough, wear):
    black = kit.FINISHES["Furniture"]["base"]
    rgb = g.node("ShaderNodeRGB", name="FurnitureColour", label="FurnitureColour")
    rgb.outputs[0].default_value = (*black, 1.0)
    tone = g.noise(co, 25.0, detail=3.0)
    col = g.mixc(g.math("MULTIPLY", g.math("SUBTRACT", tone, 0.5), 0.4), black,
                 (0.046, 0.045, 0.043))
    shift = g.node("ShaderNodeVectorMath", operation="SUBTRACT")
    g.put(shift.inputs[0], rgb.outputs[0])
    shift.inputs[1].default_value = black
    green = g.math("MULTIPLY", g.math("MINIMUM", g.attr("od"), 1.0),
                   g.math("SUBTRACT", 1.0, _sling_plate(g, co)))
    offset = g.node("ShaderNodeVectorMath", operation="SCALE")
    g.put(offset.inputs[0], shift.outputs[0])
    g.put(offset.inputs["Scale"], green)
    rough = g.math("ADD", rough, g.math("MULTIPLY", _stipple_amount(g, co), 0.06))
    mark = _markings(g, co)

    chipped = g.math("SUBTRACT", 1.0, g.ramp(g.noise(co, 1600.0, detail=4.0), 0.60, 0.66))

    def paint(col, rough, metal):
        red, white, _ = mark
        red = g.math("MULTIPLY", red, chipped)
        white = g.math("MULTIPLY", white, chipped)
        add = g.node("ShaderNodeVectorMath", operation="ADD")
        g.put(add.inputs[0], col)
        g.put(add.inputs[1], offset.outputs[0])
        col = g.mixc(red, add.outputs[0], RED_PAINT)
        col = g.mixc(white, col, WHITE_PAINT)
        cover = g.math("ADD", red, white, clamp=True)
        return col, g.mixf(cover, rough, PAINT_ROUGH), metal
    return col, rough, wear, paint


def _sling_plate(g, co):
    cy, cz, ry, rz = SLING_PLATE
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    dy = g.math("DIVIDE", g.math("SUBTRACT", xyz["Y"], cy), ry)
    dz = g.math("DIVIDE", g.math("SUBTRACT", xyz["Z"], cz), rz)
    r2 = g.math("ADD", g.math("MULTIPLY", dy, dy), g.math("MULTIPLY", dz, dz))
    inside = g.math("SUBTRACT", 1.0, g.ramp(r2, 0.97, 1.03))
    a, b = SLING_DEPTH
    depth = g.math("SUBTRACT", g.math("ADD", a, g.math("MULTIPLY", xyz["Y"], b)), xyz["X"])
    sunk = g.math("MULTIPLY", g.ramp(depth, 0.0003, 0.0006),
                  g.math("SUBTRACT", 1.0, g.ramp(depth, 0.0085, 0.009)))
    return g.math("MULTIPLY", inside, sunk)


def _mag(g, co, m, col, rough, wear):
    z = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs["Z"]
    lips = g.ramp(z, -0.012, 0.004)
    wear = g.math("MULTIPLY", wear, g.math("ADD", 1.0, g.math("MULTIPLY", lips, 1.5)),
                  clamp=True)
    rough = g.mixf(g.math("MULTIPLY", lips, 0.5), rough, 0.24)
    from . import frame, magazine
    floor = frame.MAG_BOTTOM_Z - magazine.ORIGIN[2]
    scuff = g.math("SUBTRACT", 1.0, g.ramp(z, floor + 0.004, floor + 0.012))
    wear = g.math("MULTIPLY", wear, g.math("ADD", 1.0, g.math("MULTIPLY", scuff, 1.5)),
                  clamp=True)
    return col, rough, wear, None


def _steel(g, co, m, col, rough, wear):
    from . import frame
    z = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs["Z"]
    top = g.ramp(z, frame.TUBE_Z + 0.004, frame.TUBE_Z + 0.010)
    wear = g.math("MULTIPLY", wear, g.math("ADD", 1.0, g.math("MULTIPLY", top, 1.2)),
                  clamp=True)
    return col, rough, wear, None


def _cerakote(g, co, m, col, rough, wear):
    from . import suppressor
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    front = g.math("SUBTRACT", 1.0, g.ramp(xyz["Y"], -suppressor.LENGTH + 0.002,
                                            -suppressor.LENGTH + 0.010))
    near_bore = g.math("SUBTRACT", 1.0, g.ramp(kit.radius(g, co), suppressor.BORE_R + 0.002,
                                               suppressor.R * 0.85))
    soot = g.math("MULTIPLY", g.math("MULTIPLY", front, near_bore),
                  g.math("ADD", 0.6, g.math("MULTIPLY", g.noise(co, 300.0), 0.6)), clamp=True)
    col = g.mixc(soot, col, (0.006, 0.0055, 0.005))
    rough = g.mixf(soot, rough, 0.88)
    col = g.mixc(g.math("MULTIPLY", g.math("MULTIPLY", front, near_bore), 0.3), col,
                 (0.022, 0.019, 0.016))
    return col, rough, wear, None


def _stipple_amount(g, co):
    z = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs["Z"]
    below = g.math("SUBTRACT", 1.0, g.ramp(z, -0.006, -0.002))
    s = g.attr("stipple")
    grip = g.math("MULTIPLY", g.ramp(s, 1.5, 1.6),
                  below)
    whole = g.math("SUBTRACT", g.ramp(s, 0.5, 0.6), g.ramp(s, 1.5, 1.6))
    return g.math("ADD", whole, grip, clamp=True)


def _furniture_height(g, co):
    cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 2800.0, "Randomness": 0.9},
                   feature="SMOOTH_F1").outputs["Distance"]
    grain = g.noise(co, 5000.0, detail=2.0)
    st = _stipple_amount(g, co)
    stipple = g.math("MULTIPLY", g.math("SUBTRACT", 0.0, cells), 0.55)
    height = g.mixf(st, g.math("MULTIPLY", grain, 0.08), stipple)
    red, white, ticks = _markings(g, co, ticks=True)
    strokes = g.math("ADD", g.math("ADD", red, white), ticks, clamp=True)
    return g.math("SUBTRACT", height, g.math("MULTIPLY", strokes, ENGRAVE))


def _cerakote_height(g, co):
    from . import suppressor
    grain = g.math("MULTIPLY", g.noise(co, 6000.0, detail=2.0), 0.12)
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    seam_y = -suppressor.LENGTH + 0.022
    seam = g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", g.math("SUBTRACT", xyz["Y"],
                                                                     seam_y)), 0.0002, 0.0006))
    angle = g.math("ARCTAN2", xyz["Z"], xyz["X"])
    knurl = kit.knurl(g, angle, xyz["Y"], 70.0, 0.0016)
    band = g.math("MULTIPLY", g.ramp(xyz["Y"], -0.030, -0.028),
                  g.math("SUBTRACT", 1.0, g.ramp(xyz["Y"], -0.012, -0.010)))
    band = g.math("MULTIPLY", band, g.ramp(kit.radius(g, co), suppressor.COLLAR_R - 0.0015,
                                           suppressor.COLLAR_R - 0.0005))
    lever = g.math("MULTIPLY", g.ramp(xyz["X"], 0.010, 0.012),
                   g.math("SUBTRACT", 1.0, g.ramp(g.math("ABSOLUTE", xyz["Z"]), 0.004, 0.005)))
    band = g.math("MULTIPLY", band, g.math("SUBTRACT", 1.0, lever))
    height = g.math("SUBTRACT", grain, g.math("MULTIPLY", seam, 1.2))
    return g.math("ADD", height, g.math("MULTIPLY", g.math("MULTIPLY", knurl, band), 0.5))


def _anodised_height(g, co):
    from . import handguard_light as hl
    from .frame import Y, Z
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    dz = g.math("SUBTRACT", xyz["Z"], Z(hl.LAMP_ROW))
    angle = g.math("ARCTAN2", dz, xyz["X"])
    knurl = kit.knurl(g, angle, xyz["Y"], 36.0, 0.0016)
    y_front, y_back = Y(hl.BEZEL_FRONT) + mm_(2.0), Y(hl.NOSE_COL)
    band = g.math("MULTIPLY", g.ramp(xyz["Y"], y_front, y_front + mm_(0.5)),
                  g.math("SUBTRACT", 1.0, g.ramp(xyz["Y"], y_back - mm_(0.5), y_back)))
    geo = g.node("ShaderNodeNewGeometry")
    ny = g.node("ShaderNodeSeparateXYZ", {"Vector": geo.outputs["Normal"]}).outputs["Y"]
    band = g.math("MULTIPLY", band, g.math("SUBTRACT", 1.0,
                                           g.ramp(g.math("ABSOLUTE", ny), 0.7, 0.85)))
    band = g.math("MULTIPLY", band, g.ramp(g.attr("knurl"), 0.4, 0.6))
    return g.math("MULTIPLY", g.math("MULTIPLY", knurl, band), 0.5)


def _drum_polar(g, co):
    from . import cmag, magazine
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    dx = g.math("SUBTRACT", g.math("ABSOLUTE", xyz["X"]), cmag.AXIS_X)
    dz = g.math("SUBTRACT", xyz["Z"], cmag.AXIS_Z - magazine.ORIGIN[2])
    r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", dx, dx), g.math("MULTIPLY", dz, dz)))
    angle = g.math("ARCTAN2", dz, dx)
    geo = g.node("ShaderNodeNewGeometry")
    ny = g.node("ShaderNodeSeparateXYZ", {"Vector": geo.outputs["Normal"]}).outputs["Y"]
    return r, angle, g.ramp(g.math("SUBTRACT", 0.0, ny), 0.6, 0.8), g.ramp(ny, 0.6, 0.8)


def _polymer_height(g, co):
    from . import cmag
    grain = g.math("MULTIPLY", g.noise(co, 4000.0, detail=2.0), 0.10)
    r, angle, front, _ = _drum_polar(g, co)
    ribs = g.ramp(g.math("SINE", g.math("MULTIPLY", angle, 16.0)), 0.75, 0.9)
    band = g.math("MULTIPLY", g.ramp(r, mm_(14), mm_(15)),
                  g.math("SUBTRACT", 1.0, g.ramp(r, cmag.DRUM_R - mm_(9), cmag.DRUM_R - mm_(8))))
    script = g.math("MULTIPLY", g.ramp(r, mm_(9), mm_(9.5)),
                    g.math("SUBTRACT", 1.0, g.ramp(r, mm_(12.5), mm_(13))))
    letters = g.ramp(g.noise(co, 900.0, detail=1.0), 0.55, 0.6)
    relief = g.math("ADD", g.math("MULTIPLY", ribs, band),
                    g.math("MULTIPLY", g.math("MULTIPLY", script, letters), 0.6))
    return g.math("ADD", grain, g.math("MULTIPLY", g.math("MULTIPLY", relief, front), 0.9))


def mm_(n):
    return n / 1000.0


def _smoke(g, co, m, col, rough, wear):
    import math
    from . import cmag
    r, angle, _, rear = _drum_polar(g, co)
    seen = None
    for ring, count in cmag.ROUNDS:
        pitch = 2 * math.pi / count
        cell = g.math("SUBTRACT", g.math("DIVIDE", angle, pitch),
                      g.math("ROUND", g.math("DIVIDE", angle, pitch)))
        ds = g.math("MULTIPLY", cell, pitch * ring)
        dr = g.math("SUBTRACT", r, ring)
        dist = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", ds, ds), g.math("MULTIPLY", dr, dr)))
        disc = g.math("SUBTRACT", 1.0, g.ramp(dist, cmag.ROUND_R - 0.0004, cmag.ROUND_R))
        primer = g.math("SUBTRACT", 1.0, g.ramp(dist, 0.0011, 0.0014))
        one = g.math("SUBTRACT", disc, g.math("MULTIPLY", primer, 0.7))
        seen = one if seen is None else g.math("ADD", seen, one, clamp=True)
    seen = g.math("MULTIPLY", seen, rear)
    col = g.mixc(g.math("MULTIPLY", seen, 0.8), col, (0.11, 0.075, 0.03))
    return col, rough, wear, None


def _lamp_lens(g, co, m, col, rough, wear):
    import math
    from . import handguard_light as light
    from .frame import Z
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    dz = g.math("SUBTRACT", xyz["Z"], Z(light.LAMP_ROW))
    r = g.math("SQRT", g.math("ADD", g.math("MULTIPLY", xyz["X"], xyz["X"]),
                              g.math("MULTIPLY", dz, dz)))
    facets = g.math("ADD", 0.5, g.math("MULTIPLY", 0.5, g.math(
        "SINE", g.math("MULTIPLY", r, 2 * math.pi / mm_(2.4)))))
    dish = g.math("MULTIPLY", g.ramp(r, mm_(3.2), mm_(4.5)),
                  g.math("SUBTRACT", 1.0, g.ramp(r, light.LENS_R - mm_(1.5), light.LENS_R)))
    shine = g.math("MULTIPLY", g.math("ADD", 0.4, g.math("MULTIPLY", 0.6, facets)), dish)
    col = g.mixc(g.math("MULTIPLY", shine, 0.22), col, (0.20, 0.20, 0.19))
    return col, rough, wear, None


def _markings(g, co, ticks=False):
    from . import markings
    img = markings.image()
    y0, z0, size = markings.WINDOW
    sep = g.node("ShaderNodeSeparateXYZ", {"Vector": co})
    u = g.math("ADD", g.math("DIVIDE", g.math("SUBTRACT", sep.outputs["Y"], y0), size), 0.5)
    v = g.math("ADD", g.math("DIVIDE", g.math("SUBTRACT", sep.outputs["Z"], z0), size), 0.5)
    uv = g.node("ShaderNodeCombineXYZ", {"X": u, "Y": v, "Z": 0.0})
    tex = g.node("ShaderNodeTexImage", {"Vector": uv.outputs[0]}, image=img,
                 extension="CLIP", interpolation="Cubic")
    rgb = g.node("ShaderNodeSeparateColor", {"Color": tex.outputs["Color"]})
    geo = g.node("ShaderNodeNewGeometry")
    nx = g.node("ShaderNodeSeparateXYZ", {"Vector": geo.outputs["Normal"]}).outputs["X"]
    gate = g.math("MULTIPLY", g.ramp(nx, 0.6, 0.8), g.ramp(g.attr("markings"), 0.4, 0.6))
    burst = g.math("MULTIPLY", rgb.outputs["Blue"], g.ramp(g.attr("burst"), 0.4, 0.6))
    return (g.math("MULTIPLY", g.math("ADD", rgb.outputs["Red"], burst), gate),
            g.math("MULTIPLY", rgb.outputs["Green"], gate),
            g.math("MULTIPLY", rgb.outputs["Blue"], 0.0))


EXTRAS = {"Furniture": _furniture, "MagSteel": _mag, "Steel": _steel, "Cerakote": _cerakote,
          "Smoke": _smoke, "LampLens": _lamp_lens}
HEIGHTS = {"Furniture": _furniture_height, "Cerakote": _cerakote_height,
           "Polymer": _polymer_height, "Anodised": _anodised_height}


def sources():
    return kit.sources(PREFIX, kit.FINISHES, EXTRAS, HEIGHTS)


def names():
    return kit.names(PREFIX, kit.FINISHES)


def furniture_colour(rgb):
    node = bpy.data.materials["MP5_Furniture"].node_tree.nodes["FurnitureColour"]
    node.outputs[0].default_value = (*rgb, 1.0)
