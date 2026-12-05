import bpy

from weapon_kit import scene


def union(ob, build):
    origin = scene.world(ob)
    me = scene._mesh(scene.CUT_PREFIX + ob.name + "_Union", build, origin)
    helper = bpy.data.objects.new(me.name, me)
    bpy.data.collections[scene.CUTTERS].objects.link(helper)
    scene._parent(helper, ob, origin)
    helper.display_type = "WIRE"
    helper.hide_render = True
    mod = ob.modifiers.new("Union", "BOOLEAN")
    mod.operation, mod.solver, mod.object = "UNION", "EXACT", helper
    mod.use_self = True
    mod.use_hole_tolerant = True
    return ob
