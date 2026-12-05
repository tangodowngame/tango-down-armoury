import math

import numpy as np

from . import draw, extents, geometry, masks
from . import overlay as overlay_


def dark_spec(threshold):
    return masks.describe("dark", threshold=float(threshold))


def alpha_spec(threshold=0.5):
    return masks.describe("alpha", threshold=float(threshold))


def colour_spec(rgb255, tol255):
    return masks.describe("colour", rgb=[int(v) for v in rgb255], tol=float(tol255))


def mask_for(rgba, spec, box=None):
    kind = spec["kind"]
    if kind == "dark":
        m = masks.dark(masks.flatten(rgba), spec["threshold"])
    elif kind == "alpha":
        m = masks.alpha(rgba, spec["threshold"])
    elif kind == "colour":
        m = masks.colour(masks.flatten(rgba), spec["rgb"], spec["tol"])
    else:
        raise ValueError("unknown mask %r" % kind)
    return masks.boxed(m, box) if box is not None else m


def profile(rgba, spec, box=None, step=10):
    box = masks.check_box(box, rgba.shape)
    m = mask_for(rgba, spec, box)
    report = {"size": [rgba.shape[1], rgba.shape[0]], "box": list(box), "mask": spec,
              "step": int(step)}
    report.update(extents.profile(m, step))
    return report, m


def colour_edges(rgba, spec, box=None):
    box = masks.check_box(box, rgba.shape)
    m = mask_for(rgba, spec, box)
    return {"size": [rgba.shape[1], rgba.shape[0]], "box": list(box), "mask": spec,
            "pixels": int(m.sum()), "bounds": extents.bounds(m),
            "rows": extents.row_edges(m)}, m


def grid(rgba, box=None, zoom=4, minor=10, every=5, scale=2, overlays=()):
    box = masks.check_box(box, rgba.shape)
    return draw.grid(masks.flatten(rgba), box, zoom, minor, every, scale, overlays)


def outline_overlays(m, bounds):
    out = [(masks.edge(m), draw.OUTLINE, 1.0)]
    if bounds:
        frame = np.zeros_like(m)
        c0, c1, r0, r1 = bounds["first_col"], bounds["last_col"], bounds["top_row"], bounds["bottom_row"]
        frame[r0:r1 + 1, [c0, c1]] = True
        frame[[r0, r1], c0:c1 + 1] = True
        out.insert(0, (frame, draw.BOUNDS, 0.8))
    return out


def outside(size, points):
    w, h = size
    return [geometry.point(p) for p in points
            if not (-0.5 <= p[0] <= w - 0.5 and -0.5 <= p[1] <= h - 0.5)]


def size_of(rgba):
    return [int(rgba.shape[1]), int(rgba.shape[0])]


def scale(size, a, b, length_mm, checks=()):
    report = {"size": list(size)}
    report.update(geometry.scale(a, b, length_mm, checks))
    pts = [a, b] + [p for c in checks for p in c[:2]]
    off = outside(size, pts)
    if off:
        report["warnings"] = ["points outside the picture: %s" % off]
    return report


