from weapon_kit.hk_rifle import furniture as rifle

from . import shading
from .frame import FRAME, fixed, made

FOREND = rifle.Forend(
    FRAME, 333.0, 994.0, 88.0, 153.0,
    floor=[(333, 168.5), (400, 171), (500, 174.5), (600, 178.5), (700, 182.5), (800, 186),
           (870, 187.5), (994, 187.5)],
    half=[(333, 22.0), (420, 22.6), (800, 24.4), (860, 25.2), (994, 25.5)],
    fade=(790.0, 828.0), depth=5.0,
    cols=(337, 345, 440, 640, 790, 800, 809, 818, 828, 870, 986))
VENT = (378.0, 428.0)
BOLTS = (460.0, 492.0, 524.0, 868.0)
CLIP_X = FOREND.half_at(rifle.CLIP[0])

STOCK = rifle.Stock(
    FRAME,
    top=[(1541, 69), (1550, 73.5), (1562, 84), (1575, 95.5), (1588, 103.5), (1600, 108.5),
         (1625, 114), (1650, 116), (1966, 115.5)],
    floor=[(1541, 198), (1565, 198.5), (1585, 203), (1600, 207.5), (1625, 217.8), (1937, 332),
           (1966, 332.5)])


def _forend_cuts(bm):
    rifle.clip_seat(bm, FRAME, CLIP_X)
    FOREND.vents(bm, VENT, BOLTS)


def build():
    made("Handguard", FOREND.build, shading.FURNITURE, 0.6, segments=1, cut=_forend_cuts)
    made("SlingStud", lambda bm: rifle.clip(bm, FRAME, CLIP_X), shading.STEEL, 0.3, segments=1)
    STOCK.make(fixed, shading.FURNITURE, shading.BUTT, shading.STEEL)
