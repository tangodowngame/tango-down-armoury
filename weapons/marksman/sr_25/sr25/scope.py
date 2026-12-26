"""The shared 10x telescope, in this rifle's own two rings.

The shared set carries the M24's low rings too, and its picture and UVs cover all three pieces. They are
lent to the build while the set is loaded, then taken away."""
from dataclasses import replace

import bpy
from attachments import shading as attachment_shading
from attachments.placing import fitted
from attachments.scope_10x import SCOPE

from . import frame, shading
from .frame import PREFIX, SCOPE_AT, SCOPE_AXIS, made, mm

RINGS = replace(SCOPE, height=SCOPE_AXIS, ring_spacing=102.8, ring_width=16.6)
LENT = PREFIX + "_" + SCOPE.name + "Rings"
AT = (SCOPE_AT[0], SCOPE_AT[1], SCOPE_AT[2] + mm(SCOPE_AXIS - SCOPE.height))


def _rings(bm):
    x, y, z = SCOPE_AT
    RINGS._rings(bm)
    for v in bm.verts:  # the bolts' heads are on the right here
        v.co = (x - v.co.x, y + v.co.y, z + v.co.z)


def build():
    rings = made.into(frame.SCOPE)("ScopeRings", _rings, shading.RINGS, 0.2, SCOPE_AT, 179, segments=1)
    SCOPE._crease(rings, 30)
    lent = SCOPE.place(frame.SCOPE, PREFIX, AT)
    for ob in list(lent.children):
        offset = ob.location + lent.location
        ob.parent = rings
        ob.location = offset - rings.location
    take_back()


def lend():
    ob = fitted(LENT, frame.SCOPE, SCOPE._rings, attachment_shading.material("Scope10xRings"), AT)
    SCOPE._crease(ob, 30)


def take_back():
    ob = bpy.data.objects[LENT]
    me = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
