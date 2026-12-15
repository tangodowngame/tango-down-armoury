import math

import bpy

FINISHES = {
    "Steel": dict(base=(0.025, 0.0255, 0.027), rough=(0.45, 0.60), metal=0.0,
                  wear_col=(0.16, 0.16, 0.165), wear_rough=0.36, wear=0.75,
                  grime=0.8, peel=0.6, micro="peel"),
    "Blued": dict(base=(0.040, 0.041, 0.042), rough=(0.55, 0.68), metal=0.35,
                  wear_col=(0.20, 0.20, 0.205), wear_rough=0.32, wear=0.55,
                  grime=0.6, peel=0.2, micro="mottle"),
    "MagSteel": dict(base=(0.030, 0.031, 0.033), rough=(0.30, 0.42), metal=0.0,
                     wear_col=(0.17, 0.17, 0.175), wear_rough=0.30, wear=0.9,
                     grime=0.7, peel=0.5, micro="peel"),
    "Furniture": dict(base=(0.022, 0.0215, 0.021), rough=(0.65, 0.80), metal=0.0,
                      wear_col=(0.050, 0.048, 0.046), wear_rough=0.48, wear=0.6,
                      grime=0.6, peel=0.3, micro="stipple"),
    "Polymer": dict(base=(0.020, 0.019, 0.018), rough=(0.50, 0.66), metal=0.0,
                    wear_col=(0.045, 0.044, 0.043), wear_rough=0.42, wear=0.5,
                    grime=0.6, peel=0.3, micro="stipple"),
    "Rubber": dict(base=(0.016, 0.016, 0.016), rough=(0.80, 0.92), metal=0.0,
                   wear_col=(0.03, 0.03, 0.03), wear_rough=0.7, wear=0.3,
                   grime=0.5, peel=0.2, micro="stipple"),
    "Brass": dict(base=(0.78, 0.56, 0.26), rough=(0.26, 0.40), metal=1.0,
                  wear_col=(0.85, 0.66, 0.34), wear_rough=0.2, wear=0.3, grime=0.5,
                  peel=0.1),
    "Gilding": dict(base=(0.80, 0.48, 0.32), rough=(0.26, 0.40), metal=1.0,
                    wear_col=(0.86, 0.56, 0.40), wear_rough=0.2, wear=0.3, grime=0.5,
                    peel=0.1),
    "Anodised": dict(base=(0.016, 0.017, 0.021), rough=(0.30, 0.40), metal=0.0,
                     wear_col=(0.30, 0.30, 0.31), wear_rough=0.30, wear=0.4,
                     grime=0.5, peel=0.3, micro="fine"),
    "Lens": dict(base=(0.010, 0.014, 0.020), rough=(0.03, 0.06), metal=0.0,
                 wear_col=(0.010, 0.014, 0.020), wear_rough=0.05, wear=0.0, grime=0.0,
                 peel=0.0),
    "LampLens": dict(base=(0.010, 0.012, 0.015), rough=(0.03, 0.06), metal=0.0,
                     wear_col=(0.010, 0.012, 0.015), wear_rough=0.05, wear=0.0,
                     grime=0.0, peel=0.0),
    "Smoke": dict(base=(0.018, 0.018, 0.020), rough=(0.10, 0.20), metal=0.0,
                  wear_col=(0.03, 0.03, 0.03), wear_rough=0.3, wear=0.2, grime=0.4,
                  peel=0.0),
    "Cerakote": dict(base=(0.020, 0.020, 0.021), rough=(0.60, 0.76), metal=0.0,
                     wear_col=(0.07, 0.07, 0.072), wear_rough=0.5, wear=0.5,
                     grime=0.6, peel=0.4, micro="mottle"),
}

WALNUT = dict(base=(0.16, 0.075, 0.035), rough=(0.45, 0.60), metal=0.0,
              wear_col=(0.22, 0.11, 0.05), wear_rough=0.35, wear=0.4, grime=0.6,
              peel=0.2, micro="grain", figure=(0.07, 0.03, 0.013))


