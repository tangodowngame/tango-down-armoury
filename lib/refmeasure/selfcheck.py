import contextlib
import importlib.util
import io
import json
import math
import os
import tempfile

import numpy as np

from . import commands, draw, extents, geometry
from . import overlay as overlay_

CHECKS = []


def check(fn):
    CHECKS.append(fn)
    return fn


class Report:

    def __init__(self, group):
        self.group = group
        self.items = []

    def add(self, name, ok, got, want):
        self.items.append({"name": "%s.%s" % (self.group, name), "ok": bool(ok),
                           "got": got, "want": want})
        return ok

    def near(self, name, got, want, tol=0):
        ok = got is not None and want is not None and abs(got - want) <= tol
        return self.add(name, ok, got, want)

    def equal(self, name, got, want):
        return self.add(name, got == want, got, want)

    def true(self, name, cond, detail=None):
        return self.add(name, bool(cond), detail, True)

    def bounds(self, name, got, want, tol=0):
        if got is None:
            return self.add(name, False, None, want)
        for k in ("first_col", "last_col", "top_row", "bottom_row"):
            self.near("%s.%s" % (name, k), got[k], want[k], tol)

    def moved(self, name, before, after, delta, tol=0):
        if before is None or after is None:
            return self.add(name + ".moved", False, [before, after], delta)
        return self.near(name + ".moved", after - before, delta, tol)


def canvas(w, h, value=1.0):
    a = np.ones((h, w, 4), np.float32)
    a[..., :3] = value
    return a


def bar(w=240, h=120, x=40, y=30, length=120, height=30, hole=(40, 10, 30, 10), shade=0.1):
    a = canvas(w, h)
    a[y:y + height, x:x + length, :3] = shade
    hx, hy, hw, hh = hole
    a[y + hy:y + hy + hh, x + hx:x + hx + hw, :3] = 1.0
    return a


def bar_want(x=40, y=30, length=120, height=30):
    return {"first_col": x, "last_col": x + length - 1, "top_row": y, "bottom_row": y + height - 1}


WALNUT = (150, 90, 40)


def walnut(w=200, h=100, x=50, y=20, height=50, width=40, dx=0):
    a = canvas(w, h, 0.5)
    rng = np.random.default_rng(7)
    for r in range(height):
        left = x + dx + r // 2
        noise = rng.integers(-10, 11, size=(width, 3))
        a[y + r, left:left + width, :3] = (np.array(WALNUT) + noise) / 255.0
    a[y:y + height, x + dx + 70:x + dx + 80, :3] = np.array((150, 90, 90)) / 255.0
    a[5:12, 10:190, :3] = 0.05
    return a


def walnut_edges(y=20, x=50, width=40, dx=0, r=0):
    left = x + dx + r // 2
    return left, left + width - 1


@check
def profile_dark(rep):
    spec = commands.dark_spec(0.6)
    base, _ = commands.profile(bar(), spec, step=10)
    rep.bounds("bounds", base["bounds"], bar_want())
    rep.equal("stations", [c["col"] for c in base["columns"]][:2] + [base["columns"][-1]["col"]], [40, 50, 150])
    rep.equal("hole_runs", extents.column(base, 90)["runs"], [[30, 39], [50, 59]])
    rep.equal("solid_runs", extents.column(base, 60)["runs"], [[30, 59]])
    row = extents.row(base["rows"], 40)
    rep.equal("row40", [row["left"], row["right"]], [40, 159])
    rep.equal("pixels", base["pixels"], 120 * 30 - 30 * 10)
    moved, _ = commands.profile(bar(x=53, y=37), spec, step=1)
    b0, b1 = base["bounds"], moved["bounds"]
    rep.moved("first_col", b0["first_col"], b1["first_col"], 13)
    rep.moved("bottom_row", b0["bottom_row"], b1["bottom_row"], 7)
    rep.equal("hole_runs_moved", extents.column(moved, 103)["runs"], [[37, 46], [57, 66]])
    grown, _ = commands.profile(bar(length=145, height=36), spec, step=10)
    rep.moved("last_col_resized", b0["last_col"], grown["bounds"]["last_col"], 25)
    rep.moved("bottom_resized", b0["bottom_row"], grown["bounds"]["bottom_row"], 6)
    rep.moved("first_col_resized", b0["first_col"], grown["bounds"]["first_col"], 0)


@check
def profile_threshold(rep):
    a = bar()
    a[30:60, 160:170, :3] = 0.55
    at6, _ = commands.profile(a, commands.dark_spec(0.6))
    at5, _ = commands.profile(a, commands.dark_spec(0.5))
    rep.near("last_col_t0.6", at6["bounds"]["last_col"], 169)
    rep.near("last_col_t0.5", at5["bounds"]["last_col"], 159)


@check
def profile_box(rep):
    a = bar()
    a[80:100, 180:220, :3] = 0.1
    spec = commands.dark_spec(0.6)
    r, _ = commands.profile(a, spec, box=(170, 70, 240, 120))
    rep.bounds("bounds", r["bounds"], {"first_col": 180, "last_col": 219, "top_row": 80, "bottom_row": 99})
    r2, _ = commands.profile(a, spec, box=(170, 85, 200, 120))
    rep.bounds("clipped", r2["bounds"], {"first_col": 180, "last_col": 199, "top_row": 85, "bottom_row": 99})


@check
def profile_alpha(rep):
    def img(x, y):
        a = canvas(160, 90, 0.0)
        a[..., 3] = 0.0
        a[y:y + 20, x:x + 60, 3] = 0.8
        a[y - 1, x:x + 60, 3] = 0.5
        return a
    base, _ = commands.profile(img(30, 40), commands.alpha_spec())
    rep.bounds("bounds", base["bounds"], {"first_col": 30, "last_col": 89, "top_row": 40, "bottom_row": 59})
    moved, _ = commands.profile(img(41, 35), commands.alpha_spec())
    rep.moved("first_col", base["bounds"]["first_col"], moved["bounds"]["first_col"], 11)
    rep.moved("top_row", base["bounds"]["top_row"], moved["bounds"]["top_row"], -5)
    dark, _ = commands.profile(img(30, 40), commands.dark_spec(0.6))
    rep.bounds("dark_flattened", dark["bounds"], {"first_col": 30, "last_col": 89, "top_row": 39, "bottom_row": 59})


