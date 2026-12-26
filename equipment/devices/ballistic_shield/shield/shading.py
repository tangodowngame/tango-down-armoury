"""The finishes, as procedural materials for the fine meshes. Lengths are the flat shield's millimetres."""
import kit_common as kc

from . import paint

hexc = kc.hex_colour


def _loc(nt):
    node = nt.nodes.new("ShaderNodeAttribute")
    node.attribute_name = "loc"
    return node.outputs["Vector"]


def _layers(mat, sheet, name):
    """The three layers of a drawn sheet, laid on by the X and Y of `loc`."""
    nt = mat.node_tree
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(_loc(nt), sep.inputs[0])
    at = nt.nodes.new("ShaderNodeCombineXYZ")
    for i, (axis, start, size) in enumerate((("X", sheet.x0, sheet.w), ("Y", sheet.y0, sheet.h))):
        nt.links.new(kc._math(nt, "DIVIDE", kc._math(nt, "SUBTRACT", sep.outputs[axis], start), size / sheet.ppm), at.inputs[i])
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.extension = sheet.image(name), "EXTEND"
    nt.links.new(at.outputs[0], tex.inputs["Vector"])
    out = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex.outputs["Color"], out.inputs[0])
    return out.outputs["Red"], out.outputs["Green"], out.outputs["Blue"]


def _over(mat, mask, colour, amount=1.0, roughness=None, metallic=None):
    nt, shader = mat.node_tree, kc._principled(mat)
    mask = kc._math(nt, "MULTIPLY", mask, amount, clamp=True)
    for name, value in (("Base Color", tuple(colour) + (1.0,)), ("Roughness", roughness), ("Metallic", metallic)):
        if value is not None:
            _, out = kc._mix(nt, "RGBA" if name == "Base Color" else "FLOAT", mask, kc._current(shader, name), value)
            nt.links.new(out, shader.inputs[name])


def _bump(mat, height, depth):
    nt, shader = mat.node_tree, kc._principled(mat)
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = depth * 0.001
    nt.links.new(height, node.inputs["Height"])
    before = kc._source(shader, "Normal")
    if before:
        nt.links.new(before, node.inputs["Normal"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])


