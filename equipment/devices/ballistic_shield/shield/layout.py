"""Packs the parts' islands, whose UVs are in millimetres, into one square sheet by their real outlines."""
import numpy as np

GRID = 512
GAP = 1


def _collect(parts):
    islands = {}
    for mesh, weight in parts:
        n = len(mesh.loops)
        uv = np.empty(n * 2, np.float32)
        mesh.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2).astype(np.float64)
        isl = [d.value for d in mesh.attributes["isl"].data]
        for poly in mesh.polygons:
            islands.setdefault((mesh.name, isl[poly.index]), (mesh, weight, uv, []))[3].append(list(poly.loop_indices))
    out = []
    for (name, isl), (mesh, weight, uv, polys) in islands.items():
        loops = sorted({l for p in polys for l in p})
        pts = uv[loops]
        signed = sum(np.sum(uv[p][:, 0] * np.roll(uv[p][:, 1], -1) - np.roll(uv[p][:, 0], -1) * uv[p][:, 1]) for p in polys)
        if signed < 0:
            pts = pts * (-1, 1)
        pts = pts - pts.min(0)
        at = {l: i for i, l in enumerate(loops)}
        out.append(dict(mesh=mesh, loops=loops, pts=pts * weight, polys=[[at[l] for l in p] for p in polys], area=abs(signed) * weight ** 2))
    return sorted(out, key=lambda i: -i["area"])


def _mask(pts, polys):
    """Grid cells an island touches, with GAP more all round."""
    w, h = (np.ceil(pts.max(0)).astype(int) + 1 + 2 * GAP)
    m = np.zeros((h, w), bool)
    fine = 3
    for poly in polys:
        p = (pts[poly] + GAP) * fine
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 2
        gy, gx = np.mgrid[y0:y1, x0:x1] + 0.5
        inside = np.ones(gx.shape, bool)
        for a, b in zip(p, np.roll(p, -1, 0)):
            edge = b - a
            size = np.hypot(*edge)
            if size > 1e-9:
                inside &= (edge[0] * (gy - a[1]) - edge[1] * (gx - a[0])) / size > -1.0
        j, i = np.nonzero(inside)
        m[np.clip((j + y0) // fine, 0, h - 1), np.clip((i + x0) // fine, 0, w - 1)] = True
    grown = m.copy()
    for dy in range(-GAP, GAP + 1):
        for dx in range(-GAP, GAP + 1):
            grown |= np.roll(np.roll(m, dy, 0), dx, 1)
    return grown


def _place(islands, scale):
    taken = np.zeros((GRID, GRID), np.float32)
    spots = []
    for isl in islands:
        best = None
        for turned in (False, True):
            pts = isl["pts"] * scale
            if turned:
                pts = np.stack([pts[:, 1].max() - pts[:, 1], pts[:, 0]], 1)
            m = _mask(pts, isl["polys"])
            h, w = m.shape
            if h > GRID or w > GRID:
                continue
            pad = np.zeros((GRID, GRID), np.float32)
            pad[:h, :w] = m
            hit = np.fft.irfft2(np.fft.rfft2(taken) * np.conj(np.fft.rfft2(pad)), s=(GRID, GRID))
            free = np.argwhere(hit[:GRID - h + 1, :GRID - w + 1] < 0.5)
            if len(free):
                score = (free[:, 0] + h) + (free[:, 1] + w) * 0.6
                k = int(np.argmin(score))
                if best is None or score[k] < best[0] - 1e-6:
                    best = (score[k], free[k], m, pts)
        if best is None:
            return None
        _, (y, x), m, pts = best
        taken[y:y + m.shape[0], x:x + m.shape[1]][m] = 1.0
        spots.append((pts + GAP + (x, y)) / GRID)
    return spots, taken.mean()


def pack(parts, size):
    """parts: (mesh, weight). Returns pixels to a millimetre at weight 1."""
    islands = _collect(parts)
    whole = sum(i["area"] / 2 for i in islands)
    scale = GRID / np.sqrt(whole)
    while True:
        done = _place(islands, scale)
        if done:
            break
        scale *= 0.98
    spots, used = done
    for isl, pts in zip(islands, spots):
        data = isl["mesh"].uv_layers.active.data
        for l, p in zip(isl["loops"], pts):
            data[l].uv = p
    density = scale * size / GRID
    print("shield: %d islands at %.2f px/mm, %.0f%% of the sheet taken" % (len(islands), density, used * 100))
    return density
