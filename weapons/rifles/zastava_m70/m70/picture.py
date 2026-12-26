"""The side picture was taken from a little ahead of the rifle and above it. This squares it up on the
rifle's middle plane, half a millimetre a pixel, for the numbers in this package and the review."""
import os

import numpy as np
from refmeasure import image

# fitted to the parts the M70 shares with the AK-47: where the camera stood in mm (ahead of the
# selector's axle, above the bore, out from the middle), how it was turned in radians, its focal
# length and the picture's middle in pixels
STAND = (36.74, 143.86, 669.52)
YAW, PITCH, ROLL = 0.12020, -0.37747, -0.00221
FOCAL = 965.8
MIDDLE = (640.0, 266.27)
AXLE, BORE = 300.0, 100.0  # the axle's column and the bore's row, in mm


def _axes():
    (cy, sy), (cp, sp), (cr, sr) = ((np.cos(a), np.sin(a)) for a in (YAW, PITCH, ROLL))
    right, ahead, up = np.array([cy, 0, sy]), np.array([sy, 0, -cy]), np.array([0.0, 1.0, 0.0])
    ahead, up = ahead * cp + up * sp, up * cp - ahead * sp
    return right * cr + up * sr, up * cr - right * sr, ahead


def seen(points):
    """The picture's (column, row) of points in mm: ahead of the axle, above the bore, towards the camera."""
    right, up, ahead = _axes()
    p = np.atleast_2d(points) - np.array(STAND)
    far = p @ ahead
    return MIDDLE[0] + FOCAL * (p @ right) / far, MIDDLE[1] - FOCAL * (p @ up) / far


def square(source, out, width, height, out_from_middle=0.0):
    a = image.load(source)
    cols, rows = np.meshgrid(np.arange(width) / 2, np.arange(height) / 2)
    flat = np.stack([cols.ravel() - AXLE, BORE - rows.ravel(), np.full(cols.size, out_from_middle)], 1)
    x, y = seen(flat)
    h, w = a.shape[:2]
    x, y = np.clip(x, 0, w - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = (x - i)[:, None], (y - j)[:, None]
    top = a[j, i] * (1 - fx) + a[j, i + 1] * fx
    foot = a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx
    os.makedirs(os.path.dirname(out), exist_ok=True)
    return image.save(out, (top * (1 - fy) + foot * fy).reshape(height, width, -1))
