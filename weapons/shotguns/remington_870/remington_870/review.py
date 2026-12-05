import os

import bpy
from mathutils import Vector
from weapon_kit import review as kr
from weapon_kit.review import Review

from . import frame
from .frame import Y, Z

GROUND = 0.80


def mask(rgb):
    return rgb.mean(axis=2) < GROUND


JOINS = {
    "join_stock_receiver": ((0, Y(845), Z(110)), (-0.16, 0.06, 0.05), 50),
    "join_stock_receiver_left": ((0, Y(845), Z(110)), (0.16, 0.06, 0.05), 50),
    "join_port": ((0, Y(1200), Z(60)), (-0.17, -0.03, 0.08), 50),
    "join_forend_receiver": ((0, Y(1430), Z(100)), (-0.15, -0.08, -0.05), 50),
    "join_guard": ((0, Y(930), Z(200)), (-0.14, -0.08, -0.10), 50),
    "join_loading_port": ((0, Y(1200), Z(170)), (-0.06, -0.10, -0.16), 50),
    "join_forend_nose": ((0, Y(2030), Z(110)), (-0.14, -0.10, 0.02), 50),
    "join_muzzle_clamp": ((0, Y(2330), Z(90)), (-0.15, -0.14, 0.05), 50),
    "join_butt": ((0, Y(40), Z(250)), (-0.16, 0.14, 0.02), 50),
    "three_quarter": ((0, Y(1220), Z(160)), (-0.80, -0.55, 0.38), 50),
    "three_quarter_left": ((0, Y(1220), Z(160)), (0.80, -0.55, 0.38), 50),
}


def make():
    return Review(frame.FRAME, ("Base",), joins=JOINS, threeq=JOINS["three_quarter"],
                  reference_mask=mask)


def run(out):
    os.makedirs(out, exist_ok=True)
    sc = bpy.context.scene
    fr = Review(frame.FOREND_FRAME, ("Base",), scale=1.0, reference_mask=mask)
    forend = os.path.join(out, "right_forend_framing.png")
    fr.side(sc, forend)
    forend_score = fr.compare(forend, os.path.join(out, "forend_vs_reference.png"))
    r = make()
    right = os.path.join(out, "right.png")
    r.side(sc, right)
    score = {"metal": r.compare(right, os.path.join(out, "right_vs_reference.png")),
             "forend": forend_score}
    c, width, w, h = r._framing()
    kr.camera(sc, c + Vector((1, 0, 0)), c, ortho=width)
    kr.render(sc, os.path.join(out, "left.png"), w, h)
    r.views(sc, out)
    r.joins(sc, out)
    return score


cleanup = kr.cleanup
