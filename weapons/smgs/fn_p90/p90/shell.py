import bmesh
from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, mm, outline
from .receiver import rail_screws
from .shading import name

LOWER = (
    (184, 331), (490, 331), (890, 331), (895, 345), (900, 470), (881, 472), (754, 513),
    (743, 527), (650, 527), (607, 519), (585, 511), (565, 501), (536, 481), (511, 456),
    (502, 450), (495, 448), (464, 448), (453, 452), (447, 458), (444, 465), (444, 477),
    (456, 518), (453, 528), (378, 529), (350, 522), (334, 514), (319, 503),
    (309, 493), (297, 477), (288, 458), (283, 438), (282, 412), (280, 407), (275, 401),
    (267, 396), (232, 395), (221, 399), (215, 405), (211, 415), (211, 441), (207, 444),
    (186, 444), (178, 357),
)
TRAY = (
    (492, 345), (492, 304), (548, 304), (558, 294), (562, 276), (780, 274), (910, 272),
    (910, 345),
)
STOCK = (
    (848, 224), (1071, 222), (1164, 220), (1164, 482), (921, 482), (907, 482), (901, 472),
    (888, 470), (884, 345), (904, 345), (904, 240), (848, 240),
)
BUTT = (
    (1160, 220), (1182, 222), (1185, 225), (1185, 238), (1180, 280), (1178, 374),
    (1182, 442), (1186, 468), (1186, 478), (1183, 481), (1160, 482),
)
THUMBHOLE = (
    (624, 349), (703, 349), (713, 352), (725, 359), (732, 366), (740, 380), (743, 402),
    (740, 416), (736, 424), (725, 437), (717, 442), (703, 448), (681, 448), (606, 414),
    (598, 406), (593, 396), (591, 387), (593, 373), (597, 365), (607, 355),
)
TRIGGER_OPENING = (
    (394, 354), (412, 354), (423, 359), (433, 370), (437, 381), (437, 416), (413, 418),
    (408, 427), (397, 435), (384, 439), (373, 438), (365, 435), (353, 424), (347, 407),
    (349, 394), (356, 382), (366, 374), (370, 373), (376, 364), (381, 360),
)
SLING_SLOT = ((1081, 463), (1134, 463), (1134, 467), (1081, 467))
LOWER_SCREWS = ((190, 370), (297, 368), (549, 369), (388, 484), (596, 471), (726, 482))
STOCK_SCREWS = ((908, 435), (1069, 453), (1009, 270), (1142, 283))
SCREW_R = mm(2.7)
SCREW_PROUD = mm(1.2)


def centre_loop(bm):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:],
                           plane_co=(0.0, 0.0, 0.0), plane_no=(1.0, 0.0, 0.0))


def _lower(bm):
    mesh.slab(bm, outline(LOWER, 9.0), -frame.GRIP_HALF, frame.GRIP_HALF, mm(6.0))


def _lower_cuts(bm):
    w = frame.GRIP_HALF + mm(2)
    mesh.prism(bm, outline(THUMBHOLE), -w, w)
    mesh.prism(bm, outline(TRIGGER_OPENING), -w, w)


def _tray(bm):
    mesh.slab(bm, outline(TRAY), -frame.TRAY_HALF, frame.TRAY_HALF, mm(4.0))
    centre_loop(bm)


def _stock(bm):
    mesh.slab(bm, outline(STOCK), -frame.STOCK_HALF, frame.STOCK_HALF, mm(3.5))
    centre_loop(bm)


def _butt(bm):
    mesh.slab(bm, outline(BUTT), -frame.BUTT_HALF, frame.BUTT_HALF, mm(3.0))
    centre_loop(bm)


def _stock_cuts(bm):
    w = frame.STOCK_HALF + mm(2)
    mesh.prism(bm, [P(c, r) for c, r in SLING_SLOT], -w, w)


def _screws(bm):
    for half, points in ((frame.GRIP_HALF, LOWER_SCREWS), (frame.STOCK_HALF, STOCK_SCREWS)):
        for c, r in points:
            y, z = P(c, r)
            for side in (1, -1):
                a, b = side * (half - mm(1.0)), side * (half + SCREW_PROUD)
                mesh.cylinder(bm, (a, y, z), (b, y, z), SCREW_R, 6)
    rail_screws(bm)


def build():
    shell = name("Shell")
    lower = finish(part("P90_Lower", "Base", _lower, shell), mm(0.8), cut=_lower_cuts)
    lower.modifiers["Cut"].use_self = False
    frame.weld(lower)
    tray = finish(part("P90_Tray", "Base", _tray, shell), mm(0.8))
    stock = frame.weld(finish(part("P90_Stock", "Base", _stock, shell), mm(0.8),
                              cut=_stock_cuts))
    butt = finish(part("P90_Butt", "Base", _butt, name("Rubber")), mm(0.6))
    screws = part("P90_Screws", "Base", _screws, name("Steel"))
    for p in screws.data.polygons:
        p.use_smooth = False
    return lower, tray, stock, butt, screws
