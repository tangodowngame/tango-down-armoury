from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import fitted
from .frame import R, RY, RZ
from .shading import material

mm = mesh.mm_

HANDLE_PIVOT = (40.0, -110.0, 195.0)
TRIGGER_PIN = (14.0, 154.0)
TRIGGER = ((0.5, 129.2, 1.2), (6.0, 128.4, 4.0), (10.5, 130.5, 4.0), (15.5, 141.0, 6.0),
           (17.0, 160.5, 0.0), (3.2, 160.5, 0.0), (3.6, 152.0, 6.0), (4.6, 144.0, 8.0),
           (3.6, 137.0, 6.0), (1.6, 132.0, 3.0))
TRIGGER_EDGE = 3.0
SAFETY = (32.5, 158.5, -23.0, 29.5, 5.2)
CATCH_PIVOT = (218.0, 118.0)
CATCH = ((216.0, 121.0), (238.0, 114.0), (259.0, 101.0))
BOLT_FACE_Y = 150.0
CARRIER = ((150.0, 176.0, 1.5), (262.0, 176.0, 1.5), (262.0, 198.0, 1.5),
           (150.0, 198.0, 1.5))
RODS = ((9.4, 174.0), (-9.4, 174.0))


def build_trigger(bm):
    mesh.slab(bm, [R(y, z) + (mm(r),) for y, z, r in TRIGGER], mm(-8.6), mm(8.6),
              mm(TRIGGER_EDGE), steps=3, segs=4)


def build_safety(bm):
    y, z, x0, x1, r = SAFETY
    mesh.cylinder(bm, (mm(x0), RY(y), RZ(z)), (mm(x1), RY(y), RZ(z)), mm(r), 24)


def build_catch(bm):
    mesh.slab(bm, mesh.strip([R(*p) for p in CATCH], mm(7.0)), mm(-9.0), mm(9.0), mm(2.5))


def build_carrier(bm):
    mesh.slab(bm, [R(y, z) + (mm(r),) for y, z, r in CARRIER], mm(-12.0), mm(12.0), mm(2.0))
    for x, z in RODS:
        mesh.cylinder(bm, (mm(x), RY(110.0), RZ(z)), (mm(x), RY(262.0), RZ(z)), mm(3.0), 8)


def build():
    fitted.handle("AUG_ChargingHandle", material("Stock"),
               (mm(HANDLE_PIVOT[0]), *R(*HANDLE_PIVOT[1:])))
    finish(part("AUG_Trigger", "Base", build_trigger, material("Stock"),
                origin=(0.0, *R(*TRIGGER_PIN))), mm(0.5), angle=50.0)
    finish(part("AUG_Safety", "Base", build_safety, material("Steel"),
                origin=(0.0, *R(*SAFETY[:2]))), mm(0.6))
    finish(part("AUG_MagRelease", "Base", build_catch, material("Steel"),
                origin=(0.0, *R(*CATCH_PIVOT))), mm(0.6))
    finish(part("AUG_BoltCarrier", "Base", build_carrier, material("Steel"),
                origin=(0.0, RY(BOLT_FACE_Y), RZ(186.0))), mm(0.5), angle=50.0)
