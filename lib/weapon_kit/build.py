import bpy
from mathutils import Vector

from . import bake, scene, uv


def texture(textures, boosts=None, rebake=False, recolour=None, sources=(), images=(), apart=False):
    state = uv.shown_all()
    meshes = [ob for ob in bpy.data.objects
              if ob.type == "MESH" and not ob.name.startswith(scene.CUT_PREFIX)]
    uv.apply_stacks(meshes)
    sets = {name: [bpy.data.objects[n] for n in parts] for name, parts in textures.sets.items()}
    missing = textures.missing_shipped()
    if missing:
        raise FileNotFoundError("%s: shipped sets' images missing: %s"
                                % (textures.prefix, ", ".join(missing)))
    for name, load in textures.shipped.items():
        load(sets[name])
    own = {n: obs for n, obs in sets.items() if n not in textures.shipped}
    base = {n: obs for n, obs in own.items() if n not in textures.variant_sets}
    texel = uv.unwrap_sets(base, boosts, apart=apart)
    low = min(d["px_per_m"] for d in texel.values())
    for name in (n for n in textures.variant_sets if n in own):
        texel.update(uv.unwrap_sets({name: sets[name]}, boosts, ceiling=low, apart=apart))
    if rebake or not textures.images_present():
        bake.bake_all(textures, own, recolour)
    bake.apply_materials(textures, sets, sources, images)
    uv.put_back(state)
    return texel


def show(names, shown):
    for name in names:
        c = bpy.data.collections[name]
        c.hide_render = c.hide_viewport = not shown


def bounds(collections):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for name in collections:
        for ob in bpy.data.collections[name].objects:
            for v in ob.data.vertices:
                p = ob.matrix_world @ v.co
                lo = Vector(map(min, lo, p))
                hi = Vector(map(max, hi, p))
    return lo, hi


def bounds_of(obs):
    pts = [ob.matrix_world @ v.co for ob in obs for v in ob.data.vertices]
    return (Vector(map(min, *pts)), Vector(map(max, *pts)))


def tris(ob, evaluated=True):
    if not evaluated:
        return sum(len(p.vertices) - 2 for p in ob.data.polygons)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    n = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    return n


def all_tris(meshes):
    hidden = {c.name: (c.hide_viewport, c.hide_render) for c in bpy.data.collections
              if c.name != scene.CUTTERS}
    for name in hidden:
        bpy.data.collections[name].hide_viewport = False
    bpy.context.view_layer.update()
    counts = {ob.name: tris(ob) for ob in meshes}
    for name, (hv, hr) in hidden.items():
        c = bpy.data.collections[name]
        c.hide_viewport, c.hide_render = hv, hr
    bpy.context.view_layer.update()
    return counts
