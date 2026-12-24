"""HK's fire selector pictograms, drawn as shapes on a Decal: a box of cartridges, crossed out
for safe and open at one end for automatic fire."""
import math

from . import mesh
from .mesh import mm_ as mm

LINE = mm(0.5)


def _outline(d, points, line=LINE):
    for a, b in zip(points, points[1:]):
        d.shape(mesh.strip([a, b], line), 0.0, 0.0, 1.0, filled=True)


def _cartridge(d, u, v, length, width, nose):
    """nose: 1 when the bullet points towards +u, -1 towards -u."""
    half, case = width / 2, 0.55 * length
    pts = [(-length / 2, -half), (-length / 2 + case, -half)]
    pts += [(-length / 2 + case + (length - case) * math.sin(a), -half * math.cos(a))
            for a in (math.pi * k / 8 for k in range(1, 8))]
    pts += [(-length / 2 + case, half), (-length / 2, half), (-length / 2, -half)]
    _outline(d, [(u + nose * x, v + y) for x, y in pts], LINE * 0.8)


def pictogram(d, u0, u1, v0, v1, count, nose, crossed=False, open_end=False, lead=None):
    """`count` cartridges in the box (u0, u1) x (v0, v1); `lead` is a line to the selector."""
    if u0 > u1:
        u0, u1 = u1, u0
    h = LINE / 2
    far, near = (u1, u0) if nose > 0 else (u0, u1)
    into = LINE / 2 * (1 if near < far else -1)
    _outline(d, [(near, v0 + h), (far, v0 + h)])
    _outline(d, [(near, v1 - h), (far, v1 - h)])
    _outline(d, [(near + into, v0), (near + into, v1)])
    if not open_end:
        _outline(d, [(far - into, v0), (far - into, v1)])
    pitch = (u1 - u0 - 2 * LINE) / count
    tall = (v1 - v0) - 4 * LINE
    for k in range(count):
        _cartridge(d, u0 + LINE + pitch * (k + 0.5), (v0 + v1) / 2, pitch * 0.84, tall, nose)
    if crossed:
        c, w = ((u0 + u1) / 2, (v0 + v1) / 2), (v1 - v0) / 2 - LINE
        for s in (1, -1):
            _outline(d, [(c[0] - w, c[1] - s * w), (c[0] + w, c[1] + s * w)])
    if lead:
        _outline(d, list(lead))
