"""The M16A2's own copies of four shared parts.

Each holds faces that lie within a millimetre of others, or that have no area. The M4A1 and M16A4
keep the shared meshes as they were shipped; these copies are cleaned instead."""
import math

import bmesh
import bpy
from mathutils import Vector

from . import frame, reuse
from .frame import mm

COLLECTION = "Base_M16A2"


def _nudge(bm, wanted, distance):
    """Moves every loose part that `wanted` picks along its own normals."""
    found = [isl for isl in reuse.islands(bm) if wanted(isl)]
    assert len(found) == 1, "expected one loose part, found %d" % len(found)
    bm.normal_update()
    for v, n in [(v, v.normal.copy()) for v in found[0]]:
        v.co += n * distance


def _span(verts, axis):
    return min(v.co[axis] for v in verts), max(v.co[axis] for v in verts)


def _port_cover(bm):
    """The latch's plate stands clear of the door."""
    out = Vector((-0.908, 0.0, 0.419))
    plates = [isl for isl in reuse.islands(bm)
              if _span(isl, 1)[1] - _span(isl, 1)[0] < mm(12) and _span(isl, 2)[1] < mm(56)]
    assert plates, "the port cover's latch was not found"
    for v in {v for isl in plates for v in isl}:
        v.co += out * mm(0.15)


def _cap(bm):
    """The swivel's pin block, a little smaller inside the lug that holds it."""
    _nudge(bm, lambda isl: _span(isl, 0)[1] < mm(8), -mm(0.25))


def _nut(bm):
    """Its hub, opened a little round the barrel's chamber end."""
    for v in bm.verts:
        r = math.hypot(v.co.x, v.co.z - frame.BORE_Z)
        if v.co.y > mm(-155) and r < mm(14.3):
            v.co.x *= mm(14.45) / r
            v.co.z = frame.BORE_Z + (v.co.z - frame.BORE_Z) * mm(14.45) / r


def _charging_handle(bm):
    """Two slivers along one edge give way to the vertices they joined."""
    slivers = [f for f in bm.faces if f.calc_area() < 1e-10]
    line = sorted({v for f in slivers for v in f.verts}, key=lambda v: v.co.z)
    assert len(line) == 4, "the charging handle's slivers were not found"
    bmesh.ops.delete(bm, geom=slivers, context="FACES_ONLY")
    first, last = line[0], line[-1]
    edge = bm.edges.get((first, last))
    start = first
    for v in line[1:-1]:
        t = (v.co - start.co).length / (last.co - start.co).length
        _, new = bmesh.utils.edge_split(edge, start, t)
        new.co = v.co
        start = new
        edge = bm.edges.get((new, last))
    bmesh.ops.remove_doubles(bm, verts=[v for v in bm.verts if any(
        (v.co - w.co).length < 1e-7 for w in line)], dist=1e-6)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4],
                          quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if e.is_wire], context="EDGES")


def build():
    upper, barrel = bpy.data.objects["M16A2_Upper"], bpy.data.objects["M16_Barrel"]
    for source, name, parent, edit in (
            ("M4_PortCover", "M16A2_PortCover", upper, _port_cover),
            ("M4_ChargingHandle", "M16A2_ChargingHandle", upper, _charging_handle),
            ("M16_BarrelNut", "M16A2_BarrelNut", barrel, _nut),
            ("M16_HandguardCap", "M16A2_HandguardCap", barrel, _cap)):
        reuse.smooth(reuse.copy(source, name, COLLECTION, parent=parent, edit=edit))
