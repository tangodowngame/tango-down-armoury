import math

import bpy

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import P, Y, Z, mm

FRONT_COL = 872
BUTT_COL = 33
THREAD = mm(16.0)


def _tube(bm):
    y0 = frame.RECEIVER_REAR_Y - THREAD
    z = frame.TUBE_Z
    mesh.cylinder(bm, (0, y0, z), (0, y0 + frame.TUBE_LENGTH, z), frame.TUBE_R, 20)
    y0 = frame.RECEIVER_REAR_Y
    mesh.cylinder(bm, (0, y0, z), (0, y0 + mm(7.5), z), mm(19.0), 16)
    mesh.cylinder(bm, (0, y0, z), (0, y0 + mm(2.0), z), mm(21.0), 16)
    mesh.box(bm, (-mm(4.5), y0 + mm(20), z - frame.TUBE_R - mm(4.0)),
             (mm(4.5), y0 - THREAD + frame.TUBE_LENGTH - mm(6), z - frame.TUBE_R + mm(1.0)))


def _section(y, z_top, z_bot, half_top, half_bot):
    pts = []
    k = 16
    for i in range(k):
        a = 2 * math.pi * i / k
        s, c = math.sin(a), math.cos(a)
        z = (z_top + z_bot) / 2 + (z_top - z_bot) / 2 * c
        half = half_top if c > 0 else half_bot
        sq = abs(s) ** 0.6 * (1 if s >= 0 else -1)
        pts.append((half * sq, y, z))
    return pts


def _slide(bm):
    stations = [(872, 345, 572, mm(17)), (720, 345, 568, mm(17.5)), (560, 346, 566, mm(18)),
                (400, 347, 566, mm(18.5)), (330, 348, 600, mm(19)), (250, 349, 860, mm(21)),
                (160, 350, 990, mm(22)), (90, 350, 1004, mm(22.5)), (50, 351, 1006, mm(22))]
    rings = []
    for col, top, bot, half in stations:
        rings.append(_section(Y(col), Z(top), Z(bot), half * 0.92, half))
    mesh.loft(bm, rings)
    z_top, z_bot = Z(352), Z(1006)

    def ring(col_top, col_bot, inset, back):
        pts = mesh.rounded_rect(0.0, mm(21.5) - inset, z_bot + inset, z_top - inset,
                                mm(8.0), mm(11.0))
        out = []
        for x, _, z in pts:
            f = (z - z_bot) / (z_top - z_bot)
            y = Y(col_bot + (col_top - col_bot) * f) - back
            out.append((x * (1.0 - 0.14 * f), y, z))
        return out

    mesh.loft(bm, [ring(60, 64, 0.0, 0.0), ring(36, 42, 0.0, 0.0),
                   ring(33, 40, mm(1.5), 0.0), ring(33, 40, mm(5.0), mm(4.0))])
    latch = [P(356, 566), P(712, 566), P(700, 705), P(600, 724), P(470, 756), P(400, 806),
             P(372, 830), P(345, 800), P(338, 660)]
    mesh.slab(bm, latch, -mm(8.0), mm(8.0), mm(2.5))


def _slide_cut(bm):
    z = frame.TUBE_Z
    mesh.cylinder(bm, (0, Y(FRONT_COL) - mm(2), z), (0, Y(120), z), frame.TUBE_R + mm(0.6), 20)
    mesh.prism(bm, [P(90, 900), P(150, 900), P(150, 960), P(90, 960)], -mm(30), mm(30))


def _loop(bm):
    y, z = P(95, 1040)
    mesh.sweep(bm, [(0, y - mm(6), z + mm(8)), (0, y - mm(8), z - mm(2)), (0, y, z - mm(8)),
                    (0, y + mm(8), z - mm(2)), (0, y + mm(6), z + mm(8))], mm(1.6), 6)


def build():
    tube = part("M4_ReceiverExtension", "Base", _tube, "M4_Anodised")
    finish(tube, mm(0.4))
    slide = part("M4_StockSlide", "Stock_Slide", _slide, "M4_Polymer",
                 origin=(0.0, Y(FRONT_COL), frame.TUBE_Z))
    finish(slide, mm(0.8), angle=40, cut=_slide_cut)
    loop = part("M4_SlingLoop", "Stock_Slide", _loop, "M4_Steel", parent=slide)
    finish(loop, mm(0.2))
    return slide


def set_position(n):
    slide = bpy.data.objects["M4_StockSlide"]
    slide.location.y = Y(FRONT_COL) + frame.STOCK_OFFSETS[n - 1]
    bpy.context.view_layer.update()