class Graph:

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.nt.nodes.clear()

    def node(self, kind, inputs=None, **props):
        n = self.nt.nodes.new(kind)
        for k, v in props.items():
            setattr(n, k, v)
        for k, v in (inputs or {}).items():
            self.put(n.inputs[k], v)
        return n

    def put(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.nt.links.new(value, socket)
        elif isinstance(value, (tuple, list)) and len(value) == 3 and socket.type == "RGBA":
            socket.default_value = (*value, 1.0)
        else:
            socket.default_value = value

    def math(self, op, a, b=0.0, clamp=False):
        n = self.node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self.put(n.inputs[0], a)
        self.put(n.inputs[1], b)
        return n.outputs[0]

    def ramp(self, x, lo, hi):
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        self.put(n.inputs["Value"], x)
        n.inputs["From Min"].default_value = lo
        n.inputs["From Max"].default_value = hi
        return n.outputs["Result"]

    def mixf(self, t, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT", clamp_factor=True)
        self.put(n.inputs[0], t)
        self.put(n.inputs[2], a)
        self.put(n.inputs[3], b)
        return n.outputs[0]

    def mixc(self, t, a, b):
        n = self.node("ShaderNodeMix", data_type="RGBA", clamp_factor=True)
        self.put(n.inputs[0], t)
        self.put(n.inputs[6], a)
        self.put(n.inputs[7], b)
        return n.outputs[2]

    def noise(self, co, scale, detail=4.0, rough=0.55, distortion=0.0):
        return self.node("ShaderNodeTexNoise", {"Vector": co, "Scale": scale, "Detail": detail,
                                                "Roughness": rough,
                                                "Distortion": distortion}).outputs["Factor"]

    def attr(self, name):
        return self.node("ShaderNodeAttribute", attribute_type="OBJECT",
                         attribute_name=name).outputs["Factor"]


def masks(g, co):
    geo = g.node("ShaderNodeNewGeometry")
    ao = g.node("ShaderNodeAmbientOcclusion", {"Distance": 0.003}, only_local=True,
                samples=16).outputs["AO"]
    bevel = g.node("ShaderNodeBevel", {"Radius": 0.0025}, samples=8).outputs["Normal"]
    dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.put(dot.inputs[0], bevel)
    g.put(dot.inputs[1], geo.outputs["Normal"])
    edge = g.ramp(g.math("SUBTRACT", 1.0, dot.outputs["Value"]), 0.002, 0.06)
    convex = g.ramp(ao, 0.82, 0.97)
    chips = g.noise(co, 420.0, detail=5.0, rough=0.65)
    stretches = g.ramp(g.noise(co, 30.0, detail=2.0), 0.46, 0.62)
    handled = g.math("ADD", 0.35, g.math("MULTIPLY", g.attr("rub"), 0.65))
    exposed = g.math("MULTIPLY", g.math("MULTIPLY", edge, convex),
                     g.math("MULTIPLY", g.math("ADD", g.math("MULTIPLY", stretches, 0.8), 0.2),
                            handled))
    wear = g.ramp(g.math("SUBTRACT", exposed, g.math("MULTIPLY", chips, 0.55)), 0.10, 0.40)
    rub = g.ramp(g.math("SUBTRACT", exposed, g.math("MULTIPLY", chips, 0.3)), 0.0, 0.35)
    dirt = g.noise(co, 180.0, detail=5.0)
    grime = g.math("MULTIPLY", g.ramp(g.math("SUBTRACT", 1.0, ao), 0.10, 0.6),
                   g.math("ADD", dirt, 0.25), clamp=True)
    occlusion = g.mixf(g.math("MULTIPLY", edge, convex), ao, 1.0)
    return {"ao": occlusion, "edge": edge, "wear": wear, "rub": rub, "grime": grime,
            "geo": geo}


def micro(g, co, kind):
    if kind == "peel":
        peel = g.noise(co, 1400.0, detail=1.0, rough=0.4)
        grain = g.noise(co, 7000.0, detail=2.0)
        height = g.math("ADD", g.math("MULTIPLY", peel, 0.10), g.math("MULTIPLY", grain, 0.03))
        swing = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 260.0, detail=3.0), 0.5),
                       0.10)
    elif kind == "stipple":
        cells = g.node("ShaderNodeTexVoronoi", {"Vector": co, "Scale": 4200.0,
                                                "Randomness": 0.9},
                       feature="SMOOTH_F1").outputs["Distance"]
        height = g.math("MULTIPLY", g.math("SUBTRACT", 0.0, cells), 0.22)
        swing = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 90.0, detail=3.0), 0.5),
                       0.12)
    elif kind == "mottle":
        height = g.math("MULTIPLY", g.noise(co, 5000.0, detail=2.0), 0.20)
        swing = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 160.0, detail=4.0,
                                                               distortion=0.6), 0.5), 0.16)
    elif kind == "grain":
        streaks = g.noise(_stretched(g, co, GRAIN_STRETCH), 900.0, detail=3.0)
        height = g.math("MULTIPLY", g.ramp(streaks, 0.35, 0.65), 0.12)
        swing = g.math("MULTIPLY", g.math("SUBTRACT", 0.5, streaks), 0.14)
    else:
        height = g.math("MULTIPLY", g.noise(co, 9000.0, detail=1.0), 0.04)
        swing = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(co, 200.0, detail=2.0), 0.5),
                       0.05)
    return height, swing


