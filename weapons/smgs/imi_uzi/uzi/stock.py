from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import EXT, P, mm

F_ARM = [(30, 104), (42, 95), (54, 103), (210, 111), (215, 117), (215, 145), (208, 151),
         (40, 151), (30, 140)]
F_LATCH = [(176, 150), (198, 150), (198, 157), (176, 157)]
F_BUTT = [(25, 100), (43, 100), (45, 150), (43, 275), (36, 286), (20, 287), (10, 280),
          (8, 135)]
F_GUSSET = [(43, 150), (140, 150), (120, 156), (100, 166), (80, 182), (63, 203), (50, 222),
            (43, 228)]
F_HOLE = [(60, 153), (77, 153), (62, 178)]
F_PIN = (42.0, 103.0)

E_FRONT_ARM = [(250, 166), (527, 108), (533, 113), (533, 190), (520, 201), (500, 201),
               (480, 178), (250, 220)]
E_REAR_ARM = [(70, 200), (250, 166), (250, 220), (110, 245), (72, 245)]
E_BUTT = [(35, 210), (72, 202), (96, 245), (100, 450), (92, 462), (70, 463), (50, 452),
          (16, 245)]
E_GUSSET = [(100, 250), (170, 238), (150, 262), (135, 290), (118, 330), (105, 372),
            (100, 380)]
E_HOLE = [(110, 251), (126, 250), (116, 284)]
E_PIN = (507.0, 183.0)


def _sides(bm, pts, r):
    for s in (-1, 1):
        a, b = s * frame.ARM_IN, s * frame.ARM_OUT
        mesh.slab(bm, pts, min(a, b), max(a, b), r)


def _stock(arms, butt, gusset, pin, read):
    def build(bm):
        for arm in arms:
            _sides(bm, [read(c, r) for c, r in arm], mm(0.8))
        _sides(bm, [read(c, r) for c, r in gusset], mm(0.6))
        mesh.slab(bm, [read(c, r) for c, r in butt], -frame.BUTT_HALF, frame.BUTT_HALF,
                  mm(2.0))
        y, z = read(*pin)
        mesh.cylinder(bm, (-frame.ARM_OUT - mm(1.2), y, z), (frame.ARM_OUT + mm(1.2), y, z),
                      mm(3.2), 16)
    return build


BUTT_WALL = mm(2.5)


def _holes(hole, butt, read):
    def build(bm):
        mesh.prism(bm, [read(c, r) for c, r in hole], -frame.ARM_OUT - mm(2),
                   frame.ARM_OUT + mm(2))
        inner = mesh.offset([read(c, r) for c, r in butt], BUTT_WALL)
        half = min(frame.BUTT_HALF - BUTT_WALL, frame.ARM_IN - mm(0.2))
        mesh.prism(bm, [(y - mm(8.0), z) for y, z in inner], -half, half)
    return build


def build():
    folded = part("UZI_StockFolded", "Stock_Folded",
                  _stock((F_ARM, F_LATCH), F_BUTT, F_GUSSET, F_PIN, P), "UZI_Steel",
                  origin=(0.0, *P(*F_PIN)))
    finish(folded, mm(0.4), segments=1, cut=_holes(F_HOLE, F_BUTT, P))
    extended = part("UZI_StockExtended", "Stock_Extended",
                    _stock((E_FRONT_ARM, E_REAR_ARM), E_BUTT, E_GUSSET, E_PIN, EXT),
                    "UZI_Steel", origin=(0.0, *EXT(*E_PIN)))
    finish(extended, mm(0.4), segments=1, cut=_holes(E_HOLE, E_BUTT, EXT))
    return folded, extended
