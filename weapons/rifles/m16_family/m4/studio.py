import os

from weapon_kit import studio

from . import frame
from .frame import mm

CENTRE = (0.0, mm(-200.0), mm(40.0))
WIDE = 1.0

WHOLE = [
    ("studio_left", CENTRE, (1.0, 0, 0), None, WIDE, 2000, 900),
    ("studio_right", CENTRE, (-1.0, 0, 0), None, WIDE, 2000, 900),
    ("studio_threequarter", CENTRE, (0.72, -0.60, 0.40), 40, None, 1800, 1000),
]
CLOSE = [
    ("close_marks_upper_right", (mm(-10.3), mm(-19.0), mm(81.0)), (-0.20, 0.0, 0.02), 100,
     None, 1600, 1000),
    ("close_marks_well_left", (mm(18.0), mm(-110.0), mm(28.0)), (0.30, 0.0, 0.02), 85, None,
     1600, 1000),
    ("close_marks_selector_left", (mm(19.0), mm(-25.0), mm(34.0)), (0.22, 0.0, 0.02), 100,
     None, 1600, 1000),
    ("close_marks_selector_right", (mm(-19.0), mm(-8.0), mm(42.0)), (-0.22, 0.0, 0.02), 90,
     None, 1600, 1000),
    ("close_kac_marks", (mm(19.0), mm(-585.0), frame.BORE_Z), (0.24, 0.0, 0.03), 85, None,
     1600, 1000),
    ("close_kac_collar", (0.0, mm(-510.0), frame.BORE_Z), (0.10, -0.12, 0.05), 85, None,
     1600, 1000),
    ("close_torch", (mm(50.0), mm(-340.0), frame.BORE_Z), (0.16, -0.12, 0.05), 85, None,
     1600, 1000),
    ("close_wear_well", (mm(10.0), mm(-115.0), mm(-5.0)), (0.16, -0.12, -0.10), 85, None,
     1600, 1000),
    ("close_wear_charging_handle", (0.0, mm(25.0), mm(85.0)), (0.10, 0.14, 0.10), 85, None,
     1600, 1000),
    ("close_wear_handguard_front", (0.0, mm(-322.0), mm(63.0)), (-0.14, -0.14, 0.06), 70,
     None, 1600, 1000),
    ("close_wear_stock", (0.0, mm(225.0), mm(10.0)), (0.20, 0.08, -0.10), 60, None, 1600,
     1000),
]


STANAG = [
    ("stanag_receivers_left", (mm(15.0), mm(-90.0), mm(-30.0)), (0.42, 0.0, 0.02), 70, None,
     1600, 1200),
    ("stanag_receivers_threequarter", (mm(10.0), mm(-90.0), mm(-30.0)), (0.30, -0.26, 0.10),
     60, None, 1600, 1200),
    ("close_colt", (mm(17.0), mm(-121.5), mm(38.0)), (0.11, 0.0, 0.01), 100, None, 1400,
     1000),
]
BASE_LEFT = ("studio_base_left", (0.0, mm(-120.0), mm(20.0)), (1.0, 0, 0), None, 0.9, 2000,
             900)
LAYOUT = ("studio_preview_layout", (0.0, mm(-200.0), mm(-110.0)), (1.0, 0, 0), None, 1.05,
          2000, 1300)
MATERIAL_PREVIEW_HDRI = "forest.exr"


def run(out, show_options, fitted, magazine_shots, layout=None):
    import bpy
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    studio.setup(sc)
    files = []

    def look(name, target, offset, lens, ortho, w, h):
        files.append(studio.look(sc, os.path.join(out, name + ".png"), target, offset, lens,
                                 ortho, w, h))
    show_options(*fitted)
    for shot in WHOLE:
        look(*shot)
    show_options("Sight_CarryHandle", "Muzzle_KAC_QD", "Torch_Clamp")
    for shot in CLOSE:
        look(*shot)
    show_options()
    look(*BASE_LEFT)
    look("studio_base_threequarter", (0.0, mm(-120.0), mm(20.0)), (0.85, -0.70, 0.45), 40,
         None, 1800, 1000)
    for shot in STANAG:
        look(*shot)
    magazine_shots(look)
    if layout is not None:
        put_back = layout()
        look(*LAYOUT)
        put_back()
    studio.cleanup(sc)
    show_options()
    files += material_preview(out, [(shot[0] + "_matpreview",) + shot[1:]
                                    for shot in STANAG + [BASE_LEFT]])
    return files


def material_preview(out, shots):
    import bpy
    from weapon_kit import review, shading
    sc = bpy.context.scene
    engine = sc.render.engine
    for name in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            sc.render.engine = name
            break
        except TypeError:
            continue
    w = bpy.data.worlds.new("MaterialPreview")
    if w.node_tree is None:
        w.use_nodes = True
    sc.world = w
    g = shading.Graph(w)
    path = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world",
                        MATERIAL_PREVIEW_HDRI)
    env = g.node("ShaderNodeTexEnvironment", image=bpy.data.images.load(path))
    cam = g.node("ShaderNodeLightPath").outputs["Is Camera Ray"]
    sky = g.node("ShaderNodeBackground", {"Color": env.outputs["Color"], "Strength": 1.0})
    grey = g.node("ShaderNodeBackground", {"Color": (0.05, 0.05, 0.05), "Strength": 1.0})
    mix = g.node("ShaderNodeMixShader", {"Fac": cam})
    g.put(mix.inputs[1], sky.outputs[0])
    g.put(mix.inputs[2], grey.outputs[0])
    g.put(g.node("ShaderNodeOutputWorld").inputs["Surface"], mix.outputs[0])
    sc.view_settings.view_transform = "AgX"
    sc.render.film_transparent = False
    files = []
    for name, target, offset, lens, ortho, wd, h in shots:
        files.append(studio.look(sc, os.path.join(out, name + ".png"), target, offset, lens,
                                 ortho, wd, h))
    sc.world = None
    img = env.image
    bpy.data.worlds.remove(w)
    bpy.data.images.remove(img)
    sc.render.engine = engine
    review.cleanup()
    return files
