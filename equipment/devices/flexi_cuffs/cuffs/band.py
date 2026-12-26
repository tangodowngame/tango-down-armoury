"""A rubber band wound twice round the folded bundle."""
import math

import bmesh
import numpy as np
from mathutils import Matrix, Vector

from . import sizes as z

TURNS = ((z.BAND_V - 2.5, 2.2), (z.BAND_V + 2.4, -2.6))     # height of each turn and how far it leans, in degrees


def ring(paths_, gap=0.32):
    """The band's middle line, (x, w), hugging whatever the straps span at its height."""
    xs = []
    for path, sign in paths_:
        near = np.abs(path[:, 1] - z.BAND_V) < 6.5
        xs += list(path[near, 0] * sign)
    clear = z.THICK / 2 + gap + z.BAND_THICK / 2
    x0, x1, w, r = min(xs) - clear, max(xs) + clear, z.WIDTH / 2 + gap + z.BAND_THICK / 2, 1.3
    out = []
    for cx, cw, start in ((x1 - r, w - r, 0), (x0 + r, w - r, 90), (x0 + r, r - w, 180), (x1 - r, r - w, 270)):
        out += [Vector((cx + r * math.cos(a), 0, cw + r * math.sin(a))) for a in np.radians((start, start + 45, start + 90))]
    return out


def low(line, sheet):
    """Both turns share the one strip of texture."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    n = len(line)
    centre = sum(line, Vector()) / n
    run = [0.0]
    for a, b in zip(line, line[1:] + line[:1]):
        run.append(run[-1] + (b - a).length)
    for height, lean in TURNS:
        place = Matrix.Translation((0, height, 0)) @ Matrix.Translation(centre) @ Matrix.Rotation(math.radians(lean), 4, "Z") \
            @ Matrix.Translation(-centre)
        rings = []
        for i, p in enumerate(line):
            d, e = (p - line[i - 1]).normalized(), (line[(i + 1) % n] - p).normalized()
            out = Vector((d.z + e.z, 0, -d.x - e.x)).normalized()
            out /= max(0.7, out.dot(Vector((d.z, 0, -d.x))))
            h, t = z.BAND_WIDTH / 2, z.BAND_THICK / 2
            rings.append([bm.verts.new(place @ (p + out * o + Vector((0, y, 0)))) for o, y in ((t, -h), (t, h), (-t, h), (-t, -h))])
        faces = []
        for i in range(n):
            a, b = rings[i], rings[(i + 1) % n]
            for side in range(4):
                k = (side + 1) % 4
                f = bm.faces.new((a[side], a[k], b[k], b[side]))
                f.smooth = True
                lo = side // 2 * (z.BAND_WIDTH + z.BAND_THICK) + side % 2 * z.BAND_WIDTH
                hi = lo + (z.BAND_THICK if side % 2 else z.BAND_WIDTH)
                for loop, where in zip(f.loops, ((i, lo), (i, hi), (i + 1, hi), (i + 1, lo))):
                    loop[uv].uv = sheet.band(run[where[0]], where[1])
                faces.append(f)
        corners = [{r[k] for r in rings} for k in range(4)]
        for e in {e for f in faces for e in f.edges}:
            e.smooth = not any(set(e.verts) <= c for c in corners)
    return bm


def flat(sheet, at_v, long, fine):
    """The band cut and laid straight along x, for the bake."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    h, t, r = z.BAND_WIDTH / 2, z.BAND_THICK / 2, 0.2
    if fine:
        pts = [(-h + r, -t), (h - r, -t), (h, -t + r), (h, t - r), (h - r, t), (-h + r, t), (-h, t - r), (-h, -t + r)]
    else:
        pts = [(-h, -t), (h, -t), (h, t), (-h, t)]
    ends = [[bm.verts.new((x, at_v + y, w)) for w, y in pts] for x in (0.0, long)]
    n = len(pts)
    for side in range(n):
        k = (side + 1) % n
        f = bm.faces.new((ends[0][side], ends[1][side], ends[1][k], ends[0][k]))
        if not fine:
            lo = side // 2 * (z.BAND_WIDTH + z.BAND_THICK) + side % 2 * z.BAND_WIDTH
            hi = lo + (z.BAND_THICK if side % 2 else z.BAND_WIDTH)
            for loop, (x, y) in zip(f.loops, ((0, lo), (long, lo), (long, hi), (0, hi))):
                loop[uv].uv = sheet.band(x, y)
    return bm
