import math
import os

import numpy as np

from weapon_kit import build, review as kit
from weapon_kit.frame import Frame

from . import frame

Y, Z = frame.Y, frame.Z
MID = (0, Y(1950), Z(520))
THREEQ = (MID, (0.86, -0.86, 0.36), 50)
JOINS = {
    "threeq_left": THREEQ,
    "threeq_right": (MID, (-0.86, -0.86, 0.36), 50),
    "threeq_rear": (MID, (0.80, 0.90, 0.40), 50),
    "join_feed": ((0, Y(2150), Z(520)), (0.26, -0.10, 0.10), 45),
    "join_feed_right": ((0, Y(2150), Z(500)), (-0.28, -0.10, 0.06), 45),
    "join_front": ((0, Y(100), Z(330)), (0.20, -0.20, 0.08), 45),
    "join_front_right": ((0, Y(100), Z(330)), (-0.20, -0.20, 0.08), 45),
    "join_handle": ((0, Y(1000), Z(350)), (0.24, -0.10, 0.10), 45),
    "join_collar": ((0, Y(1820), Z(380)), (0.18, -0.12, 0.10), 45),
    "join_collar_right": ((0, Y(1750), Z(420)), (-0.26, -0.12, 0.02), 45),
    "join_trigger": ((0, Y(2620), Z(580)), (0.24, -0.06, 0.04), 45),
    "join_rear_sight": ((0, Y(2900), Z(230)), (0.10, 0.12, 0.08), 45),
    "join_butt": ((0, Y(3700), Z(560)), (0.36, 0.16, 0.08), 45),
    "join_butt_right": ((0, Y(3700), Z(560)), (-0.36, 0.16, 0.08), 45),
    "join_under": ((0, Y(1900), Z(500)), (0.16, -0.20, -0.28), 45),
}
# the levelled picture starts 440 columns further left than K
SHOWN = Frame(frame.LEVELLED, 4760, 1000, frame.MUZZLE + 440, frame.BUTT + 440, frame.OVERALL, frame.K.grip_col + 440, frame.K.grip_row)
PIN, PIN_ROW, SLOPE, MM_PER_PX = (2547, 577), 503.6, 0.11279, 0.2844  # the stock's cross pin in the picture, and its tilt


def levelled():
    """The picture turned level with its bore on row 400 at 0.25 mm a pixel, its front end moved out to
    the HK21E's length. The gaps that leaves are white."""
    path = frame.LEVELLED
    if not os.path.exists(path):
        px = kit.load(frame.PICTURE)[..., :3]
        t = math.atan(SLOPE)
        cols = np.arange(-440, 4320)
        front, muzzle = 376, 440
        source = np.where(cols < 300 - muzzle, cols + muzzle, np.where(cols < 680, cols + front, cols))
        x, y = np.meshgrid(source, np.arange(1000))
        along, up = (x - 2960) / 4 / MM_PER_PX, (PIN_ROW - y) / 4 / MM_PER_PX
        u = np.round(PIN[0] + along * math.cos(t) + up * math.sin(t)).astype(int)
        v = np.round(PIN[1] + along * math.sin(t) - up * math.cos(t)).astype(int)
        inside = (u >= 0) & (u < px.shape[1]) & (v >= 0) & (v < px.shape[0])
        inside[:, ((cols >= 300 - muzzle) & (cols < 300 - front)) | ((cols >= 680 - front) & (cols < 680))] = False
        out = np.ones((1000, len(cols), 3))
        out[inside] = px[v[inside], u[inside]]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        kit.save(path, out)
    return path


class Review(kit.Review):

    def side(self, scene, path, whole=False):
        """Without its ammunition, as the picture shows it."""
        build.show([frame.BOX, frame.BELT], False)
        try:
            return super().side(scene, path, whole)
        finally:
            build.show([frame.BOX, frame.BELT], True)

    def compare(self, rendered, path):
        levelled()
        return super().compare(rendered, path)

    def beside(self, scene, out):
        """Nothing to lay beside: only the left side has a square picture."""


REVIEW = Review(SHOWN, ("Base",), joins=JOINS, threeq=THREEQ, scale=0.5)