@check
def colour_edges(rep):
    spec = commands.colour_spec(WALNUT, 20)
    base, _ = commands.colour_edges(walnut(), spec)
    rep.bounds("bounds", base["bounds"], {"first_col": 50, "last_col": 50 + 24 + 39, "top_row": 20, "bottom_row": 69})
    rep.equal("rows", len(base["rows"]), 50)
    for r in (20, 21, 37, 69):
        e = extents.row(base["rows"], r)
        rep.equal("row%d" % r, [e["left"], e["right"]], list(walnut_edges(r=r - 20)))
    moved, _ = commands.colour_edges(walnut(dx=9), spec)
    for r in (20, 45):
        a, b = extents.row(base["rows"], r), extents.row(moved["rows"], r)
        rep.moved("row%d.left" % r, a["left"], b["left"], 9)
        rep.moved("row%d.right" % r, a["right"], b["right"], 9)
    tight, _ = commands.colour_edges(walnut(), commands.colour_spec(WALNUT, 5))
    rep.true("tight_tol_drops_noise", tight["pixels"] < base["pixels"] // 2, tight["pixels"])
    boxed, _ = commands.colour_edges(walnut(), spec, box=(0, 30, 200, 41))
    rep.equal("box_rows", [boxed["rows"][0]["row"], boxed["rows"][-1]["row"]], [30, 40])


@check
def colour_tol_inclusive(rep):
    a = canvas(80, 60)
    a[10:30, 20:45, :3] = np.array((132, 68, 40), np.float32) / 255.0
    at, _ = commands.colour_edges(a, commands.colour_spec((120, 80, 40), 12))
    rep.equal("at_tol.pixels", at["pixels"], 20 * 25)
    rep.bounds("at_tol", at["bounds"], {"first_col": 20, "last_col": 44, "top_row": 10, "bottom_row": 29})
    below, _ = commands.colour_edges(a, commands.colour_spec((120, 80, 40), 11))
    rep.equal("below_tol.pixels", below["pixels"], 0)


@check
def grid(rep):
    a = bar()
    a[44, 73, :3] = (0.0, 1.0, 0.0)
    for box in ((37, 21, 141, 90), (51, 26, 155, 95)):
        tag = "box%d_%d" % box[:2]
        g, meta = commands.grid(a, box=box, zoom=3, minor=10, every=5, scale=2)
        ml, mt = meta["origin"]
        X, Y = draw.to_canvas(meta, 73, 44)
        rep.true(tag + ".marker", np.allclose(g[Y, X], (0.0, 1.0, 0.0)), [int(X), int(Y)])
        rep.true(tag + ".marker_left_of", not np.allclose(g[Y, X - 3], (0.0, 1.0, 0.0)), None)
        cols = [l["value"] for l in meta["labels"] if l["axis"] == "col"]
        rows = [l["value"] for l in meta["labels"] if l["axis"] == "row"]
        rep.equal(tag + ".col_labels", cols, [c for c in range(0, 300, 50) if box[0] <= c < box[2]])
        rep.equal(tag + ".row_labels", rows, [r for r in range(0, 300, 50) if box[1] <= r < box[3]])
        for l in meta["labels"]:
            name = "%s.%s%d" % (tag, l["axis"], l["value"])
            want = ml + (l["value"] - box[0]) * 3 if l["axis"] == "col" else mt + (l["value"] - box[1]) * 3
            rep.equal(name + ".line", l["line"], want)
            if l["axis"] == "col":
                rep.true(name + ".red", np.allclose(g[mt + 5, want], draw.MAJOR), None)
            else:
                rep.true(name + ".red", np.allclose(g[want, ml + 5], draw.MAJOR), None)
            m = draw.text_mask(l["value"], 2)
            h, w = m.shape
            region = g[l["y"]:l["y"] + h, l["x"]:l["x"] + w]
            rep.true(name + ".digits", (np.all(region == 0.0, axis=2) == m).all(), None)


@check
def png_round_trip(rep):
    from . import image
    d = tempfile.mkdtemp(prefix="refmeasure-")
    a = bar()
    path = image.save(os.path.join(d, "bar.png"), a[..., :3])
    back = image.load(path)
    rep.equal("shape", list(back.shape), [120, 240, 4])
    rep.near("max_diff", float(np.abs(back[..., :3] - a[..., :3]).max()), 0.0, 1.0 / 255)
    r, _ = commands.profile(back, commands.dark_spec(0.6))
    rep.bounds("bounds", r["bounds"], bar_want())
    rgba = np.zeros((50, 80, 4), np.uint8)
    rgba[10:30, 20:61] = (200, 100, 50, 255)
    rgba[30, 20:61, 3] = 100
    path = image.save(os.path.join(d, "alpha.png"), rgba)
    back = image.load(path)
    rep.near("alpha_diff", float(np.abs(back * 255 - rgba).max()), 0.0, 1.0)
    r, _ = commands.profile(back, commands.alpha_spec())
    rep.bounds("alpha_bounds", r["bounds"], {"first_col": 20, "last_col": 60, "top_row": 10, "bottom_row": 29})
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    os.rmdir(d)


@check
def scale(rep):
    spec = commands.dark_spec(0.6)

    def ends(a):
        b = commands.profile(a, spec)[0]["bounds"]
        return (b["first_col"], 45), (b["last_col"], 45)

    a, b = ends(bar())
    gap = [c["col"] for c in commands.profile(bar(), spec, step=1)[0]["columns"] if len(c["runs"]) == 2]
    rep.equal("hole_found", [gap[0], gap[-1]], [80, 109])
    hole = ((gap[0], 45), (gap[-1], 45), 145.0)
    off = ((gap[0], 45), (gap[-1], 45), 200.0)
    top = commands.profile(bar(), spec, step=1)[0]["columns"][0]
    edge = ((top["col"], top["top"] + 2), (top["col"], top["bottom"] - 3), 150.0)
    r = commands.scale((240, 120), a, b, 595.0, [hole, off, edge])
    rep.near("mm_per_px", r["mm_per_px"], 5.0, 1e-9)
    rep.near("hole_measured", r["checks"][0]["measured_mm"], 145.0, 1e-6)
    rep.near("hole_residual", r["checks"][0]["residual_mm"], 0.0, 1e-6)
    rep.equal("hole_close", r["checks"][0]["close_enough"], True)
    rep.near("off_residual", r["checks"][1]["residual_mm"], -55.0, 1e-6)
    rep.near("off_margin", r["checks"][1]["margin_mm"], 25.0, 1e-9)
    rep.equal("off_flagged", r["checks"][1]["close_enough"], False)
    rep.equal("edge_flagged", [r["checks"][2]["residual_mm"], r["checks"][2]["close_enough"]],
              [-30.0, False])
    rep.equal("all_close", r["all_close_enough"], False)
    rep.near("margin_25", geometry.margin(400), 25.0, 1e-9)
    rep.near("margin_5pc", geometry.margin(1000), 50.0, 1e-9)
    near = commands.scale((240, 120), a, b, 595.0, [(hole[0], hole[1], 120.0)])
    rep.equal("residual_equal_margin_ok", [near["checks"][0]["residual_mm"], near["checks"][0]["close_enough"]],
              [25.0, True])
    a2, b2 = ends(bar(length=144))
    rep.moved("butt_found", b[0], b2[0], 24)
    r2 = commands.scale((240, 120), a2, b2, 595.0, [hole])
    rep.near("mm_per_px_ratio", r2["mm_per_px"] / r["mm_per_px"], 119.0 / 143.0, 1e-9)
    rep.near("check_moves", r2["checks"][0]["measured_mm"], 145.0 * 119.0 / 143.0, 0.01)
    rep.equal("outside_warned", "warnings" in commands.scale((240, 120), a, (300, 45), 595.0), True)


@check
def measure(rep):
    a = bar()
    pts = [(40, 30), (70, 70), (70, 90)]
    r, (g, meta) = commands.measure(a, pts, 2.0, True, None, 2, 10, 5, 2)
    rep.equal("px", [s["px"] for s in r["segments"]], [50.0, 20.0])
    rep.equal("mm", [s["mm"] for s in r["segments"]], [100.0, 40.0])
    rep.near("total_mm", r["total_mm"], 140.0, 1e-9)
    rep.equal("dx_dy", [r["segments"][0]["dx_px"], r["segments"][0]["dy_px"]], [30.0, 40.0])
    rep.equal("labels", [l["text"] for l in meta["labels"]], ["100.0", "40.0"])
    for i, l in enumerate(meta["labels"]):
        m = draw.text_mask(l["text"], 2)
        h, w = m.shape
        region = g[l["y"]:l["y"] + h, l["x"]:l["x"] + w]
        ink = np.all(np.abs(region - np.asarray(draw.MEASURE, np.float32)) < 1e-6, axis=2)
        rep.true("label%d.digits" % i, (ink == m).all(), None)
    X0, Y0 = meta["at"]((40, 30))
    X1, Y1 = meta["at"]((70, 70))
    X, Y = int(round(X0 + (X1 - X0) / 4)), int(round(Y0 + (Y1 - Y0) / 4))
    rep.true("line_drawn", np.allclose(g[Y, X], draw.MEASURE), [X, Y])
    Xs, Ys = draw.to_canvas(meta, 40, 30)
    rep.true("point_on_pixel", abs(X0 - Xs) <= 0.5 and abs(Y0 - Ys) <= 0.5, [X0, Y0, Xs, Ys])
    moved, _ = commands.measure(a, [(40, 30), (70, 70), (70, 105)], 2.0)
    rep.moved("segment2", r["segments"][1]["mm"], moved["segments"][1]["mm"], 30.0, 1e-9)
    rescaled, _ = commands.measure(a, pts, 3.0)
    rep.near("scale_ratio", rescaled["total_mm"] / r["total_mm"], 1.5, 1e-9)


@check
def frame(rep):
    from weapon_kit.frame import Frame, RightFrame
    spec = commands.dark_spec(0.6)
    r = commands.frame(bar(), "refs/x.png", 0.595, (100, 50), True, spec=spec)
    rep.equal("right_ends", [r["muzzle_col"], r["butt_col"]], [159.0, 40.0])
    rep.equal("line", r["line"], 'RightFrame("refs/x.png", 240, 120, 159.0, 40.0, 0.595, 100.0, 50.0)')
    rep.near("mm_per_px", r["mm_per_px"], 5.0, 1e-9)
    f = eval(r["line"], {"Frame": Frame, "RightFrame": RightFrame})
    rep.equal("built", [type(f).__name__, f.ref_w, f.ref_h, f.muzzle_col, f.butt_col, f.grip_col, f.grip_row],
              ["RightFrame", 240, 120, 159.0, 40.0, 100.0, 50.0])
    rep.near("kit_mm_per_px", f.mm_per_px, r["mm_per_px"], 1e-12)
    rep.true("muzzle_forward", f.Y(159) < 0 < f.Y(40), [f.Y(159), f.Y(40)])
    left = commands.frame(bar(), "x.png", 0.595, (100, 50), False, spec=spec)
    rep.equal("left_ends", [left["muzzle_col"], left["butt_col"]], [40.0, 159.0])
    rep.equal("left_line", left["line"].split("(")[0], "Frame")
    rep.equal("left_no_warning", "warnings" in left, False)
    given = commands.frame(bar(), "x.png", 0.595, (100, 50), True, muzzle=158.5, spec=spec)
    rep.equal("given_muzzle", [given["muzzle_col"], given["found"]["muzzle"], given["found"]["butt"]],
              [158.5, "given", "mask"])
    rep.equal("wrong_side_warned", "warnings" in commands.frame(bar(), "x", 0.5, (0, 0), True, 10, 100), True)
    moved = commands.frame(bar(x=53), "x.png", 0.595, (100, 50), True, spec=spec)
    rep.moved("muzzle", r["muzzle_col"], moved["muzzle_col"], 13)
    rep.moved("butt", r["butt_col"], moved["butt_col"], 13)
    grown = commands.frame(bar(length=144), "x.png", 0.595, (100, 50), True, spec=spec)
    rep.near("mm_per_px_ratio", grown["mm_per_px"] / r["mm_per_px"], 119.0 / 143.0, 1e-9)
    boxed = commands.frame(bar(), "x.png", 0.595, (100, 50), True, spec=spec, box=(0, 0, 120, 120))
    rep.equal("box_muzzle", boxed["muzzle_col"], 119.0)


def tilted(theta, w=320, h=220, length=200, height=24, cx=160.0, cy=110.0):
    t = math.radians(theta)
    c, s = math.cos(t), math.sin(t)
    X, Y = np.meshgrid(np.arange(w, dtype=np.float64) - cx, np.arange(h, dtype=np.float64) - cy)
    u = c * X + s * Y
    v = -s * X + c * Y
    a = canvas(w, h)
    a[(np.abs(u) <= length / 2.0) & (np.abs(v) <= height / 2.0), :3] = 0.1
    top = [(cx + uu * c + height / 2.0 * s, cy + uu * s - height / 2.0 * c) for uu in (-80.0, 80.0)]
    return a, top[0] + top[1]


def level_span(rep, name, out, inner=0.8):
    m = commands.mask_for(out, commands.dark_spec(0.6))
    b = extents.bounds(m)
    span = b["last_col"] - b["first_col"]
    lo = b["first_col"] + int(span * (1 - inner) / 2)
    hi = b["last_col"] - int(span * (1 - inner) / 2)
    cols = extents.columns(m, 1, b)
    tops = [c["top"] for c in cols if lo <= c["col"] <= hi]
    bottoms = [c["bottom"] for c in cols if lo <= c["col"] <= hi]
    rep.true(name + ".top_span", max(tops) - min(tops) <= 1, [min(tops), max(tops)])
    rep.true(name + ".bottom_span", max(bottoms) - min(bottoms) <= 1, [min(bottoms), max(bottoms)])
    return b, tops, bottoms


@check
def level(rep):
    a, line = tilted(0.0)
    out, r, _ = commands.level(a, line)
    rep.near("flat_angle", r["angle_deg"], 0.0, 1e-9)
    rep.equal("flat_size", r["out_size"], [320, 220])
    rep.near("flat_identity", float(np.abs(out - a).max()), 0.0, 1e-5)
    results = {}
    for theta in (7.0, -4.0, 23.0):
        a, line = tilted(theta)
        out, r, meta = commands.level(a, line)
        tag = "t%g" % theta
        results[theta] = r
        rep.near(tag + ".angle", r["angle_deg"], theta, 1e-6)
        rep.equal(tag + ".turned", r["turned"], "anticlockwise" if theta > 0 else "clockwise")
        p, q = r["points"]
        rep.near(tag + ".same_row", p["out"][1], q["out"][1], 0.011)
        rep.near(tag + ".length_kept", q["out"][0] - p["out"][0], 160.0, 0.02)
        b, tops, bottoms = level_span(rep, tag, out)
        rep.near(tag + ".height", np.median(bottoms) - np.median(tops) + 1, 24, 1)
        rep.near(tag + ".top_at_point", np.median(tops), p["out"][1], 1)
        rep.near(tag + ".length", b["last_col"] - b["first_col"] + 1, 200, 1)
        t = math.radians(theta)
        rep.equal(tag + ".size", r["out_size"],
                  [math.ceil(320 * abs(math.cos(t)) + 220 * abs(math.sin(t)) - 1e-6),
                   math.ceil(320 * abs(math.sin(t)) + 220 * abs(math.cos(t)) - 1e-6)])
        rep.near(tag + ".corner_clear", float(out[0, 0, 3]), 0.0 if theta else 1.0, 1e-6)
    rep.moved("angle_follows", results[7.0]["angle_deg"], results[-4.0]["angle_deg"], -11.0, 1e-6)
    a, line = tilted(7.0)
    c0, r0, c1, r1 = line
    _, back, _ = commands.level(a, (c1, r1, c0, r0))
    rep.near("reversed_line", back["angle_deg"], 7.0, 1e-6)
    a, line = tilted(7.0, cx=190.0)
    _, shifted, _ = commands.level(a, line)
    rep.moved("point_follows", results[7.0]["points"][0]["out"][0], shifted["points"][0]["out"][0],
              30.0 * math.cos(math.radians(7.0)), 0.02)


@check
def scale_sheet(rep):
    spec = commands.dark_spec(0.6)
    one = {"name": "one", "rgba": bar(), "length_mm": 119.0, "muzzle": 159, "butt": 40}
    two = {"name": "two", "rgba": bar(w=300, x=50, length=161)[:, ::-1].copy(), "length_mm": 80.0,
           "muzzle": 300 - 1 - 210, "butt": 300 - 1 - 50}

    def found(canvas, meta, i):
        b = meta["bands"][i]
        y0, y1 = b["rows"]
        m = commands.mask_for(canvas, spec, (meta["bands"][0]["muzzle_x"] - 400, y0, canvas.shape[1], y1))
        m[:, :draw.text_size(len(meta["bands"]), 2)[0] + 8] = False
        return extents.bounds(m)

    g, meta = commands.scale_sheet([one, two], 1.0, 50, 2)
    mx = meta["muzzle_x"]
    rep.equal("flipped", [b["flipped"] for b in meta["bands"]], [False, True])
    rep.near("scale_one", meta["bands"][0]["scale"], 1.0, 1e-9)
    rep.near("scale_two", meta["bands"][1]["scale"], 0.5, 1e-9)
    b1, b2 = found(g, meta, 0), found(g, meta, 1)
    rep.near("one.muzzle", b1["last_col"], mx, 1)
    rep.near("one.butt", b1["first_col"], mx - 119, 1)
    rep.near("two.muzzle", b2["last_col"], mx, 1)
    rep.near("two.butt", b2["first_col"], mx - 80, 1)
    rep.near("one.height", b1["bottom_row"] - b1["top_row"] + 1, 30, 1)
    rep.near("two.height", b2["bottom_row"] - b2["top_row"] + 1, 15, 1)
    rep.equal("ticks", [(t["mm"], t["x"]) for t in meta["ticks"]], [(0, mx), (50, mx - 50), (100, mx - 100)])
    h = meta["header"]
    for t in meta["ticks"]:
        rep.true("tick%d.red" % t["mm"], np.allclose(g[h - 1, t["x"]], draw.MAJOR), None)
        if "label" in t:
            m = draw.text_mask(t["mm"], 2)
            lx, ly = t["label"]
            region = g[ly:ly + m.shape[0], lx:lx + m.shape[1]]
            rep.true("tick%d.digits" % t["mm"], (np.all(region == 0.0, axis=2) == m).all(), None)
    rep.equal("labelled", [t["mm"] for t in meta["ticks"] if "label" in t], [0, 50, 100])
    two["length_mm"] = 130.0
    g2, meta2 = commands.scale_sheet([one, two], 1.0, 50, 2)
    c1 = found(g2, meta2, 1)
    rep.moved("two.butt_lengthened", b2["first_col"] - mx, c1["first_col"] - meta2["muzzle_x"], -50, 1)
    rep.moved("two.muzzle_kept", b2["last_col"] - mx, c1["last_col"] - meta2["muzzle_x"], 0, 0)
    g3, meta3 = commands.scale_sheet([one, two], 2.0, 50, 2)
    c3 = found(g3, meta3, 0)
    rep.near("one.butt_at_2px", c3["first_col"], meta3["muzzle_x"] - 238, 1)
    right = {"name": "one", "rgba": bar(), "length_mm": 119.0, "muzzle": None, "butt": None}
    left = {"name": "two", "rgba": two["rgba"], "length_mm": 130.0, "muzzle": None, "butt": None,
            "muzzle_left": True}
    g4, meta4 = commands.scale_sheet([right, left], 1.0, 50, 2)
    rep.equal("mask_ends", [[b["muzzle_col"], b["butt_col"], b["ends"]] for b in meta4["bands"]],
              [[159.0, 40.0, "mask"], [89.0, 249.0, "mask"]])
    rep.true("mask_ends_same_sheet", g4.shape == g2.shape and np.abs(g4 - g2).max() < 1e-6, None)
    moved = {"name": "one", "rgba": bar(x=53), "length_mm": 119.0, "muzzle": None, "butt": None}
    meta5 = commands.scale_sheet([moved], 1.0, 50, 2)[1]
    rep.moved("mask_muzzle_follows", 159.0, meta5["bands"][0]["muzzle_col"], 13)


SOLID = (0, 0, 0, 0)


def rendered(w=240, h=120, x=40, y=30, length=120, height=30, bumps=()):
    a = np.zeros((h, w, 4), np.float32)
    a[..., :3] = 0.3
    a[y:y + height, x:x + length, 3] = 1.0
    for bx, by, bw, bh in bumps:
        a[by:by + bh, bx:bx + bw, 3] = 1.0
    return a


def compared(ref, ren, mm_per_px=None, step=10, shrink=None, source_width=None):
    return commands.overlay(ref, ren, commands.dark_spec(0.6), commands.alpha_spec(0.5), shrink,
                            mm_per_px, step, source_width)


@check
def overlay(rep):
    r, canvas = compared(bar(hole=SOLID), rendered())
    rep.equal("same", [r["iou"], r["picture_only"], r["render_only"], r["shrink"]], [1.0, 0, 0, 1])
    rep.equal("canvas_shape", list(canvas.shape), [360, 240, 3])
    r, canvas = compared(bar(hole=SOLID), rendered(y=34))
    rep.equal("shift_counts", [r["picture_only"], r["render_only"], r["intersection"], r["union"]],
              [480, 480, 120 * 26, 120 * 34])
    rep.near("shift_iou", r["iou"], round(26.0 / 34.0, 4), 0)
    rep.true("panel_picture", np.allclose(canvas[40, 60], 0.1), canvas[40, 60].tolist())
    rep.true("panel_render", np.allclose(canvas[120 + 40, 60], 0.3), canvas[160, 60].tolist())
    rep.true("panel_render_white", np.allclose(canvas[120 + 5, 5], 1.0), canvas[125, 5].tolist())
    rep.true("panel_grey", np.allclose(canvas[240 + 45, 60], overlay_.GREY), canvas[285, 60].tolist())
    rep.true("panel_blue", np.allclose(canvas[240 + 31, 60], overlay_.BLUE), canvas[271, 60].tolist())
    rep.true("panel_red", np.allclose(canvas[240 + 62, 60], overlay_.RED), canvas[302, 60].tolist())
    rep.true("panel_white", np.allclose(canvas[240 + 5, 5], 1.0), canvas[245, 5].tolist())
    big = bar(w=481, h=241, x=80, y=60, length=240, height=60, hole=SOLID)
    r, _ = compared(big, rendered())
    rep.equal("shrunk", [r["shrink"], r["size"], r["iou"], r["picture_only"], r["render_only"]],
              [2, [240, 120], 1.0, 0, 0])
    r, _ = compared(big, rendered(w=250, h=125))
    rep.equal("cut_to_common", r["size"], [240, 120])
    r, _ = compared(bar(hole=SOLID), rendered(), shrink=2)
    rep.equal("given_shrink", [r["shrink"], r["size"]], [2, [120, 60]])
    a = np.arange(25, dtype=np.float32).reshape(5, 5, 1)
    sh = overlay_.shrink(a, 2)
    rep.equal("shrink_means", [list(sh.shape), float(sh[0, 0, 0]), float(sh[1, 1, 0])], [[2, 2, 1], 3.0, 15.0])
    rep.true("no_scale_no_stations", "stations" not in compared(bar(), rendered())[0], None)


@check
def overlay_moves(rep):
    s = 0.5
    seen = {}
    for d in (2, 5):
        r, _ = compared(bar(hole=SOLID), rendered(y=30 + d), s)
        seen[d] = r
        st = r["stations"]
        rep.equal("d%d.cols" % d, [e["col"] for e in st], list(range(40, 160, 10)))
        rep.true("d%d.all_tops" % d, all(e["top_mm"] == d * s for e in st), [e["top_mm"] for e in st])
        rep.true("d%d.all_bottoms" % d, all(e["bottom_mm"] == d * s for e in st), None)
        rep.near("d%d.iou" % d, r["iou"], round((30.0 - d) / (30.0 + d), 4), 0)
        rep.equal("d%d.ten_worst" % d, len(r["worst"]), 10)
    rep.moved("worst_follows_shift", seen[2]["worst"][0]["worst_mm"], seen[5]["worst"][0]["worst_mm"], 3 * s, 1e-9)
    rep.true("iou_falls", seen[5]["iou"] < seen[2]["iou"], [seen[2]["iou"], seen[5]["iou"]])
    big = bar(w=480, h=240, x=80, y=60, length=240, height=60, hole=SOLID)
    at = {}
    for cx in (78, 98):
        r, _ = compared(big, rendered(bumps=[(cx, 24, 5, 6)]), s)
        w = r["worst"][0]
        at[cx] = w
        rep.equal("bump%d.where" % cx, [w["col"], w["picture_col"]], [cx + 2, 2 * (cx + 2)])
        rep.near("bump%d.top_mm" % cx, w["top_mm"], -6 * s * 2, 1e-9)
        rep.near("bump%d.next" % cx, r["worst"][1]["worst_mm"], 0.0, 1e-9)
    rep.moved("bump_moves", at[78]["col"], at[98]["col"], 20)
    r, _ = compared(bar(hole=SOLID), rendered(x=43), s)
    rep.equal("ends", [r["ends"]["first_col_mm"], r["ends"]["last_col_mm"]], [3 * s, 3 * s])
    r, _ = compared(bar(hole=SOLID), rendered(length=135), s)
    w = r["worst"][0]
    rep.equal("render_only_station", [w["col"], w.get("only"), w["worst_mm"], w["top_off_mm"]],
              [170, "render", 11 * s, 11 * s])
    rep.equal("last_col_mm", r["ends"]["last_col_mm"], 15 * s)


@check
def overlay_artefact(rep):
    s = 0.5
    pic = bar(hole=SOLID)
    pic[10:30, 40:60, :3] = 0.1

    def run(bx=98, bh=10):
        r, _ = compared(pic, rendered(bumps=[(40, 10, 22, 20), (bx, 30 - bh, 6, bh)]), s)
        return r, {e["col"]: e for e in r["stations"]}

    r, at = run()
    rows = sorted(r["stations"], key=lambda e: -max(abs(e["top_mm"]), abs(e["bottom_mm"])))
    rep.equal("rows_would_rank_col60", [rows[0]["col"], rows[0]["top_mm"]], [60, -20 * s])
    w = r["worst"][0]
    rep.equal("bump_first", w["col"], 100)
    rep.near("bump_mm", w["worst_mm"], 10 * s, s)
    rep.near("bump_proud", w["top_off_mm"], 10 * s, s)
    rep.true("edge_small", at[60]["worst_mm"] <= 0.71, at[60]["worst_mm"])
    rep.true("edge_not_second", r["worst"][1]["worst_mm"] <= 0.71, r["worst"][1])
    moved, _ = run(bx=118)
    rep.moved("bump_moves", w["col"], moved["worst"][0]["col"], 20)
    tall, _ = run(bh=14)
    rep.near("bump14_mm", tall["worst"][0]["worst_mm"], 14 * s, s)
    rep.equal("bump14_where", tall["worst"][0]["col"], 100)


@check
def overlay_source(rep):
    s = 0.5
    ren = rendered(bumps=[(88, 24, 5, 6)])
    seen = {}
    for f in (2, 3):
        source = bar(w=240 * f, h=120 * f, x=40 * f, y=30 * f, length=120 * f, height=30 * f, hole=SOLID)
        full, _ = compared(source, ren, s)
        small, _ = compared(overlay_.shrink(source, f), ren, s, source_width=240 * f)
        plain, _ = compared(overlay_.shrink(source, f), ren, s)
        w, ws, wp = full["worst"][0], small["worst"][0], plain["worst"][0]
        tag = "x%d" % f
        rep.equal(tag + ".full", [full["shrink"], w["col"], w["picture_col"]], [f, 90, 90 * f])
        rep.equal(tag + ".resized", [small["shrink"], ws["col"], ws["picture_col"]], [1, 90, 90 * f])
        rep.near(tag + ".mm_kept", ws["worst_mm"], w["worst_mm"], 1e-9)
        rep.near(tag + ".top_mm", ws["top_mm"], -6 * s * f, 1e-9)
        rep.near(tag + ".overlay_mm_per_px", small["overlay_mm_per_px"], s * f, 1e-12)
        rep.equal(tag + ".ends", small["ends"], full["ends"])
        rep.equal(tag + ".unscaled", [wp["picture_col"], wp["worst_mm"]], [90, w["worst_mm"] / f])
        rows = {"picture": [30 * f, 59 * f], "render": [24 * f, 59 * f]}
        rep.equal(tag + ".full_rows", w["picture_row"], rows)
        rep.equal(tag + ".resized_rows", ws["picture_row"], rows)
        rep.equal(tag + ".unscaled_rows", wp["picture_row"], {"picture": [30, 59], "render": [24, 59]})
        seen[f] = ws
    rep.moved("follows_resize", seen[2]["picture_col"], seen[3]["picture_col"], 90)
    rep.moved("rows_follow_resize", seen[2]["picture_row"]["render"][0], seen[3]["picture_row"]["render"][0], 24)
    odd, _ = compared(overlay_.shrink(bar(w=480, h=240, x=80, y=60, length=240, height=60, hole=SOLID), 2),
                      ren, s, source_width=500)
    rep.equal("fractional", odd["worst"][0]["picture_col"], round(90 * 500 / 240.0, 1))
    rep.equal("fractional_rows", odd["worst"][0]["picture_row"]["picture"],
              [round(v * 500 / 240.0, 1) for v in (30, 59)])
    r, _ = compared(bar(hole=SOLID), rendered(length=135), s)
    rep.equal("one_mask_rows", r["worst"][0]["picture_row"], {"picture": None, "render": [30, 59]})


def cli_module():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                        "tools", "refmeasure.py")
    spec = importlib.util.spec_from_file_location("refmeasure_cli", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def plain(x):
    return json.loads(json.dumps(x))


@check
def cli(rep):
    from . import image
    mod = cli_module()

    def run(argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = mod.main([str(v) for v in argv])
        lines = [l for l in out.getvalue().splitlines() if l.startswith(mod.PREFIX)]
        return rc, json.loads(lines[-1][len(mod.PREFIX):]) if lines else {}

    def same(name, argv, want, png=None, canvas=None):
        rc, got = run(argv)
        rep.equal(name + ".rc", [rc, got.get("ok"), got.get("error")], [0, True, None])
        for k, v in plain(want).items():
            rep.equal("%s.%s" % (name, k), got.get(k), v)
        if png is not None:
            back = image.load(png)[..., :canvas.shape[2]]
            diff = float(np.abs(back - canvas).max()) if back.shape == canvas.shape else None
            rep.near(name + ".png", diff, 0.0, 1.0 / 255 + 1e-6)
        return got

    with tempfile.TemporaryDirectory() as d:
        def saved(name, a):
            path = image.save(os.path.join(d, name), a)
            return path, image.load(path)

        pb_a = bar()
        pb_a[30:60, 160:170, :3] = 0.58
        bar_p, pb = saved("bar.png", pb_a[..., :3])
        ren_a = rendered(bumps=[(100, 20, 6, 10)])
        ren_a[60:64, 60:90, 3] = 0.45
        ren_p, ren = saved("ren.png", ren_a)
        wal_p, wal = saved("walnut.png", walnut()[..., :3])
        tilt_a, line = tilted(7.0)
        tilt_p, tilt = saved("tilt.png", tilt_a[..., :3])
        flip_p, flip = saved("flip.png", bar(w=300, x=50, length=161)[:, ::-1, :3].copy())
        big_a = bar(w=480, h=240, x=80, y=60, length=240, height=60, hole=SOLID)
        big_a[20:60, 200:230, :3] = 0.55
        big_p, big = saved("big.png", big_a[..., :3])
        draw_opts = ["--zoom", 3, "--minor", 5, "--every", 4, "--font", 1]

        out = os.path.join(d, "grid.png")
        canvas, meta = commands.grid(pb, (37, 21, 141, 90), 3, 5, 4, 1)
        same("grid", ["grid", bar_p, "--box", 37, 21, 141, 90, "--out", out] + draw_opts,
             {"box": meta["box"], "out_size": meta["size"], "origin": meta["origin"], "zoom": 3,
              "minor": 5, "major": meta["major"]}, out, canvas)

        out = os.path.join(d, "profile.png")
        box = (30, 20, 200, 100)
        want, m = commands.profile(pb, commands.dark_spec(0.55), box, 7)
        canvas, _ = commands.grid(pb, box, 3, 5, 4, 1, commands.outline_overlays(m, want["bounds"]))
        same("profile_dark", ["profile", bar_p, "--dark", 0.55, "--box"] + list(box) +
             ["--step", 7, "--out", out] + draw_opts, want, out, canvas)
        same("profile_alpha", ["profile", ren_p, "--alpha", 0.4, "--step", 9],
             commands.profile(ren, commands.alpha_spec(0.4), None, 9)[0])
        same("profile_colour", ["profile", wal_p, "--colour", 150, 90, 40, "--tol", 12],
             commands.profile(wal, commands.colour_spec(WALNUT, 12))[0])
        same("colour_edges", ["colour-edges", wal_p, "--colour", 150, 90, 40, "--tol", 17,
                              "--box", 0, 25, 200, 60],
             commands.colour_edges(wal, commands.colour_spec(WALNUT, 17), (0, 25, 200, 60))[0])

        checks = [((80, 45), (109, 45), 145.0), ((40, 32), (40, 56), 150.0)]
        same("scale", ["scale", bar_p, "--a", 40, 45, "--b", 159, 45, "--length", 595,
                       "--check", 80, 45, 109, 45, 145, "--check", 40, 32, 40, 56, 150],
             commands.scale(commands.size_of(pb), (40, 45), (159, 45), 595.0, checks))

        out = os.path.join(d, "measure.png")
        pts = [(40, 30), (70, 70), (70, 90)]
        want, (canvas, _) = commands.measure(pb, pts, 2.0, True, (20, 10, 200, 110), 3, 5, 4, 1)
        same("measure", ["measure", bar_p, "--mm-per-px", 2, "40,30", "70,70", "70,90", "--out", out,
                         "--box", 20, 10, 200, 110] + draw_opts, want, out, canvas)

        same("frame", ["frame", bar_p, "--right", "--dark", 0.55, "--overall", 0.595, "--grip", 100, 50,
                       "--butt", 41, "--reference", "refs/x.png", "--box", 0, 0, 230, 120],
             commands.frame(pb, "refs/x.png", 0.595, (100, 50), True, None, 41.0,
                            commands.dark_spec(0.55), (0, 0, 230, 120)))

        out = os.path.join(d, "level.png")
        canvas, want, _ = commands.level(tilt, line)
        same("level", ["level", tilt_p, "--line"] + list(line) + ["--out", out], want, out, canvas)

        out = os.path.join(d, "sheet.png")
        items = [{"name": bar_p, "rgba": pb, "length_mm": 119.0, "muzzle": None, "butt": None},
                 {"name": flip_p, "rgba": flip, "length_mm": 80.0, "muzzle": None, "butt": None,
                  "muzzle_left": True},
                 {"name": bar_p, "rgba": pb, "length_mm": 100.0, "muzzle": 159.0, "butt": 40.0}]
        canvas, want = commands.scale_sheet(items, 1.5, 40, 1)
        got = same("scale_sheet", ["scale-sheet", "--out", out, "--px-per-mm", 1.5, "--tick", 40,
                                   "--font", 1, bar_p + ":119", flip_p + ":80:left",
                                   bar_p + ":100:159:40"], want, out, canvas)
        rep.equal("scale_sheet.forms", [[b["muzzle_col"], b["butt_col"], b["ends"]]
                                        for b in got.get("bands", [])],
                  [[169.0, 40.0, "mask"], [89.0, 249.0, "mask"], [159.0, 40.0, "given"]])

        for tag, ref_mask, spec in (("dark", "dark:0.5", commands.dark_spec(0.5)),
                                    ("colour", "colour:26,26,26:10", commands.colour_spec((26, 26, 26), 10))):
            out = os.path.join(d, "overlay_%s.png" % tag)
            want, canvas = commands.overlay(big, ren, spec, commands.alpha_spec(0.4), 3, 0.5, 7, 960)
            got = same("overlay_" + tag, ["overlay", big_p, ren_p, "--ref-mask", ref_mask,
                                          "--render-mask", "alpha:0.4", "--shrink", 3, "--mm-per-px", 0.5,
                                          "--step", 7, "--source-width", 960, "--all", "--out", out],
                       want, out, canvas)
            with open(overlay_.json_path(out)) as f:
                written = json.load(f)
            rep.equal("overlay_%s.json" % tag, [got.get("json"), written.get("worst")],
                      [overlay_.json_path(out), plain(want).get("worst")])
        want, _ = commands.overlay(big, ren, commands.dark_spec(0.6), commands.alpha_spec(0.5), None, 0.5)
        same("overlay_defaults", ["overlay", big_p, ren_p, "--mm-per-px", 0.5, "--all", "--out",
                                  os.path.join(d, "overlay_defaults.png")], want)

        pairs = [("a", (100, 50), (32, 17)), ("b", (300, 120), (101, 40))]
        same("landmarks", ["landmarks", big_p, ren_p, "--pairs", "a:100,50:32,17", "b:300,120:101,40",
                           "--mm-per-px", 0.7, "--shrink", 3],
             commands.landmarks(big, ren, pairs, 0.7, 3))
        same("landmarks_source", ["landmarks", big_p, ren_p, "--pairs", "a:100,50:32,17", "b:300,120:101,40",
                                  "--mm-per-px", 0.7, "--shrink", 3, "--source-width", 960],
             commands.landmarks(big, ren, pairs, 0.7, 3, 960))

        hist = os.path.join(d, "hist")
        for name, shift in (("iter-00-a", 4), ("iter-01-b", 1)):
            os.makedirs(os.path.join(hist, name))
            r, _ = compared(bar(hole=SOLID), rendered(y=30 + shift), 0.5)
            overlay_.write_json(os.path.join(hist, name, "side.png"), r)
        same("history", ["history", hist], overlay_.history(hist))
        rc, got = run(["overlay", big_p, ren_p, "--ref-mask", "grey:3", "--out", os.path.join(d, "x.png")])
        rep.equal("bad_mask_rejected", [rc, got.get("ok")], [2, False])


@check
def landmarks(rep):
    pairs = [("near", (100, 50), (103, 54)), ("far", (200, 50), (230, 50))]
    r = overlay_.landmarks(pairs, 2.0)
    rep.equal("worst_first", [e["name"] for e in r["landmarks"]], ["far", "near"])
    near = r["landmarks"][1]
    rep.equal("near", [near["dx_mm"], near["dy_mm"], near["residual_mm"], near["close_enough"]],
              [6.0, 8.0, 10.0, True])
    rep.equal("far", [r["landmarks"][0]["residual_mm"], r["landmarks"][0]["close_enough"]], [60.0, False])
    rep.equal("all_close_enough", r["all_close_enough"], False)
    r = commands.landmarks(bar(w=480, h=240), bar(), [("k2", (100, 50), (50, 25))], 1.0)
    e = r["landmarks"][0]
    rep.equal("shrink_map", [r["shrink"], e["render_in_picture"]], [2, [100.5, 50.5]])
    rep.true("no_warning", "warnings" not in r, None)
    moved = overlay_.landmarks([("p", (100, 50), (107, 50))], 1.5)["landmarks"][0]
    base = overlay_.landmarks([("p", (100, 50), (100, 50))], 1.5)["landmarks"][0]
    rep.moved("residual_follows", base["residual_mm"], moved["residual_mm"], 10.5, 1e-9)
    r = commands.landmarks(bar(), bar(), [("off", (300, 50), (10, 10))], 1.0)
    rep.true("outside_warned", "warnings" in r, r.get("warnings"))


@check
def landmarks_source(rep):
    pairs = [("a", (101, 51), (50, 25)), ("b", (300, 130), (100, 50)), ("c", (470, 230), (20, 33))]
    for f, ren_w in ((2, 240), (3, 120)):
        source = bar(w=240 * f, h=120 * f)
        ren = bar(w=ren_w, h=ren_w // 2)
        full = commands.landmarks(source, ren, pairs, 0.5)
        small = commands.landmarks(overlay_.shrink(source, f), ren, pairs, 0.5, source_width=240 * f)
        plain = commands.landmarks(overlay_.shrink(source, f), ren, pairs, 0.5)
        tag = "x%d" % f
        res = [[e["name"], e["residual_mm"], e["render_in_picture"]] for e in full["landmarks"]]
        rep.equal(tag + ".same_residuals",
                  [[e["name"], e["residual_mm"], e["render_in_picture"]] for e in small["landmarks"]], res)
        rep.equal(tag + ".close_enough", small["all_close_enough"], full["all_close_enough"])
        rep.equal(tag + ".factor", [small["shrink"], small["source_per_reference_px"], small["source_width"]],
                  [240 // ren_w, float(f), 240 * f])
        rep.true(tag + ".no_warning", "warnings" not in small, small.get("warnings"))
        rep.true(tag + ".differs_without", [e["residual_mm"] for e in plain["landmarks"]]
                 != [e["residual_mm"] for e in full["landmarks"]], None)
    e = {x["name"]: x for x in small["landmarks"]}["a"]
    rep.equal("x3.mapping", e["render_in_picture"], [50 * 6 + 2.5, 25 * 6 + 2.5])


@check
def history(rep):
    with tempfile.TemporaryDirectory() as d:
        for name, shift in (("iter-00-a", 5), ("iter-02-b", 2), ("iter-10-c", 0)):
            os.makedirs(os.path.join(d, name))
            r, _ = compared(bar(hole=SOLID), rendered(y=30 + shift), 0.5)
            overlay_.write_json(os.path.join(d, name, "x.png"), r)
        for name, shift in (("iter-00-a", 3), ("iter-10-c", 1)):
            r, _ = compared(bar(hole=SOLID), rendered(y=30 + shift), 0.5)
            path = overlay_.write_json(os.path.join(d, name, "y.png"), r)
        rep.equal("json_named_after_png", os.path.basename(path), "y.json")
        with open(os.path.join(d, "iter-02-b", "measurements.json"), "w") as f:
            f.write('{"silhouette": {"iou": 0.5}}')
        os.makedirs(os.path.join(d, "other"))
        overlay_.write_json(os.path.join(d, "other", "x.png"), {"iou": 0.1, "render_only": 0})
        h = overlay_.history(d)
        rep.equal("order", h["passes"], ["iter-00-a", "iter-02-b", "iter-10-c"])
        rep.equal("views", [v["view"] for v in h["views"]], ["x", "y"])
        x, y = h["views"]
        rep.equal("x_order", [p["pass"] for p in x["passes"]], ["iter-00-a", "iter-02-b", "iter-10-c"])
        rep.equal("ious", [p["iou"] for p in x["passes"]],
                  [round(25 / 35.0, 4), round(28 / 32.0, 4), 1.0])
        rep.equal("worst", [p["worst"]["worst_mm"] for p in x["passes"]], [2.5, 1.0, 0.0])
        rep.equal("rising", [x["rising"], x["never_fell"], x["best"]], [True, True, "iter-10-c"])
        rep.near("change", x["passes"][1]["change"], round(28 / 32.0, 4) - round(25 / 35.0, 4), 1e-4)
        rep.equal("y_order", [p["pass"] for p in y["passes"]], ["iter-00-a", "iter-10-c"])
        rep.equal("y_ious", [p["iou"] for p in y["passes"]], [round(27 / 33.0, 4), round(29 / 31.0, 4)])
        rep.equal("y_worst", [p["worst"]["worst_mm"] for p in y["passes"]], [1.5, 0.5])
        os.makedirs(os.path.join(d, "iter-11-d"))
        r, _ = compared(bar(hole=SOLID), rendered(y=33), 0.5)
        overlay_.write_json(os.path.join(d, "iter-11-d", "x.png"), r)
        x, y = overlay_.history(d)["views"]
        rep.equal("falling", [x["passes"][-1]["pass"], x["rising"], x["never_fell"]],
                  ["iter-11-d", False, False])
        rep.equal("other_view_kept", [y["passes"][-1]["pass"], y["rising"]], ["iter-10-c", True])


def run(names=None):
    items = []
    for fn in CHECKS:
        if names and fn.__name__ not in names:
            continue
        rep = Report(fn.__name__)
        try:
            fn(rep)
        except Exception as e:
            rep.add("exception", False, "%s: %s" % (type(e).__name__, e), None)
        items.extend(rep.items)
    failed = [i for i in items if not i["ok"]]
    return {"ok": not failed and bool(items), "passed": len(items) - len(failed),
            "failed": len(failed), "groups": [fn.__name__ for fn in CHECKS],
            "failures": failed, "checks": items}
