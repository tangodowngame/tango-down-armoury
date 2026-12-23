from weapon_kit.hk_rifle import furniture as rifle

from . import frame, shading
from .frame import FRAME, made

FOREND = rifle.Forend(
    FRAME, 156.0, 409.5, 41.5, 72.5,
    floor=[(156, 78.6), (165, 79.6), (200, 81.2), (250, 83.6), (300, 85.9), (345, 88.2),
           (409.5, 88.4)],
    half=[(156, 21.0), (200, 21.6), (335, 23.2), (365, 24.0), (409.5, 24.3)],
    fade=(370.0, 388.0), depth=4.5,
    cols=(158, 162, 205, 300, 370, 375, 379, 383, 388, 398, 405.5))
VENT = (178.0, 200.0)
BOLTS = (215.0, 230.0, 245.0, 354.0)
CLIP_X = FOREND.half_at(341)

STOCK = rifle.Stock(
    frame.STOCK,
    top=[(1541, 73.7), (1548, 76), (1562, 89.6), (1572, 99.2), (1583, 106), (1604, 114),
         (1626, 118), (1647, 119.4), (1700, 118.8), (1817, 116.6), (1966, 115.5)],
    floor=[(1541, 201.5), (1562, 202), (1583, 204.7), (1604, 212), (1647, 227), (1732, 257.8),
           (1935, 331.6), (1966, 332.5)])


def _forend_cuts(bm):
    rifle.clip_seat(bm, frame.CLIP, CLIP_X)
    FOREND.vents(bm, VENT, BOLTS)


def build():
    made("Handguard", FOREND.build, shading.FURNITURE, 0.6, segments=1, cut=_forend_cuts)
    made("SlingStud", lambda bm: rifle.clip(bm, frame.CLIP, CLIP_X), shading.STEEL, 0.3,
         segments=1)
    STOCK.make(made, shading.FURNITURE, shading.BUTT, shading.STEEL)