def _grain(mat, size, depth, detail=2.0, colour=0.0):
    """Even grain with lumps about `size` mm across; `colour` darkens the hollows by that share."""
    nt, shader = mat.node_tree, kc._principled(mat)
    node = nt.nodes.new("ShaderNodeTexNoise")
    node.inputs["Scale"].default_value, node.inputs["Detail"].default_value = 1.0 / size, detail
    nt.links.new(_loc(nt), node.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.35, 0.65
    nt.links.new(node.outputs["Fac"], ramp.inputs["Value"])
    _bump(mat, ramp.outputs[0], depth)
    if colour:
        shade = kc._math(nt, "MULTIPLY_ADD", ramp.outputs[0], colour, 1.0 - colour)
        grey = nt.nodes.new("ShaderNodeCombineColor")
        for channel in ("Red", "Green", "Blue"):
            nt.links.new(shade, grey.inputs[channel])
        mix, out = kc._mix(nt, "RGBA", 1.0, kc._current(shader, "Base Color"), grey.outputs[0])
        mix.blend_type = "MULTIPLY"
        nt.links.new(out, shader.inputs["Base Color"])


def _low_edge(mat, reach, size, seed):
    """Dull, uneven wear that is thickest at the shield's bottom edge and gone `reach` mm up."""
    nt = mat.node_tree
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(_loc(nt), sep.inputs[0])
    fall = nt.nodes.new("ShaderNodeMapRange")
    fall.inputs["From Min"].default_value, fall.inputs["From Max"].default_value = 0.0, reach
    fall.inputs["To Min"].default_value, fall.inputs["To Max"].default_value = 1.0, 0.0
    nt.links.new(sep.outputs["Y"], fall.inputs["Value"])
    stretch = nt.nodes.new("ShaderNodeVectorMath")
    stretch.operation = "MULTIPLY"
    stretch.inputs[1].default_value = (0.16 / size, 1.0 / size, 1.0 / size)
    nt.links.new(_loc(nt), stretch.inputs[0])
    node = nt.nodes.new("ShaderNodeTexNoise")
    node.noise_dimensions = "4D"
    node.inputs["Scale"].default_value, node.inputs["Detail"].default_value, node.inputs["W"].default_value = 1.0, 5.0, seed
    nt.links.new(stretch.outputs[0], node.inputs["Vector"])
    rough = nt.nodes.new("ShaderNodeMapRange")
    rough.inputs["From Min"].default_value, rough.inputs["From Max"].default_value = 0.30, 0.68
    nt.links.new(node.outputs["Fac"], rough.inputs["Value"])
    return kc._math(nt, "MULTIPLY", rough.outputs[0], fall.outputs[0])


def _coated(name, side):
    front = side > 0
    mat = kc.pbr(name, hexc("#333333" if front else "#3f3f40"), 0.0, 0.74 if front else 0.60)
    kc.variation(mat, scale=0.09, colour=0.10, roughness=0.05, seed=2.0 + side)
    _grain(mat, 2.6 if front else 3.2, 0.42 if front else 0.16, colour=0.30 if front else 0.10)
    scuff, bare, dirt = _layers(mat, paint.face(side), name + "_marks")
    _over(mat, dirt, hexc("#181818"), 0.55, 0.9)
    _over(mat, scuff, hexc("#7d7f80"), 0.75, 0.62)
    _over(mat, bare, hexc("#96866a"), 0.85, 0.8)
    return mat


def _steel(name, colour, roughness, wear, width=0.0009):
    mat = kc.pbr(name, hexc(colour), 1.0, roughness)
    kc.variation(mat, scale=0.02, colour=0.12, roughness=0.08, seed=len(name))
    if wear:
        kc.edge_wear(mat, colour=hexc(wear), width=width, metallic=1.0, roughness=0.32)
    return mat


def _webbing(length, sewn):
    mat = kc.pbr("bs_webbing", hexc("#252526"), 0.0, 0.88)
    nt = mat.node_tree
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(_loc(nt), sep.inputs[0])
    wave = lambda v, pitch: kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", v, 6.28318 / pitch))
    rib = kc._math(nt, "ABSOLUTE", wave(sep.outputs["Y"], 5.6))
    pick = wave(kc._math(nt, "ADD", sep.outputs["X"], kc._math(nt, "PINGPONG", sep.outputs["Y"], 2.8)), 2.6)
    weave = kc._math(nt, "MULTIPLY_ADD", pick, 0.3, kc._math(nt, "MULTIPLY", rib, 0.7))
    _bump(mat, weave, 0.55)
    _over(mat, weave, hexc("#4b4b4c"), 0.55)
    stitch, fluff, _ = _layers(mat, paint.webbing(length, sewn), "bs_webbing_marks")
    _over(mat, fluff, hexc("#5a5b5c"), 0.5)
    _over(mat, stitch, hexc("#8b8c88"), 0.9)
    _bump(mat, stitch, 0.4)
    return mat


def materials(length, sewn):
    m = {"face": _coated("bs_face", 1), "back": _coated("bs_back", -1)}

    trim = kc.pbr("bs_trim", hexc("#151516"), 0.0, 0.92)
    _grain(trim, 3.0, 0.12, colour=0.15)
    _over(trim, _low_edge(trim, 55.0, 6.0, 3.0), hexc("#5a5958"), 0.55, 0.97)
    kc.edge_wear(trim, colour=hexc("#38383a"), width=0.0016, metallic=0.0, roughness=0.8)
    m["trim"] = trim

    m["frame"] = _steel("bs_frame", "#5f6061", 0.40, "#abacad")
    m["steel"] = _steel("bs_steel", "#676768", 0.44, "#a4a6a6")
    m["bolt"] = _steel("bs_bolt", "#808081", 0.36, "#b8babb", 0.0006)
    cover = _steel("bs_cover", "#3f4041", 0.50, "#8f9294", 0.0012)
    m["cover"] = cover

    foam = kc.pbr("bs_foam", hexc("#7e7f80"), 0.0, 0.96)
    kc.variation(foam, scale=0.03, colour=0.10, roughness=0.02, seed=4.0)
    _grain(foam, 1.9, 0.30, colour=0.16)
    groove, rubbed, nick = _layers(foam, paint.foam(), "bs_foam_marks")
    nt = foam.node_tree
    _over(foam, rubbed, hexc("#636464"), 0.55)
    _over(foam, groove, hexc("#46484a"), 0.7)
    _over(foam, nick, hexc("#4b4d4f"), 0.8)
    _bump(foam, kc._math(nt, "SUBTRACT", 1.0, groove), 1.6)
    m["foam"] = foam

    plain = kc.pbr("bs_foam_plain", hexc("#78797a"), 0.0, 0.96)
    kc.variation(plain, scale=0.03, colour=0.10, roughness=0.02, seed=6.0)
    _grain(plain, 1.9, 0.30, colour=0.16)
    m["foam_plain"] = plain

    m["webbing"] = _webbing(length, sewn)

    plastic = kc.pbr("bs_plastic", hexc("#1a1a1a"), 0.0, 0.40)
    kc.variation(plastic, scale=0.02, colour=0.10, roughness=0.08, seed=9.0)
    kc.edge_wear(plastic, colour=hexc("#4b4d50"), width=0.0007, metallic=0.0, roughness=0.5)
    m["plastic"] = plastic

    leg = kc.pbr("bs_handle", hexc("#2f2f2f"), 0.0, 0.46)
    kc.variation(leg, scale=0.03, colour=0.10, roughness=0.08, seed=12.0)
    kc.edge_wear(leg, colour=hexc("#7f8284"), width=0.0010, metallic=0.4, roughness=0.42)
    m["handle"] = leg

    grip = kc.pbr("bs_grip", hexc("#1b1b1c"), 0.0, 0.82)
    _grain(grip, 1.8, 0.10, colour=0.12)
    kc.edge_wear(grip, colour=hexc("#434445"), width=0.0009, metallic=0.0, roughness=0.62)
    m["grip"] = grip

    label = kc.pbr("bs_label", hexc("#b4b5ae"), 0.0, 0.55)
    kc.variation(label, scale=0.03, colour=0.14, roughness=0.10, seed=15.0)
    m["label"] = label
    m["ink"] = kc.pbr("bs_ink", hexc("#1d1e20"), 0.0, 0.6)

    white = kc.pbr("bs_panel", hexc("#d3d4d0"), 0.0, 0.52)
    kc.variation(white, scale=0.05, colour=0.06, roughness=0.06, seed=17.0)
    sheet = paint.panel()
    scratch, _, dirt = _layers(white, sheet, "bs_panel_marks")
    _over(white, dirt, hexc("#77756c"), 0.45)
    _over(white, scratch, hexc("#6d6d6a"), 0.7)
    m["panel"] = white
    letter = kc.pbr("bs_letters", hexc("#17181a"), 0.0, 0.5)
    scratch, _, _ = _layers(letter, sheet, "bs_letter_marks")
    _over(letter, scratch, hexc("#8a8a86"), 0.75)
    m["letters"] = letter

    glass = kc.pbr("bs_glass", hexc("#606a64"), 0.0, 0.07)
    kc.variation(glass, scale=0.05, colour=0.12, roughness=0.05, seed=20.0)
    m["glass"] = glass
    m["glass_edge"] = _laminate()
    return m


def _laminate():
    """The bonded edge: bands of dark green glass between thin pale layers, seen through the window."""
    mat = kc.pbr("bs_glass_edge", hexc("#2b2f2d"), 0.0, 0.35)
    nt = mat.node_tree
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(_loc(nt), sep.inputs[0])
    layer = kc._math(nt, "PINGPONG", sep.outputs["Z"], 2.75)
    line = nt.nodes.new("ShaderNodeMapRange")
    line.inputs["From Min"].default_value, line.inputs["From Max"].default_value = 2.05, 2.45
    nt.links.new(layer, line.inputs["Value"])
    _over(mat, line.outputs[0], hexc("#8b9a92"), 0.8)
    return mat
