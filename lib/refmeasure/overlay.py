import glob
import json
import os
import re

import numpy as np

from . import extents, geometry, masks

GREY = (0.45, 0.45, 0.45)
BLUE = (0.2, 0.4, 0.95)
RED = (0.95, 0.25, 0.2)
WORST = 10
CHUNK = 256


def shrink(a, k):
    k = max(1, int(k))
    h, w = a.shape[0] // k * k, a.shape[1] // k * k
    return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean(axis=(1, 3))


def auto_shrink(ref, ren):
    return max(1, int(round(ref.shape[1] / float(ren.shape[1]))))


def align(ref, ren, k):
    ref = shrink(ref, k)
    h, w = min(ref.shape[0], ren.shape[0]), min(ref.shape[1], ren.shape[1])
    return ref[:h, :w], ren[:h, :w]


def panels(ref, ren, ref_mask, ren_mask):
    h, w = ref_mask.shape
    over = np.ones((h, w, 3), np.float32)
    over[ref_mask & ren_mask] = GREY
    over[ref_mask & ~ren_mask] = BLUE
    over[~ref_mask & ren_mask] = RED
    shown = ren[..., :3] * ren[..., 3:4] + 1.0 * (1 - ren[..., 3:4])
    return np.concatenate([ref[..., :3], shown, over], axis=0)


def counts(ref_mask, ren_mask):
    inter = int((ref_mask & ren_mask).sum())
    union = int((ref_mask | ren_mask).sum())
    return {"iou": round(float(inter / union), 4) if union else 0.0,
            "picture_only": int((ref_mask & ~ren_mask).sum()),
            "render_only": int((~ref_mask & ren_mask).sum()),
            "intersection": inter, "union": union}


def _span(mask_col):
    idx = np.flatnonzero(mask_col)
    return [int(idx[0]), int(idx[-1])] if len(idx) else None


def nearest(points, edge_points):
    p = np.asarray(points, np.float32).reshape(-1, 2)
    out = np.full(len(p), np.inf)
    if not len(edge_points):
        return out
    for i in range(0, len(p), CHUNK):
        q = p[i:i + CHUNK]
        dy = q[:, None, 0] - edge_points[None, :, 0]
        dx = q[:, None, 1] - edge_points[None, :, 1]
        out[i:i + CHUNK] = np.sqrt((dy * dy + dx * dx).min(axis=1).astype(np.float64))
    return out


def edge_points(mask):
    return np.argwhere(masks.edge(mask)).astype(np.float32)


def source_col(c, k, f):
    v = c * k * f
    return int(v) if float(v).is_integer() else round(float(v), 1)


def source_rows(span, k, f):
    return None if span is None else [source_col(v, k, f) for v in span]


def stations(ref_mask, ren_mask, mm_per_px, k=1, step=10, f=1.0):
    s = float(mm_per_px) * k * f
    b = extents.bounds(ref_mask | ren_mask)
    if b is None:
        return []
    found = []
    for c in extents.stations(b["first_col"], b["last_col"], step):
        p, r = _span(ref_mask[:, c]), _span(ren_mask[:, c])
        if p is not None or r is not None:
            found.append((int(c), p, r))
    from_ren = iter(nearest([(r[j], c) for c, p, r in found if r for j in (0, 1)],
                            edge_points(ref_mask)))
    from_pic = iter(nearest([(p[j], c) for c, p, r in found if p for j in (0, 1)],
                            edge_points(ren_mask)))
    out = []
    for c, p, r in found:
        e = {"col": c, "picture_col": source_col(c, k, f), "picture": p, "render": r,
             "picture_row": {"picture": source_rows(p, k, f), "render": source_rows(r, k, f)}}
        if p and r:
            e["top_mm"] = round((r[0] - p[0]) * s, 2)
            e["bottom_mm"] = round((r[1] - p[1]) * s, 2)
        else:
            e["only"] = "picture" if p else "render"
        for j, side in enumerate(("top", "bottom")):
            d = [float(next(it)) for it, span in ((from_ren, r), (from_pic, p)) if span]
            d = max(d)
            if not np.isfinite(d):
                only = p or r
                d = only[1] - only[0] + 1
            v = round(d * s, 2)
            proud = r is not None and not ref_mask[r[j], c]
            e[side + "_off_mm"] = v if proud or not v else -v
        e["worst_mm"] = max(abs(e["top_off_mm"]), abs(e["bottom_off_mm"]))
        out.append(e)
    return out


def ends(ref_mask, ren_mask, mm_per_px, k=1, f=1.0):
    p, r = extents.bounds(ref_mask), extents.bounds(ren_mask)
    if p is None or r is None:
        return None
    s = float(mm_per_px) * k * f
    return {key + "_mm": round((r[key] - p[key]) * s, 2)
            for key in ("first_col", "last_col", "top_row", "bottom_row")}


