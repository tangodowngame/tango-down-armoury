import math
import os

import numpy as np

from weapon_kit import live
from weapon_kit import review as kit

from . import frame
from .frame import K


def levelled():
    """The picture of the whole gun, turned so that its barrel lies level."""
    path = live.out(frame.WEAPON, "levelled.png")
    if not os.path.exists(path):
        source, degrees = frame.WHOLE_GUN
        px = kit.load(source)[..., :3]
        h, w = px.shape[:2]
        t = math.radians(degrees)
        x, y = np.meshgrid(np.arange(w) - w / 2, np.arange(h) - h / 2)
        u = np.round(w / 2 + x * math.cos(t) - y * math.sin(t)).astype(int)
        v = np.round(h / 2 + x * math.sin(t) + y * math.cos(t)).astype(int)
        inside = (u >= 0) & (u < w) & (v >= 0) & (v < h)
        out = np.ones_like(px)
        out[inside] = px[v[inside], u[inside]]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        kit.save(path, out)
    return path


class Review(kit.Review):

    def compare(self, rendered, path):
        self.frame.reference = levelled()
        return super().compare(rendered, path)

    def beside(self, scene, out):
        """Nothing to lay beside: the left side is only shown on guns with other stocks."""


THREEQ = ((0, K.Y(1700), K.Z(640)), (0.80, -0.80, 0.36), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": ((0, K.Y(1700), K.Z(640)), (-0.80, -0.80, 0.36), 50),
    "threeq_rear": ((0, K.Y(1000), K.Z(640)), (0.62, 0.80, 0.36), 50),
    "join_feed": ((0, K.Y(1680), K.Z(560)), (0.26, -0.10, 0.12), 45),
    "join_port": ((0, K.Y(1600), K.Z(600)), (-0.28, -0.08, 0.06), 45),
    "join_front": ((0, K.Y(3000), K.Z(560)), (-0.24, -0.22, 0.08), 45),
    "join_handguard": ((0, K.Y(2350), K.Z(640)), (0.26, -0.20, 0.10), 45),
}
REVIEW = Review(frame.S, ("Base", frame.BOX, frame.BELT), joins=JOINS, threeq=THREEQ, scale=1.0)