GRAIN_STRETCH = (1.0, 1.0, 0.065)


def _stretched(g, co, scale):
    v = g.node("ShaderNodeVectorMath", operation="MULTIPLY")
    g.put(v.inputs[0], co)
    v.inputs[1].default_value = scale
    return v.outputs[0]


def figure(g, co, col, dark):
    lines = g.node("ShaderNodeTexWave", {"Vector": _stretched(g, co, GRAIN_STRETCH),
                                         "Scale": 140.0, "Distortion": 6.0, "Detail": 3.0,
                                         "Detail Scale": 1.5},
                   wave_type="BANDS", bands_direction="DIAGONAL", wave_profile="SIN")
    t = g.math("MULTIPLY", g.ramp(lines.outputs["Fac"], 0.70, 0.98), 0.45)
    return g.mixc(t, col, dark)


def knurl(g, angle, along, count, pitch=0.0016):
    a = g.math("MULTIPLY", angle, count)
    b = g.math("MULTIPLY", along, 2 * math.pi / pitch)
    return g.math("MULTIPLY", g.math("SINE", g.math("ADD", a, b)),
                  g.math("SINE", g.math("SUBTRACT", a, b)))


def radius(g, co):
    xyz = g.node("ShaderNodeSeparateXYZ", {"Vector": co}).outputs
    flat = g.node("ShaderNodeCombineXYZ", {"X": xyz["X"], "Y": 0.0, "Z": xyz["Z"]})
    r = g.node("ShaderNodeVectorMath", operation="LENGTH")
    g.put(r.inputs[0], flat.outputs[0])
    return r.outputs["Value"]


