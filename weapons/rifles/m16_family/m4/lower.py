from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

BODY = [(948, 345), (1012, 345), (1012, 492), (1880, 492), (1903, 515), (1910, 815),
        (1895, 842), (1560, 842), (1546, 822), (1546, 748), (1250, 748), (1062, 740),
        (1000, 712), (962, 662), (948, 600)]
WELL = [(1574, 470), (1880, 470), (1888, 860), (1574, 860)]
GUARD = [(1532, 748), (1518, 838), (1478, 860), (1295, 860), (1258, 828), (1252, 748)]


def _body(bm):
    mesh.slab(bm, [P(c, r) for c, r in BODY], -frame.LOWER_HALF, frame.LOWER_HALF, mm(1.2))
    well = [P(1546, 494), P(1903, 494), P(1910, 815), P(1895, 842), P(1560, 842),
            P(1546, 822)]
    mesh.slab(bm, well, -frame.WELL_HALF, frame.WELL_HALF, mm(1.5))
    mesh.cylinder(bm, (0, frame.RECEIVER_REAR_Y, frame.TUBE_Z),
                  (0, Y(1012), frame.TUBE_Z), frame.TUBE_R + mm(3.5), 24)
    mesh.slab(bm, [P(950, 480), P(1040, 480), P(1040, 560), P(950, 560)],
              -mm(13.5), mm(13.5), mm(1.0))


def _well_cut(bm):
    mesh.prism(bm, [P(c, r) for c, r in WELL], -frame.WELL_HALF + mm(2.6),
               frame.WELL_HALF - mm(2.6))


def _guard(bm):
    mesh.slab(bm, mesh.strip([P(c, r) for c, r in GUARD], mm(4.5)), -mm(6.5), mm(6.5),
              mm(1.5))


def _pin(y, z, half):
    def build(bm):
        mesh.cylinder(bm, (-half, y, z), (half, y, z), mm(3.0), 12)
        mesh.cylinder(bm, (half, y, z), (half + mm(1.0), y, z), mm(4.2), 12)
    return build


def _mag_release(bm):
    y, z = P(1525, 615)
    mesh.cylinder(bm, (-frame.WELL_HALF - mm(3.5), y, z), (-frame.WELL_HALF, y, z), mm(4.8), 16)


def _bolt_catch(bm):
    prof = [P(1555, 520), P(1640, 520), P(1650, 560), P(1600, 640), P(1560, 640)]
    mesh.slab(bm, prof, frame.WELL_HALF, frame.WELL_HALF + mm(2.5), mm(0.8))


def build():
    body = part("M4_Lower", "Base", _body, "M4_Anodised")
    finish(body, mm(0.6), segments=1, cut=_well_cut)
    guard = part("M4_TriggerGuard", "Base", _guard, "M4_Anodised", parent=body)
    finish(guard, mm(0.4), segments=1)
    for name, (y, z) in (("M4_PivotPin", frame.PIVOT_PIN),
                         ("M4_TakedownPin", frame.TAKEDOWN_PIN)):
        pin = part(name, "Base", _pin(y, z, frame.LOWER_HALF + mm(2.0)), "M4_Steel",
                   origin=(0.0, y, z), parent=body)
        finish(pin, mm(0.3), segments=1)
    rel = part("M4_MagRelease", "Base", _mag_release, "M4_Steel",
               origin=(-frame.WELL_HALF, Y(1525), Z(615)), parent=body)
    finish(rel, mm(0.4), segments=1)
    catch = part("M4_BoltCatch", "Base", _bolt_catch, "M4_Anodised",
                 origin=(frame.WELL_HALF, Y(1600), Z(540)), parent=body)
    finish(catch, mm(0.4), segments=1)
    return body
