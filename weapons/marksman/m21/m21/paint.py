"""Paint over the rifle's own finishes: an olive drab stock, and a white snow coat sprayed over that stock
and the metal by hand. Each is a colour map of its own; the shape, UVs, roughness and normals are shared.

Every source material carries two switches, off for the plain rifle, that `recolour` turns on for the bake
of a painted map. The spray is laid out in the rifle's own space, so a patch runs on from part to part."""
import bpy
from weapon_kit import bake
from weapon_kit import markings as marks

from .frame import PREFIX

OD, SNOW = "FinishOD", "FinishSnow"
# painted map: the set it belongs to
ALTERNATES = {"StockOD": "Stock", "StockSnow": "Stock", "MetalSnow": "Metal", "SuppressorSnow": "Suppressor"}
FINISHES = {"walnut": {}, "od": {"Stock": "StockOD"}, "snow": {s: a for a, s in ALTERNATES.items() if a.endswith("Snow")}}

GREEN, GREEN_DARK = (0.0540, 0.0545, 0.0300), (0.0350, 0.0360, 0.0200)
WHITE, SOILED, GREY = (0.50, 0.51, 0.51), (0.36, 0.355, 0.335), (0.175, 0.185, 0.195)
# parts that stay bare under the spray: what slides, what is touched to shoot, and what is looked through
BARE = ("Bolt", "BoltLock", "Trigger", "Safety", "SelectorLock", "RearAperture", "OperatingRod")


def _switch(g, name):
    return g.node("ShaderNodeValue", name=name, label=name).outputs[0]


def _green(g, co, col, wear):
    tone = g.ramp(g.noise(co, 34.0, detail=3.0), 0.35, 0.70)
    coat = g.mixc(g.math("MULTIPLY", tone, 0.55), GREEN, GREEN_DARK)
    # a thin coat: a little of the grain still shows
    coat = g.mixc(0.12, coat, col)
    return g.mixc(g.math("MULTIPLY", _switch(g, OD), g.math("SUBTRACT", 1.0, wear)), col, coat)


def _leaning(g, where, scale):
    """Position sheared along the rifle, so that the sprayed bands lean."""
    p = g.node("ShaderNodeSeparateXYZ", {"Vector": where}).outputs
    lean = g.math("ADD", p["Y"], g.math("MULTIPLY", p["Z"], 0.75))
    return g.node("ShaderNodeCombineXYZ", {"X": g.math("MULTIPLY", p["X"], 0.5), "Y": g.math("MULTIPLY", lean, scale),
                                           "Z": g.math("MULTIPLY", p["Z"], 0.55)}).outputs[0]


def _snow(g, m, col):
    where = m["geo"].outputs["Position"]
    drops = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(where, 1500.0, detail=2.0), 0.5), 0.17)
    # wide passes of the can, soft at the edge and breaking into drops
    passes = g.math("ADD", g.noise(_leaning(g, where, 1.0), 17.0, detail=1.0, rough=0.35, distortion=0.5), drops)
    coat = g.ramp(passes, 0.385, 0.485)
    second = g.math("ADD", g.noise(_leaning(g, where, 1.25), 23.0, detail=1.0, rough=0.3), drops)
    white = g.mixc(g.math("MULTIPLY", g.ramp(g.noise(where, 60.0, detail=5.0, rough=0.6), 0.45, 0.75), 0.6), WHITE, SOILED)
    white = g.mixc(g.math("MULTIPLY", g.ramp(second, 0.54, 0.64), 0.85), white, GREY)
    # rubbed through on the edges, thin in the corners the spray could not reach
    left = g.math("SUBTRACT", 1.0, g.ramp(m["wear"], 0.10, 0.55))
    reach = g.math("ADD", 0.25, g.math("MULTIPLY", g.ramp(m["ao"], 0.35, 0.75), 0.75))
    much = g.math("MULTIPLY", g.math("MULTIPLY", coat, left), g.math("MULTIPLY", reach, 0.96))
    much = g.math("MULTIPLY", much, g.math("SUBTRACT", 1.0, g.attr("bare")))
    return g.mixc(g.math("MULTIPLY", much, _switch(g, SNOW)), col, white)


def over(extra=None, green=False):
    """A finish's own extra with the paint laid over what it makes."""
    def painted(g, co, m, col, rough, wear):
        paint = None
        if extra:
            col, rough, wear, paint = extra(g, co, m, col, rough, wear)
        if green:
            col = _green(g, co, col, wear)

        def last(col, rough, metal):
            if paint is not None:
                col, rough, metal = paint(col, rough, metal)
            return _snow(g, m, col), rough, metal
        return col, rough, wear, last
    return painted


def recolour(image_name):
    snow = bool(image_name) and image_name.endswith("Snow")
    od = snow or image_name == "StockOD"
    for mat in bpy.data.materials:
        if mat.node_tree:
            for name, on in ((OD, od), (SNOW, snow)):
                node = mat.node_tree.nodes.get(name)
                if node is not None:
                    node.outputs[0].default_value = float(on)


def set_properties():
    for name in BARE:
        bpy.data.objects[PREFIX + "_" + name]["bare"] = 1.0


def wear(textures, finish):
    """Dresses a baked rifle in "walnut", "od" or "snow"."""
    if finish not in FINISHES:
        raise SystemExit("no finish %s (finishes: %s)" % (finish, ", ".join(FINISHES)))
    for name in ("Stock", "Metal", "Suppressor"):
        bake.use_alternate(textures, name, FINISHES[finish].get(name))