def report(ref_mask, ren_mask, mm_per_px=None, k=1, step=10, f=1.0):
    r = counts(ref_mask, ren_mask)
    r["size"] = [int(ref_mask.shape[1]), int(ref_mask.shape[0])]
    r["shrink"] = int(k)
    if f != 1.0:
        r["source_per_reference_px"] = float(f)
    if mm_per_px:
        st = stations(ref_mask, ren_mask, mm_per_px, k, step, f)
        r["mm_per_px"] = float(mm_per_px)
        r["overlay_mm_per_px"] = float(mm_per_px) * k * f
        r["step"] = int(step)
        r["ends"] = ends(ref_mask, ren_mask, mm_per_px, k, f)
        r["worst"] = sorted(st, key=lambda e: -e["worst_mm"])[:WORST]
        r["stations"] = st
    return r


def compare(ref, ren, ref_mask_fn, ren_mask_fn, k, mm_per_px=None, step=10, f=1.0):
    ref, ren = align(ref, ren, k)
    ref_mask = np.asarray(ref_mask_fn(ref), bool)
    ren_mask = np.asarray(ren_mask_fn(ren), bool)
    return report(ref_mask, ren_mask, mm_per_px, k, step, f), panels(ref, ren, ref_mask, ren_mask)


def json_path(png):
    return os.path.splitext(os.path.abspath(png))[0] + ".json"


def write_json(png, payload):
    path = json_path(png)
    with open(path, "w") as f:
        json.dump(payload, f, indent=1)
    return path


def to_picture(p, k):
    return (float(p[0]) * k + (k - 1) / 2.0, float(p[1]) * k + (k - 1) / 2.0)


def landmarks(pairs, mm_per_px, k=1, f=1.0):
    out = []
    for name, pic, ren in pairs:
        at = to_picture(ren, k * f)
        dx = (at[0] - float(pic[0])) * mm_per_px
        dy = (at[1] - float(pic[1])) * mm_per_px
        res = float(np.hypot(dx, dy))
        m = geometry.margin(0)
        out.append({"name": name, "picture": geometry.point(pic), "render": geometry.point(ren),
                    "render_in_picture": [round(v, 2) for v in at],
                    "dx_mm": round(dx, 2), "dy_mm": round(dy, 2), "residual_mm": round(res, 2),
                    "margin_mm": round(m, 2), "close_enough": res <= m})
    out.sort(key=lambda e: -e["residual_mm"])
    r = {"mm_per_px": float(mm_per_px), "shrink": int(k)}
    if f != 1.0:
        r["source_per_reference_px"] = float(f)
    r.update({"landmarks": out, "all_close_enough": all(e["close_enough"] for e in out)})
    return r


def _order(path):
    name = os.path.basename(os.path.dirname(path))
    m = re.match(r"iter-(\d+)", name)
    return (int(m.group(1)) if m else 10 ** 9, name)


def _read_overlay(path):
    try:
        with open(path) as f:
            d = json.load(f)
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and "iou" in d and "render_only" in d else None


def _trend(passes):
    ious = [p["iou"] for p in passes if p["iou"] is not None]
    for prev, cur in zip(passes, passes[1:]):
        if prev["iou"] is not None and cur["iou"] is not None:
            cur["change"] = round(cur["iou"] - prev["iou"], 4)
    return {"rising": len(ious) >= 2 and ious[-1] > ious[-2],
            "never_fell": all(b >= a for a, b in zip(ious, ious[1:])),
            "best": max(passes, key=lambda p: p["iou"] or 0)["pass"] if ious else None}


def history(folder):
    paths = sorted(glob.glob(os.path.join(folder, "iter-*", "*.json")),
                   key=lambda p: (_order(p), os.path.basename(p)))
    order, views = [], {}
    for p in paths:
        d = _read_overlay(p)
        if d is None:
            continue
        name = os.path.basename(os.path.dirname(p))
        if name not in order:
            order.append(name)
        w = (d.get("worst") or [None])[0]
        views.setdefault(os.path.splitext(os.path.basename(p))[0], []).append(
            {"pass": name, "iou": d.get("iou"),
             "worst": None if w is None else
             {k: w.get(k) for k in ("col", "picture_col", "worst_mm", "top_off_mm",
                                    "bottom_off_mm", "top_mm", "bottom_mm", "only") if k in w}})
    out = []
    for view, passes in views.items():
        v = {"view": view, "passes": passes}
        v.update(_trend(passes))
        out.append(v)
    return {"folder": folder, "passes": order, "views": out}
