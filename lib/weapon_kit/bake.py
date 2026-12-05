import os

import bpy
import numpy as np

from . import shading, uv
from .texsets import MAPS

SAMPLES = 64
NORMAL_SAMPLES = 16
MARGIN_PX = 6
TARGET = "BakeTarget"
GLTF_GROUP = "glTF Material Output"


def device(scene):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.refresh_devices()
        gpus = [d for d in prefs.devices if d.type != "CPU"]
        if gpus:
            for d in prefs.devices:
                d.use = d.type != "CPU"
            scene.cycles.device = "GPU"
    except (TypeError, KeyError):
        pass
    return scene.cycles.device


def _image(name, kind):
    img = bpy.data.images.new(f"bake_{name}_{kind}", uv.RES, uv.RES, alpha=False)
    img.colorspace_settings.name = "sRGB" if kind == "bc" else "Non-Color"
    img.generated_color = (0.5, 0.5, 1.0, 1.0) if kind == "n" else (0.0, 0.0, 0.0, 1.0)
    return img


def _target(mats, img):
    for mat in mats:
        nodes = mat.node_tree.nodes
        node = nodes.get(TARGET) or nodes.new("ShaderNodeTexImage")
        node.name = TARGET
        node.image = img
        nodes.active = node


def _surface(mats, node_name):
    for mat in mats:
        nt = mat.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        src = nt.nodes[node_name] if node_name else next(
            n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        nt.links.new(src.outputs[0], out.inputs["Surface"])


def _select(objects):
    for ob in bpy.context.view_layer.objects:
        ob.select_set(False)
    for ob in objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]


def _bake(scene, objects, mats, img, kind):
    _target(mats, img)
    _select(objects)
    scene.render.bake.margin = MARGIN_PX
    scene.render.bake.margin_type = "EXTEND"
    scene.render.bake.use_clear = True
    if kind == "n":
        scene.cycles.samples = NORMAL_SAMPLES
        _surface(mats, None)
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_r="POS_X",
                            normal_g="POS_Y", normal_b="POS_Z", margin=MARGIN_PX,
                            target="IMAGE_TEXTURES", use_clear=True)
    else:
        scene.cycles.samples = SAMPLES
        _surface(mats, "EmitBC" if kind == "bc" else "EmitORM")
        bpy.ops.object.bake(type="EMIT", margin=MARGIN_PX, target="IMAGE_TEXTURES",
                            use_clear=True)
    _surface(mats, None)


def _save(img, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()


def bake_all(textures, sets, recolour=None, log=print):
    scene = bpy.context.scene
    log("bake device", device(scene))
    files = []
    for name, objects in sets.items():
        mats = sorted({s.material for ob in objects for s in ob.material_slots if s.material},
                      key=lambda m: m.name)
        jobs = [(name, k) for k in MAPS]
        jobs += [(alternate, "bc") for alternate in textures.alternates_of(name)]
        for image_name, kind in jobs:
            img = _image(image_name, kind)
            if recolour:
                recolour(image_name)
            _bake(scene, objects, mats, img, kind)
            path = textures.image(image_name, kind)
            _save(img, path)
            bpy.data.images.remove(img)
            files.append(path)
            log("baked", path)
    if recolour:
        recolour(None)
    return files


def _gltf_group():
    from io_scene_gltf2.blender.com.material_helpers import create_settings_group
    ng = bpy.data.node_groups.get(GLTF_GROUP)
    if ng is not None and "Iridescence Factor" not in ng.interface.items_tree:
        ng.name = GLTF_GROUP + " (old)"
        ng = None
    return ng or create_settings_group(GLTF_GROUP)


def _load(path, colour):
    img = bpy.data.images.load(path, check_existing=True)
    img.colorspace_settings.name = colour
    return img


def set_material(textures, name, bc_name=None):
    mat = bpy.data.materials.get(textures.material(bc_name or name))
    if mat is None:
        mat = bpy.data.materials.new(textures.material(bc_name or name))
    g = shading.Graph(mat)
    bc = g.node("ShaderNodeTexImage",
                image=_load(textures.image(bc_name or name, "bc"), "sRGB"), name="BaseColor")
    orm = g.node("ShaderNodeTexImage", image=_load(textures.image(name, "orm"), "Non-Color"),
                 name="ORM")
    nrm = g.node("ShaderNodeTexImage", image=_load(textures.image(name, "n"), "Non-Color"),
                 name="Normal")
    sep = g.node("ShaderNodeSeparateColor", {"Color": orm.outputs["Color"]})
    nmap = g.node("ShaderNodeNormalMap", {"Color": nrm.outputs["Color"]}, space="TANGENT",
                  uv_map="UVMap")
    bsdf = g.node("ShaderNodeBsdfPrincipled", {"Base Color": bc.outputs["Color"],
                                               "Roughness": sep.outputs["Green"],
                                               "Metallic": sep.outputs["Blue"],
                                               "Normal": nmap.outputs["Normal"]})
    out = g.node("ShaderNodeOutputMaterial")
    g.put(out.inputs["Surface"], bsdf.outputs[0])
    occ = g.node("ShaderNodeGroup", node_tree=_gltf_group())
    g.put(occ.inputs["Occlusion"], sep.outputs["Red"])
    px = np.empty(len(bc.image.pixels), np.float32)
    bc.image.pixels.foreach_get(px)
    rgba = px.reshape(-1, 4)
    used = rgba[rgba[:, :3].sum(axis=1) > 0.003]
    mat.diffuse_color = (*(used[:, :3].mean(axis=0) if len(used) else (0.1,) * 3), 1.0)
    return mat


def apply_materials(textures, sets, sources=(), images=()):
    for objects in sets.values():
        for ob in objects:
            ob.data.materials.clear()
    for name in sources:
        m = bpy.data.materials.get(name)
        if m is not None:
            bpy.data.materials.remove(m)
    for name in images:
        img = bpy.data.images.get(name)
        if img is not None:
            bpy.data.images.remove(img)
    for name, objects in sets.items():
        mat = set_material(textures, name)
        for ob in objects:
            me = ob.data
            me.materials.append(mat)
            for p in me.polygons:
                p.material_index = 0
    for alternate, name in textures.alternates.items():
        mat = set_material(textures, name, alternate)
        mat.use_fake_user = True


def use_alternate(textures, name, alternate=None):
    mat = bpy.data.materials[textures.material(alternate or name)]
    for n in textures.sets[name]:
        bpy.data.objects[n].data.materials[0] = mat
