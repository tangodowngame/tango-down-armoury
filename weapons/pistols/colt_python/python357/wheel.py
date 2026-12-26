"""The crane, the cylinder that turns on it, the ejector and the six rounds."""
from weapon_kit import mesh
from weapon_kit.pistol import TURNED, attach, fine_cut, fuse, round357
from weapon_kit.revolver import polish

from . import frame, receiver, shading
from .frame import CYL, HINGE, Y, Z, made, mm

STAR_R, STAR_DEEP = mm(10.2), mm(2.2)
ROD, HEAD = 1.5, 2.4
ROD_LINE = ((154.0, 0.0), (154.0, 1.9), (155.4, HEAD), (163.6, HEAD), (164.6, 1.9), (164.8, 1.35), (169.0, 1.35), (169.2, 1.9), (170.2, HEAD), (185.6, HEAD), (187.0, 1.9), (187.2, ROD), (409.0, ROD))


def _arm(bm):
    contour = [(mm(receiver.GROOVE_HALF), 0.0), *((mm(x), Z(r)) for x, r in receiver.CRANE), *((mm(x), Z(r)) for x, r in receiver.hub_points()[:1])]
    mesh.extrude_y(bm, HINGE.section(contour, mm(-3.9), receiver.crane_top(), mm(2.95)), Y(243.3), Y(receiver.SIDE_FRONT))


def _behind(bm):
    """Behind the arm only the hub goes on, under the cylinder."""
    mesh.box(bm, (-mm(25), Y(frame.WINDOW[0]), Z(155.4)), (mm(25), Y(320), Z(60)))


def _collar(bm):
    mesh.cylinder(bm, (0, Y(295.2), CYL.z), (0, CYL.front - mm(0.12), CYL.z), mm(3.2), 12)


def _rod_hole(r):
    return lambda bm: mesh.cylinder(bm, (0, Y(238), CYL.z), (0, Y(304), CYL.z), mm(r), 12)


def build():
    axis = (0.0, CYL.rear, CYL.z)
    crane = made("Crane", _arm, shading.FRAME, 0.2, (HINGE.x, Y(302), HINGE.z), angle=TURNED, segments=1)
    for cut in (receiver._slope, _behind):
        fine_cut(crane, cut)
    collar = made("CraneCollar", _collar, shading.BARE, 0.2, (0.0, Y(296), CYL.z), angle=TURNED, segments=1)
    attach(collar, crane)
    for part, r in ((crane, ROD + 0.12), (collar, ROD + 1.2)):
        fine_cut(part, _rod_hole(r))
        polish(part, 33)

    body = made("Cylinder", CYL.body(segs=60), shading.BLUE, 0.2, axis, angle=TURNED, segments=1)
    attach(body, crane)
    seat, bore = CYL.recess(STAR_R + mm(0.12), STAR_DEEP + mm(0.12), mm(ROD + 0.25), segs=24)
    turn = -12.5
    for cut in (CYL.flutes(Y(384.5), mm(4.1), mm(1.9), mm(8.4), segs=24), CYL.chambers(), seat, bore, CYL.leads(Y(394), Y(407), turn, steps=2), CYL.notches(Y(392.4), Y(408), turn)):
        fine_cut(body, cut)
    polish(body, 30)

    ejector = made("Ejector", fuse(CYL.star(STAR_R, STAR_DEEP, bend=4), CYL.ratchet(mm(4.3), mm(1.1)), CYL.rod([(Y(c), mm(r)) for c, r in ROD_LINE], segs=12)),
                   shading.ROD, 0.2, axis, angle=TURNED, segments=1)
    attach(ejector, body)
    polish(ejector, 33)

    for k in range(CYL.count):
        at = CYL.at(k, CYL.rear + mm(round357.RIM + 0.03))
        shell = made("Round_%d" % (k + 1), lambda bm: round357.build(bm, at, segs=16), (shading.BRASS, shading.COPPER), 0.2, at, angle=TURNED, segments=1)
        polish(shell, 33)
        attach(shell, body)