def source(name, spec, extra=None, height_of=None):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*[min(1.0, c * 4) for c in spec["base"]], 1.0)
    g = Graph(mat)
    tc = g.node("ShaderNodeTexCoord")
    co = tc.outputs["Object"]
    m = masks(g, co)
    base = g.node("ShaderNodeRGB", name="BaseColour", label="BaseColour")
    base.outputs[0].default_value = (*spec["base"], 1.0)
    tone = g.noise(co, 25.0, detail=3.0)
    smudge = g.noise(co, 140.0, detail=6.0, distortion=0.4)
    col = g.mixc(g.math("MULTIPLY", g.math("SUBTRACT", tone, 0.5), 0.5), base.outputs[0],
                 (spec["base"][0] * 1.5, spec["base"][1] * 1.5, spec["base"][2] * 1.5))
    if spec.get("figure"):
        col = figure(g, co, col, spec["figure"])
    lo, hi = spec["rough"]
    rough = g.mixf(g.math("ADD", g.math("MULTIPLY", smudge, 0.7),
                          g.math("MULTIPLY", tone, 0.3)), lo, hi)
    micro_height = None
    if spec.get("micro"):
        micro_height, swing = micro(g, co, spec["micro"])
        rough = g.math("ADD", rough, swing, clamp=True)
    wear = g.math("MULTIPLY", m["wear"], spec["wear"])
    grime = g.math("MULTIPLY", m["grime"], spec["grime"])
    paint = None
    if extra:
        col, rough, wear, paint = extra(g, co, m, col, rough, wear)
    rub = g.math("MULTIPLY", m["rub"], spec["wear"] * 0.6)
    col = g.mixc(rub, col, tuple(min(1.0, c * 1.7) for c in spec["base"]))
    rough = g.mixf(rub, rough, max(0.2, spec["rough"][0] - 0.1))
    col = g.mixc(wear, col, spec["wear_col"])
    col = g.mixc(grime, col, (0.012, 0.011, 0.010))
    rough = g.mixf(wear, rough, spec["wear_rough"])
    rough = g.mixf(grime, rough, 0.78)
    metal = g.mixf(wear, spec["metal"], 1.0 if spec["wear_col"][0] > 0.12 else spec["metal"])
    if paint is not None:
        col, rough, metal = paint(col, rough, metal)
    height = g.math("MULTIPLY", g.noise(co, 2200.0, detail=3.0), 0.25 * spec["peel"])
    if micro_height is not None:
        height = g.math("ADD", height, micro_height)
    if height_of is not None:
        height = g.math("ADD", height, height_of(g, co))
    bump = g.node("ShaderNodeBump", {"Strength": 1.0, "Distance": 0.0004, "Height": height})
    bsdf = g.node("ShaderNodeBsdfPrincipled", {"Base Color": col, "Roughness": rough,
                                               "Metallic": metal, "Normal": bump.outputs[0]})
    out = g.node("ShaderNodeOutputMaterial")
    g.put(out.inputs["Surface"], bsdf.outputs[0])
    ao = g.mixf(0.7, 1.0, m["ao"])
    orm = g.node("ShaderNodeCombineColor", {"Red": ao, "Green": rough, "Blue": metal},
                 name="ORM")
    g.node("ShaderNodeEmission", {"Color": orm.outputs[0], "Strength": 1.0}, name="EmitORM")
    g.node("ShaderNodeEmission", {"Color": col, "Strength": 1.0}, name="EmitBC")
    return mat


def band(g, x, lo, hi, soft):
    return g.math("MULTIPLY", g.ramp(x, lo - soft, lo),
                  g.math("SUBTRACT", 1.0, g.ramp(x, hi, hi + soft)))


def handled(g, most):
    return g.math("MULTIPLY", g.ramp(g.attr("rub"), 0.3, 1.0), most)


def zone_wear(g, co, m, wear, zone, strength):
    convex = g.ramp(m["ao"], 0.9, 0.99)
    geo = g.node("ShaderNodeNewGeometry")
    bevel = g.node("ShaderNodeBevel", {"Radius": 0.002}, samples=8).outputs["Normal"]
    dot = g.node("ShaderNodeVectorMath", operation="DOT_PRODUCT")
    g.put(dot.inputs[0], bevel)
    g.put(dot.inputs[1], geo.outputs["True Normal"])
    rounded = g.ramp(g.math("SUBTRACT", 1.0, dot.outputs["Value"]), 0.02, 0.10)
    edge = g.math("MAXIMUM", m["edge"], rounded)
    chips = g.noise(co, 380.0, detail=5.0, rough=0.65)
    stretch = g.ramp(g.noise(co, 45.0, detail=2.0), 0.35, 0.6)
    exposed = g.math("MULTIPLY", g.math("MULTIPLY", edge, convex),
                     g.math("MULTIPLY", g.math("ADD", 0.15, g.math("MULTIPLY", stretch, 0.85)),
                            zone))
    worn = g.ramp(g.math("SUBTRACT", exposed, g.math("MULTIPLY", chips, 0.45)), 0.05, 0.30)
    return g.math("MAXIMUM", wear, g.math("MULTIPLY", worn, strength))


def names(prefix, finishes=FINISHES):
    return [prefix + "_" + finish for finish in finishes]


def sources(prefix, finishes=FINISHES, extras=None, heights=None):
    extras, heights = extras or {}, heights or {}
    return {prefix + "_" + finish: source(prefix + "_" + finish, spec, extras.get(finish),
                                          heights.get(finish))
            for finish, spec in finishes.items()}
