"""The MAC-10's 30-round .45 magazine: straight, plain and wide, narrowing at the top to a single round.
Origin: the middle of its back edge where it leaves the housing. Its front is towards -Y."""
from mathutils import Matrix

from weapon_kit import mesh, wear
from weapon_kit.maker import Maker
from weapon_kit.pistol import magazine as box
from weapon_kit.shapes import crease

from . import round45

mm = mesh.mm_

SET, PREFIX, COLLECTION = "MAC10Mag30", "MAC10MAG", "Mag_MAC10"
FINISH = "MAC10Steel"
DEPTH, HALF = mm(36.2), mm(12.7)
LIPS, FOOT = mm(111.6), -mm(135.6)
COLUMN = box.Column(-DEPTH, 0.0, 0.0, 0.0)
# (height, half width, front inset, back inset, front and back corner radii in mm)
BODY = ((FOOT, 12.4, 0.3, 0.3, 5.2, 1.4), (FOOT + mm(0.6), 12.7, 0.0, 0.0, 5.4, 1.5), (mm(76), 12.7, 0.0, 0.0, 5.4, 1.5), (mm(98), 9.4, 0.2, 0.0, 4.6, 1.5),
        (mm(106), 8.3, 0.6, 0.0, 4.2, 1.5), (LIPS - mm(1), 7.6, 1.2, 0.2, 3.4, 1.4), (LIPS, 7.1, 1.5, 0.4, 2.8, 1.2))
TOP_ROUND = LIPS - mm(5.2)


def _body(bm):
    box.body(bm, COLUMN, [(z, *(mm(v) for v in rest)) for z, *rest in BODY], corner=4)


def _mouth(bm):
    box.mouth(bm, COLUMN, LIPS, mm(20), mm(4.9), mm(1.5))


def _throat(bm):
    box.throat(bm, COLUMN, LIPS, mm(7.0), mm(20))


def _plate(bm):
    """The sliding floor plate, short of the body at both ends, and the lip behind it."""
    box.floorplate(bm, -DEPTH + mm(8.6), -mm(2.6), mm(10.4), lambda y: FOOT + mm(1), lambda y: FOOT - mm(1.9), mm(3.0), mm(3.0), mm(0.7), 3)
    mesh.box(bm, (-mm(8.0), -mm(2.0), FOOT + mm(1.15)), (mm(8.0), mm(1.3), FOOT + mm(2.5)))


def _rounds(bm):
    for x, z, arc, sides in ((0.0, TOP_ROUND, (-125.0, 125.0), 12), (mm(2.6), TOP_ROUND - mm(11.9), (-60.0, 60.0), 6)):
        round45.build(bm, (x, -mm(1.7), z), (0, -1, 0.045), (0, 0, 1), 0, 1, sides=sides, arc=arc)


def paint(g, co, m, col, rough, w):
    m["rub"] = wear.edges(g, co, m, mm(0.7), 0.6)
    return col, rough, g.math("MULTIPLY", m["rub"], 0.75), None


def place(matrix, material, collection=COLLECTION, prefix=PREFIX):
    """Made upright at the scene's origin and then moved, so the cuts come out the same on every gun and
    the saved UVs fit."""
    made = Maker(prefix, collection)
    body = made("Mag30", _body, material(FINISH), 0.2, angle=50, segments=1, first=(_throat,), cut=_mouth)
    crease(made("Floorplate", _plate, material(FINISH), 0.2, angle=179, segments=1, parent=body), 40)
    made("Rounds", _rounds, [material("Brass"), material("Copper")], 0.05, angle=179, segments=1, parent=body)
    body.location = Matrix(matrix).to_translation()
    return body
