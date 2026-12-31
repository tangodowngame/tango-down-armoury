import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, mm, outline
from .shading import name

HOUSING = (
    (181, 272), (181, 216), (185, 185), (195, 136), (196, 133), (238, 134), (240, 130),
    (491, 127), (512, 132), (555, 224), (558, 276), (491, 276), (470, 224), (459, 196),
    (453, 194), (370, 208), (338, 211), (297, 218), (286, 226), (259, 226), (255, 228),
    (250, 236), (250, 244), (256, 250), (257, 272),
)
WINDOW = ((458, 163), (512, 164), (513, 178), (500, 179), (446, 179), (444, 175), (444, 166),
          (446, 164))
# The way through the back of the housing for the magazine, which is tipped up at its back by
# MAG_TIPS about the foot of its front end before it is drawn out: its roof is as much above the
# magazine there as that lifts it, and a millimetre more. INFERRED, but the magazine must pass.
MAG_TIPS = math.radians(5.5)
MAG_WAY = (440, 575)
MAG_WAY_HALF = frame.MAG_HALF + mm(0.7)
MAG_CROWN_Z = frame.MAG_TOP_Z + mm(1.2)
RAIL = ((181, 270), (558, 270), (558, 292), (548, 302), (492, 302), (490, 333), (181, 333))
SIGHT = ((240, 93), (430, 93), (430, 113), (434, 121), (440, 126), (440, 132), (240, 132))
SIDE_RAIL = ((262, 150), (438, 148), (440, 152), (440, 190), (262, 193))
SIDE_RAIL_PROUD = mm(2.5)
SIDE_RAIL_SLOTS = (300, 318, 336, 354, 372, 390)
SIDE_RAIL_SCREWS = ((285, 170), (418, 170))
RING = (226, 160)
RING_R = mm(7.5)
TRACK = ((300, 304), (490, 304), (490, 327), (300, 327))
HIDER = ((80, 9.6), (125, 9.6), (125, 10.3), (131, 10.3), (131, 8.4), (145, 8.4))
HIDER_SLOTS = 4
HIDER_SLOT = (86, 120)
HIDER_SLOT_W = mm(2.6)
BARREL_R = mm(7.5)


def _poly(cols_rows):
    return outline(cols_rows)


def _housing(bm):
    mesh.slab(bm, _poly(HOUSING), -frame.HOUSING_HALF, frame.HOUSING_HALF, mm(2.0))


def _housing_cuts(bm):
    w = frame.HOUSING_HALF + mm(2)
    mesh.prism(bm, _poly(WINDOW), -w, w)
    mesh.prism(bm, magazine_way(), -MAG_WAY_HALF, MAG_WAY_HALF)


def magazine_way():
    """The side of the opening, as (y, z)."""
    front, back = (Y(c) for c in MAG_WAY)
    floor = frame.MAG_BOTTOM_Z - mm(0.3)
    roof = [(y, MAG_CROWN_Z + (y - frame.MAG_FRONT_Y) * math.sin(MAG_TIPS) + mm(1.0))
            for y in (back, front)]
    return [(front, floor), (back, floor)] + roof


def _side_rails(bm):
    h = frame.HOUSING_HALF
    profile = [P(c, r) for c, r in SIDE_RAIL]
    for side in (1, -1):
        a, b = side * (h - mm(1.0)), side * (h + SIDE_RAIL_PROUD)
        mesh.prism(bm, profile, min(a, b), max(a, b))
        y, z = P(*RING)
        mesh.cylinder(bm, (side * (h - mm(1.0)), y, z), (side * (h + mm(1.6)), y, z),
                      RING_R, 20, r_in=mm(3.0))


def rail_screws(bm):
    x = frame.HOUSING_HALF + SIDE_RAIL_PROUD
    for side in (1, -1):
        for c, r in SIDE_RAIL_SCREWS:
            y, z = P(c, r)
            mesh.cylinder(bm, (side * (x - mm(0.5)), y, z), (side * (x + mm(1.2)), y, z),
                          mm(2.8), 12)


def _side_rail_cuts(bm):
    h = frame.HOUSING_HALF + SIDE_RAIL_PROUD
    z0, z1 = P(0, 172)[1], P(0, 145)[1]
    for c in SIDE_RAIL_SLOTS:
        y0, y1 = Y(c) - mm(1.3), Y(c) + mm(1.3)
        for side in (1, -1):
            a, b = side * (h - mm(1.0)), side * (h + mm(1))
            mesh.box(bm, (min(a, b), y0, z0), (max(a, b), y1, z1))


def _track(bm):
    profile = [P(c, r) for c, r in TRACK]
    h = frame.RAIL_HALF
    for side in (1, -1):
        a, b = side * (h - mm(1.0)), side * (h + mm(1.2))
        mesh.prism(bm, profile, min(a, b), max(a, b))


def _rail(bm):
    mesh.slab(bm, _poly(RAIL), -frame.RAIL_HALF, frame.RAIL_HALF, mm(2.0))


def _sight(bm):
    mesh.slab(bm, _poly(SIGHT), -frame.SIGHT_HALF, frame.SIGHT_HALF, mm(1.5))


def _barrel(bm):
    z = frame.BORE_Z
    y0 = Y(HIDER[0][0])
    profile = [(0.0, mm(3.2))] + [(Y(c) - y0, mm(r)) for c, r in HIDER]
    mesh.lathe(bm, profile, (0, y0, z), (0, 1, 0), 24)
    mesh.cylinder(bm, (0, Y(HIDER[-1][0]) - mm(1), z), (0, Y(200), z), BARREL_R, 24)


def _barrel_cuts(bm):
    z = frame.BORE_Z
    y0, y1 = Y(HIDER_SLOT[0]), Y(HIDER_SLOT[1])
    for k in range(HIDER_SLOTS):
        a = math.pi / 4 + k * 2 * math.pi / HIDER_SLOTS
        section = mesh.radial_block(0.0, z, a, mm(5.0), mm(12.0), HIDER_SLOT_W)
        mesh.extrude_y(bm, section, y0, y1)


def build():
    rec = name("Receiver")
    housing = finish(part("P90_Housing", "Base", _housing, rec), mm(0.6), cut=_housing_cuts)
    rail = finish(part("P90_Rail", "Base", _rail, rec), mm(0.5))
    sight = frame.weld(finish(part("P90_Sight", "Base", _sight, rec), mm(0.5)))
    rails = finish(part("P90_SideRails", "Base", _side_rails, rec), mm(0.3), segments=1,
                   cut=_side_rail_cuts)
    track = finish(part("P90_Track", "Base", _track, name("Steel")), mm(0.3))
    barrel = finish(part("P90_Barrel", "Base", _barrel, name("Steel")), mm(0.3),
                    cut=_barrel_cuts)
    return housing, rail, sight, rails, track, barrel
