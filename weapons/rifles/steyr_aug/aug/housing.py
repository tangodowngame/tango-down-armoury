import math

import bmesh
from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import fitted
from .frame import R
from .shading import material

mm = mesh.mm_


LOOP_CENTRE = (346.0, 147.0)
LOOP_HALF = (6.5, 20.0)
LOOP_LEAN = 20.0
LOOP_X = 31.0


def _ring_tube(bm, pts, r, segs):
    n = len(pts)
    rings = []
    for i, p in enumerate(pts):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        u = Vector((1.0, 0.0, 0.0))
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rings.append([bm.verts.new(p + (u * math.cos(a) + v * math.sin(a)) * r)
                      for a in (2 * math.pi * k / segs for k in range(segs))])
    for i in range(n):
        r0, r1 = rings[i], rings[(i + 1) % n]
        for k in range(segs):
            mesh._face(bm, (r0[k], r0[(k + 1) % segs], r1[(k + 1) % segs], r1[k]))


def build_loop(bm):
    cy, cz = LOOP_CENTRE
    pts = []
    lean = math.radians(LOOP_LEAN)
    for i in range(16):
        a = 2 * math.pi * i / 16
        dy, dz = LOOP_HALF[0] * math.cos(a), LOOP_HALF[1] * math.sin(a)
        y = cy + dy * math.cos(lean) + dz * math.sin(lean)
        z = cz - dy * math.sin(lean) + dz * math.cos(lean)
        pts.append(Vector((mm(LOOP_X), *R(y, z))))
    _ring_tube(bm, pts, mm(1.8), 8)
    y, z = cy + LOOP_HALF[1] * math.sin(lean) * -0.8, cz - LOOP_HALF[1] * 0.8
    mesh.cylinder(bm, (mm(23.0), *R(y, z)), (mm(LOOP_X), *R(y, z)), mm(3.0), 8)


BUTTON_Y, BUTTON_Z = (80.5, 97.5), (10.5, 23.5)
FLANK = ((9.0, 23.3), (26.0, 29.2))
PROUD = 0.8


def _flank_x(z):
    (z0, x0), (z1, x1) = FLANK
    return x0 + (x1 - x0) * (z - z0) / (z1 - z0) + PROUD


def build_button(bm):
    (y0, y1), (z0, z1) = BUTTON_Y, BUTTON_Z
    pts = []
    for x_sign in (-1.0, 1.0):
        for y in (y0, y1):
            for z in (z0, z1):
                pts.append(bm.verts.new((mm(x_sign * _flank_x(z)), mm(y), mm(z))))
    faces = ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4),
             (1, 5, 7, 3))
    for f in faces:
        bm.faces.new([pts[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)


def build():
    fitted.furniture(material("Stock"))
    fitted.pins(material("Steel"))
    finish(part("AUG_Button", "Base", build_button, material("Steel")), mm(0.6))
    finish(part("AUG_SlingLoop", "Base", build_loop, material("Steel")), mm(0.3), angle=50.0)
