from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

HOUSING = [(218, 102), (402, 102), (402, 130), (396, 137), (218, 137)]
HOUSING_PANEL = (262, 358, 112, 128)
SCREWS = ((337, 118), (386, 118))
PIN = (233, 122)
GRIP = [(238, 132), (325, 132), (322, 140), (322, 272), (328, 277), (328, 283), (245, 283),
        (236, 276), (233, 262), (233, 205), (238, 200)]
GRIP_PANEL = [(240, 148), (318, 148), (318, 272), (247, 276), (238, 266), (238, 205)]
GUARD = [(401, 137), (401, 183), (395, 191), (385, 193), (350, 193), (326, 175)]
TRIGGER = [(348, 138), (345, 150), (347, 163), (355, 173), (364, 178)]
TRIGGER_PIVOT = (348.0, 140.0)
SAFETY = [(231, 148), (240, 148), (240, 204), (234, 204), (230, 196), (229, 170)]
SAFETY_PIVOT = (236.0, 150.0)
SELECTOR = (304.0, 120.0)
CATCH = [(237, 266), (253, 266), (253, 287), (240, 287), (237, 280)]


def _housing(bm):
    mesh.slab(bm, [P(c, r) for c, r in HOUSING], -frame.HOUSING_HALF, frame.HOUSING_HALF,
              mm(1.5))


def _pins(bm):
    for c, r in SCREWS + (PIN,):
        y, z = P(c, r)
        for s in (-1, 1):
            mesh.cylinder(bm, (s * (frame.HOUSING_HALF - mm(2.0)), y, z),
                          (s * (frame.HOUSING_HALF + mm(1.2)), y, z),
                          mm(2.8) if (c, r) == PIN else mm(2.2), 12)


def _panel_cut(bm):
    c0, c1, r0, r1 = HOUSING_PANEL
    panel = mesh.fillet([P(c0, r0), P(c1, r0), P(c1, r1), P(c0, r1)], mm(3.0), 3)
    for s in (-1, 1):
        a, b = s * (frame.HOUSING_HALF - mm(0.7)), s * (frame.HOUSING_HALF + mm(1.0))
        mesh.prism(bm, panel, min(a, b), max(a, b))


def _grip_frame(bm):
    mesh.slab(bm, [P(c, r) for c, r in GRIP], -frame.GRIP_FRAME_HALF, frame.GRIP_FRAME_HALF,
              mm(2.0))


def _well_cut(bm):
    c0, c1 = frame.MAG_BACK_COL - 2, frame.MAG_FRONT_COL + 1.5
    mesh.prism(bm, [P(c0, 134), P(c1, 134), P(c1, 290), P(c0, 290)],
               -frame.MAG_HALF - mm(0.8), frame.MAG_HALF + mm(0.8))


def _grip_panels(bm):
    pts = mesh.fillet([P(c, r) for c, r in GRIP_PANEL], mm(4.0), 3)
    for s in (-1, 1):
        a, b = s * (frame.GRIP_FRAME_HALF - mm(1.0)), s * frame.GRIP_HALF
        mesh.slab(bm, pts, min(a, b), max(a, b), mm(1.6))


def _guard(bm):
    mesh.slab(bm, mesh.strip([P(c, r) for c, r in GUARD], mm(2.8)), -mm(4.5), mm(4.5),
              mm(0.8))


def _trigger(bm):
    mesh.slab(bm, mesh.strip([P(c, r) for c, r in TRIGGER], [mm(4.5), mm(4.2), mm(3.8),
                                                             mm(3.2), mm(2.6)]),
              -mm(3.0), mm(3.0), mm(0.9))


def _safety(bm):
    mesh.slab(bm, [P(c, r) for c, r in SAFETY], -mm(7.0), mm(7.0), mm(1.5))


def _selector(bm):
    y, z = P(*SELECTOR)
    x = frame.HOUSING_HALF
    mesh.slab(bm, mesh.fillet([(y - mm(4.5), z - mm(3.5)), (y + mm(4.5), z - mm(3.5)),
                               (y + mm(4.5), z + mm(3.5)), (y - mm(4.5), z + mm(3.5))],
                              mm(1.8), 2), x - mm(1.0), x + mm(2.2), mm(0.6))


def _catch(bm):
    mesh.slab(bm, [P(c, r) for c, r in CATCH], frame.GRIP_FRAME_HALF + mm(0.5),
              frame.GRIP_HALF + mm(1.5), mm(0.8))


def build():
    housing = part("UZI_Housing", "Base", _housing, "UZI_Steel")
    finish(housing, mm(0.5), segments=1, cut=_panel_cut)
    pins = part("UZI_HousingPins", "Base", _pins, "UZI_Steel", parent=housing)
    finish(pins, mm(0.3), segments=1)
    grip = part("UZI_GripFrame", "Base", _grip_frame, "UZI_Steel", parent=housing)
    finish(grip, mm(0.6), segments=1, cut=_well_cut)
    panels = part("UZI_GripPanels", "Base", _grip_panels, "UZI_Furniture", parent=housing)
    panels["ribs"] = 2
    finish(panels, mm(0.6), segments=1)
    guard = part("UZI_TriggerGuard", "Base", _guard, "UZI_Steel", parent=housing)
    finish(guard, mm(0.3), segments=1)
    trigger = part("UZI_Trigger", "Base", _trigger, "UZI_Blued",
                   origin=(0.0, *P(*TRIGGER_PIVOT)), parent=housing)
    finish(trigger, mm(0.3), segments=1)
    safety = part("UZI_GripSafety", "Base", _safety, "UZI_Steel",
                  origin=(0.0, *P(*SAFETY_PIVOT)), parent=housing)
    finish(safety, mm(0.4), segments=1)
    selector = part("UZI_Selector", "Base", _selector, "UZI_Blued",
                    origin=(frame.HOUSING_HALF, *P(*SELECTOR)), parent=housing)
    finish(selector, mm(0.3), segments=1)
    catch = part("UZI_MagRelease", "Base", _catch, "UZI_Blued",
                 origin=(frame.GRIP_HALF, *P(245, 270)), parent=housing)
    finish(catch, mm(0.3), segments=1)
    return housing