def label(canvas, s, x, y, colour, scale_=2):
    w, h = draw.text_size(s, scale_)
    x = int(min(max(0, x - w // 2), canvas.shape[1] - w))
    y = int(min(max(0, y - h // 2), canvas.shape[0] - h))
    draw.fill(canvas, x - scale_, y - scale_, x + w + scale_ - 1, y + h + scale_ - 1, draw.PAPER)
    draw.text(canvas, s, x, y, colour, scale_)
    return {"text": s, "x": x, "y": y}


def measure(rgba, points, mm_per_px, out=False, box=None, zoom=2, minor=10, every=5, font=2):
    report = {"size": size_of(rgba)}
    report.update(geometry.measure(points, mm_per_px))
    off = outside(report["size"], points)
    if off:
        report["warnings"] = ["points outside the picture: %s" % off]
    if not out:
        return report, None
    canvas, meta = grid(rgba, box, zoom, minor, every, font)
    x0, y0 = meta["box"][:2]
    ml, mt = meta["origin"]

    def at(p):
        return (ml + (p[0] - x0) * zoom + (zoom - 1) / 2.0, mt + (p[1] - y0) * zoom + (zoom - 1) / 2.0)

    width = max(1, font // 2 + 1)
    for seg in report["segments"]:
        (X0, Y0), (X1, Y1) = at(seg["from"]), at(seg["to"])
        draw.line(canvas, X0, Y0, X1, Y1, draw.MEASURE, width)
    r = 2 * font
    for p in points:
        X, Y = at(p)
        draw.rect(canvas, X - r, Y - r, X + r, Y + r, draw.MEASURE, 1)
    labels = []
    for seg in report["segments"]:
        (X0, Y0), (X1, Y1) = at(seg["from"]), at(seg["to"])
        labels.append(label(canvas, "%.1f" % seg["mm"], (X0 + X1) / 2.0, (Y0 + Y1) / 2.0,
                            draw.MEASURE, font))
    meta["labels"] = labels
    meta["at"] = at
    return report, (canvas, meta)


def frame(rgba, reference, overall, grip, right=False, muzzle=None, butt=None, spec=None, box=None):
    size = size_of(rgba)
    found = {"muzzle": "given", "butt": "given"}
    report = {"size": size, "muzzle_side": "right" if right else "left"}
    if muzzle is None or butt is None:
        if spec is None:
            raise ValueError("give --muzzle and --butt, or a mask (--dark, --alpha or --colour) "
                             "to find them")
        b = masks.check_box(box, rgba.shape)
        m = mask_for(rgba, spec, b)
        bd = extents.bounds(m)
        if bd is None:
            raise ValueError("the mask is empty")
        report["mask"] = spec
        report["box"] = list(b)
        report["bounds"] = bd
        ends = (bd["last_col"], bd["first_col"]) if right else (bd["first_col"], bd["last_col"])
        if muzzle is None:
            muzzle, found["muzzle"] = ends[0], "mask"
        if butt is None:
            butt, found["butt"] = ends[1], "mask"
    warnings = []
    if right and muzzle < butt:
        warnings.append("--right says the muzzle points right, but the muzzle column is left of the butt")
    if not right and muzzle > butt:
        warnings.append("without --right the muzzle should point left, but the muzzle column is "
                        "right of the butt; add --right?")
    report.update({"muzzle_col": float(muzzle), "butt_col": float(butt), "found": found,
                   "overall_m": float(overall), "grip": [float(grip[0]), float(grip[1])],
                   "mm_per_px": geometry.frame_mm_per_px(muzzle, butt, overall),
                   "import": "from weapon_kit.frame import %s" % ("RightFrame" if right else "Frame"),
                   "line": geometry.frame_line(reference, size, muzzle, butt, overall, grip, right)})
    if warnings:
        report["warnings"] = warnings
    return report


def level(rgba, line_):
    out, meta = geometry.level(rgba, line_)
    c0, r0, c1, r1 = (float(v) for v in line_)
    theta = meta["angle_deg"]
    report = {"size": size_of(rgba), "line": [c0, r0, c1, r1], "angle_deg": round(theta, 4),
              "turned": "none" if theta == 0 else ("anticlockwise" if theta > 0 else "clockwise"),
              "out_size": meta["size"],
              "points": [{"in": [c, r], "out": [round(v, 2) for v in meta["to_out"](c, r)]}
                         for c, r in ((c0, r0), (c1, r1))]}
    return out, report, meta


def sheet_ends(rgba, muzzle_left=False):
    b = extents.bounds(mask_for(rgba, dark_spec(0.6)))
    if b is None:
        raise ValueError("no dark 0.6 pixels to find the muzzle and butt; give the columns")
    if muzzle_left:
        return float(b["first_col"]), float(b["last_col"])
    return float(b["last_col"]), float(b["first_col"])


def scale_sheet(items, px_per_mm=2.0, tick=50, font=2):
    if not items:
        raise ValueError("give at least one IMAGE:LENGTH_MM")
    for it in items:
        it["found"] = "given" if it.get("muzzle") is not None else "mask"
        if it.get("muzzle") is None:
            it["muzzle"], it["butt"] = sheet_ends(it["rgba"], it.get("muzzle_left", False))
    bands = [geometry.sheet_band(it["rgba"], it["length_mm"], it["muzzle"], it["butt"], px_per_mm)
             for it in items]
    pad = 10
    gutter = draw.text_size(len(items), font)[0] + 4 * font
    lo = min(b["x_min"] for b in bands)
    hi = max(b["x_max"] for b in bands)
    muzzle_x = int(math.floor(gutter + pad - lo))
    width = int(math.ceil(muzzle_x + hi + pad)) + 1
    longest = max(it["length_mm"] for it in items)
    tick_len = 2 * font
    header = 5 * font + 3 * font + tick_len
    gap = 2
    height = header + sum(b["height"] + gap for b in bands)
    canvas = np.ones((height, width, 3), np.float32)
    meta_bands = []
    y = header
    for i, (it, b) in enumerate(zip(items, bands)):
        rgb = masks.flatten(geometry.render_band(it["rgba"], b, it["muzzle"], muzzle_x, width))
        canvas[y:y + b["height"]] = rgb
        canvas[y:y + b["height"], :gutter] = draw.PAPER
        draw.text(canvas, i + 1, 2 * font, y + 2 * font, draw.INK, font)
        meta_bands.append({"index": i + 1, "image": it.get("name"), "length_mm": float(it["length_mm"]),
                           "muzzle_col": float(it["muzzle"]), "butt_col": float(it["butt"]),
                           "ends": it["found"],
                           "flipped": b["dir"] < 0, "scale": round(b["scale"], 5),
                           "rows": [y, y + b["height"]], "muzzle_x": muzzle_x,
                           "butt_x": round(muzzle_x - float(it["length_mm"]) * px_per_mm, 2)})
        y += b["height"]
        canvas[y:y + gap] = 0.6
        y += gap
    ticks = []
    last = 10 ** 9
    mm = 0
    while mm <= longest + 1e-9:
        X = int(round(muzzle_x - mm * px_per_mm))
        if X < gutter:
            break
        canvas[header - tick_len:header, X] = draw.MAJOR
        canvas[header:, X] = canvas[header:, X] * 0.5 + np.asarray(draw.MINOR) * 0.5
        w, h = draw.text_size(mm, font)
        lx = min(max(0, X - w // 2), width - w)
        t = {"mm": mm, "x": X}
        if lx + w + 2 * font < last:
            draw.text(canvas, mm, lx, font, draw.INK, font)
            t["label"] = [lx, font]
            last = lx
        ticks.append(t)
        mm += tick
    meta = {"size": [width, height], "px_per_mm": float(px_per_mm), "tick_mm": tick,
            "muzzle_x": muzzle_x, "header": header, "bands": meta_bands, "ticks": ticks}
    return canvas, meta


def overlay(ref, ren, ref_spec, ren_spec, shrink=None, mm_per_px=None, step=10, source_width=None):
    k = int(shrink) if shrink else overlay_.auto_shrink(ref, ren)
    f = float(source_width) / ref.shape[1] if source_width else 1.0
    report, canvas = overlay_.compare(ref, ren, lambda a: mask_for(a, ref_spec),
                                      lambda a: mask_for(a, ren_spec), k, mm_per_px, step, f)
    out = {"reference_size": size_of(ref), "render_size": size_of(ren),
           "reference_mask": ref_spec, "render_mask": ren_spec}
    if source_width:
        out["source_width"] = int(source_width)
    out.update(report)
    return out, canvas


def landmarks(ref, ren, pairs, mm_per_px, shrink=None, source_width=None):
    k = int(shrink) if shrink else overlay_.auto_shrink(ref, ren)
    f = float(source_width) / ref.shape[1] if source_width else 1.0
    report = {"reference_size": size_of(ref), "render_size": size_of(ren)}
    if source_width:
        report["source_width"] = int(source_width)
    report.update(overlay_.landmarks(pairs, mm_per_px, k, f))
    pic_size = [ref.shape[1] * f, ref.shape[0] * f]
    off = outside(pic_size, [p for _, p, _ in pairs]) + \
        outside(size_of(ren), [q for _, _, q in pairs])
    if off:
        report["warnings"] = ["points outside their picture: %s" % off]
    return report
