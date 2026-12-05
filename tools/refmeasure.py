import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))

from refmeasure import commands, image, overlay, selfcheck

PREFIX = "REFMEASURE_JSON "

DESCRIPTION = (
    "Measure reference pictures. Run with Blender's Python: "
    "blender -b --factory-startup --python tools/refmeasure.py -- COMMAND ... "
    "Every command prints exactly one line to stdout starting with '%s' followed by "
    "compact JSON; read that line and ignore Blender's own output, for example "
    "| grep '^%s' | cut -c%d- | python3 -m json.tool. "
    "The JSON has 'ok'; the exit status is non-zero when 'ok' is false. "
    "Coordinates are source pixels, column from the left and row from the top, "
    "both from 0; a box is x0 y0 x1 y1 with x1 and y1 exclusive."
) % (PREFIX.strip(), PREFIX, len(PREFIX) + 1)


def emit(payload):
    sys.stdout.write(PREFIX + json.dumps(payload, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def add_box(p):
    p.add_argument("--box", nargs=4, type=int, metavar=("X0", "Y0", "X1", "Y1"),
                   help="limit to this region of the picture (default the whole picture)")


def add_mask(p, colour_only=False, required=True):
    if colour_only:
        p.add_argument("--colour", nargs=3, type=int, metavar=("R", "G", "B"), required=True,
                       help="colour to match, 0 to 255 per channel")
    else:
        g = p.add_mutually_exclusive_group(required=required)
        g.add_argument("--dark", type=float, metavar="T",
                       help="object is darker than T: mean of R, G, B (0 to 1) below T, "
                            "after compositing any transparency on white")
        g.add_argument("--alpha", type=float, nargs="?", const=0.5, metavar="T",
                       help="object is where alpha is above T (default 0.5)")
        g.add_argument("--colour", nargs=3, type=int, metavar=("R", "G", "B"),
                       help="object is this colour, 0 to 255 per channel, within --tol")
    p.add_argument("--tol", type=float, default=30, metavar="T",
                   help="colour tolerance: largest difference allowed in any channel, "
                        "0 to 255 (default 30)")


def add_drawing(p, zoom):
    p.add_argument("--zoom", type=int, default=zoom, help="enlargement (default %d)" % zoom)
    p.add_argument("--minor", type=int, default=10,
                   help="grid line every MINOR source pixels (default 10)")
    p.add_argument("--every", type=int, default=5,
                   help="every EVERY-th grid line is major, red and numbered (default 5)")
    p.add_argument("--font", type=int, default=2, help="digit size, pixels per dot (default 2)")


def spec_from(a):
    if getattr(a, "dark", None) is not None:
        return commands.dark_spec(a.dark)
    if getattr(a, "alpha", None) is not None:
        return commands.alpha_spec(a.alpha)
    return commands.colour_spec(a.colour, a.tol)


def has_mask(a):
    return any(getattr(a, k, None) is not None for k in ("dark", "alpha", "colour"))


def point_arg(text):
    try:
        c, r = text.split(",")
        return (float(c), float(r))
    except ValueError:
        raise argparse.ArgumentTypeError("a point is COL,ROW, for example 120,45.5; got %r" % text)


def sheet_item(text):
    parts = text.split(":")
    try:
        if len(parts) >= 3 and parts[-1] == "left":
            return ":".join(parts[:-2]), float(parts[-2]), None, None, True
        if len(parts) >= 4:
            try:
                length, muzzle, butt = (float(v) for v in parts[-3:])
                return ":".join(parts[:-3]), length, muzzle, butt, False
            except ValueError:
                pass
        if len(parts) >= 2:
            return ":".join(parts[:-1]), float(parts[-1]), None, None, False
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected IMAGE:LENGTH_MM, IMAGE:LENGTH_MM:left or "
                                     "IMAGE:LENGTH_MM:MUZZLE_COL:BUTT_COL, got %r" % text)


def drawing_meta(meta):
    return {"out_size": meta["size"], "origin": meta["origin"], "zoom": meta["zoom"],
            "minor": meta["minor"], "major": meta["major"],
            "to_source": "col = %d + (x - %d) / %d, row = %d + (y - %d) / %d" % (
                meta["box"][0], meta["origin"][0], meta["zoom"],
                meta["box"][1], meta["origin"][1], meta["zoom"])}


def cmd_grid(a):
    rgba = image.load(a.image)
    canvas, meta = commands.grid(rgba, a.box, a.zoom, a.minor, a.every, a.font)
    out = image.save(a.out, canvas)
    r = {"image": a.image, "size": [rgba.shape[1], rgba.shape[0]], "box": meta["box"], "out": out}
    r.update(drawing_meta(meta))
    return r


def cmd_profile(a):
    rgba = image.load(a.image)
    report, m = commands.profile(rgba, spec_from(a), a.box, a.step)
    r = {"image": a.image}
    r.update(report)
    if a.out:
        overlays = commands.outline_overlays(m, report["bounds"])
        canvas, meta = commands.grid(rgba, a.box, a.zoom, a.minor, a.every, a.font, overlays)
        r["out"] = image.save(a.out, canvas)
        r.update(drawing_meta(meta))
    return r


def cmd_colour_edges(a):
    rgba = image.load(a.image)
    report, _ = commands.colour_edges(rgba, spec_from(a), a.box)
    r = {"image": a.image}
    r.update(report)
    return r


def cmd_scale(a):
    rgba = image.load(a.image)
    checks = [(tuple(c[0:2]), tuple(c[2:4]), c[4]) for c in (a.check or [])]
    r = {"image": a.image}
    r.update(commands.scale(commands.size_of(rgba), tuple(a.a), tuple(a.b), a.length, checks))
    return r


def cmd_measure(a):
    rgba = image.load(a.image)
    report, drawn = commands.measure(rgba, a.points, a.mm_per_px, bool(a.out), a.box, a.zoom,
                                     a.minor, a.every, a.font)
    r = {"image": a.image}
    r.update(report)
    if drawn:
        canvas, meta = drawn
        r["out"] = image.save(a.out, canvas)
        r.update(drawing_meta(meta))
    return r


def cmd_frame(a):
    rgba = image.load(a.image)
    spec = spec_from(a) if has_mask(a) else None
    r = {"image": a.image}
    r.update(commands.frame(rgba, a.reference or a.image, a.overall, a.grip, a.right,
                            a.muzzle, a.butt, spec, a.box))
    return r


def cmd_level(a):
    rgba = image.load(a.image)
    out, report, _ = commands.level(rgba, a.line)
    r = {"image": a.image}
    r.update(report)
    r["out"] = image.save(a.out, out)
    return r


def cmd_scale_sheet(a):
    items = []
    for path, length, muzzle, butt, left in a.items:
        items.append({"name": path, "rgba": image.load(path), "length_mm": length,
                      "muzzle": muzzle, "butt": butt, "muzzle_left": left})
    canvas, meta = commands.scale_sheet(items, a.px_per_mm, a.tick, a.font)
    r = {"out": image.save(a.out, canvas)}
    r.update(meta)
    return r


def mask_arg(text):
    kind, _, rest = text.partition(":")
    try:
        if kind == "alpha":
            return commands.alpha_spec(float(rest) if rest else 0.5)
        if kind == "dark":
            return commands.dark_spec(float(rest) if rest else 0.6)
        if kind == "colour":
            rgb, t = rest.split(":")
            r, g, b = (int(v) for v in rgb.split(","))
            return commands.colour_spec((r, g, b), float(t))
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected dark:T, alpha:T or colour:R,G,B:T (dark and alpha "
                                     "alone mean 0.6 and 0.5); got %r" % text)


def pair_arg(text):
    try:
        name, p, q = text.rsplit(":", 2)
        return name, point_arg(p), point_arg(q)
    except (ValueError, argparse.ArgumentTypeError):
        raise argparse.ArgumentTypeError("a pair is NAME:COL,ROW:COL,ROW (picture then render); "
                                         "got %r" % text)


def cmd_overlay(a):
    ref, ren = image.load(a.reference), image.load(a.render)
    report, canvas = commands.overlay(ref, ren, a.ref_mask, a.render_mask, a.shrink, a.mm_per_px,
                                      a.step, a.source_width)
    r = {"reference": a.reference, "render": a.render, "out": image.save(a.out, canvas)}
    r.update(report)
    r["json"] = overlay.write_json(a.out, r)
    if not a.all:
        r.pop("stations", None)
    return r


def cmd_landmarks(a):
    ref, ren = image.load(a.reference), image.load(a.render)
    r = {"reference": a.reference, "render": a.render}
    r.update(commands.landmarks(ref, ren, a.pairs, a.mm_per_px, a.shrink, a.source_width))
    return r


def cmd_history(a):
    return overlay.history(a.dir)


def cmd_selfcheck(a):
    result = selfcheck.run(a.only)
    if not a.all:
        result["checks"] = [{"name": i["name"], "ok": i["ok"]} for i in result["checks"]]
    return result


def parser():
    p = argparse.ArgumentParser(prog="refmeasure", description=DESCRIPTION)
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("grid", help="enlarged crop with numbered gridlines",
                       description="Enlarged crop with gridlines every --minor source pixels; "
                                   "major lines are red and numbered in source pixels. A line "
                                   "sits on the left (or top) edge of the pixel it is numbered with.")
    s.add_argument("image")
    add_box(s)
    add_drawing(s, 4)
    s.add_argument("--out", required=True, help="PNG to write")
    s.set_defaults(run=cmd_grid)

    s = sub.add_parser("profile", help="extents of the object, per column and per row",
                       description="First and last column and top and bottom row of the masked "
                                   "object; at every column that is a multiple of --step, the top "
                                   "and bottom rows and the runs between (a gap between runs is an "
                                   "opening, not the outline); at every row that is a multiple of "
                                   "--step, the left and right columns.")
    s.add_argument("image")
    add_mask(s)
    add_box(s)
    s.add_argument("--step", type=int, default=10, help="station spacing in pixels (default 10)")
    s.add_argument("--out", help="PNG to write: the picture with the mask outline in red, its "
                                 "bounds in green and a numbered grid")
    add_drawing(s, 2)
    s.set_defaults(run=cmd_profile)

    s = sub.add_parser("colour-edges", help="per row, the first and last pixel of a colour",
                       description="For every row with a match, the first and last pixel within "
                                   "--tol of --colour.")
    s.add_argument("image")
    add_mask(s, colour_only=True)
    add_box(s)
    s.set_defaults(run=cmd_colour_edges)

    s = sub.add_parser("scale", help="mm per pixel from two landmarks, with checks",
                       description="Millimetres per pixel from two landmarks --length MM apart. "
                                   "Each --check pair is measured at that scale and its residual "
                                   "(measured minus given) is flagged against the close-enough "
                                   "margin, the larger of 25 mm and 5% of the check's length.")
    s.add_argument("image")
    s.add_argument("--a", nargs=2, type=float, required=True, metavar=("COL", "ROW"))
    s.add_argument("--b", nargs=2, type=float, required=True, metavar=("COL", "ROW"))
    s.add_argument("--length", type=float, required=True, metavar="MM",
                   help="real distance between --a and --b in mm")
    s.add_argument("--check", nargs=5, type=float, action="append",
                   metavar=("COL", "ROW", "COL", "ROW", "MM"),
                   help="another pair of landmarks and their real distance in mm; repeat")
    s.set_defaults(run=cmd_scale)

    s = sub.add_parser("measure", help="distances between points, drawn",
                       description="Distance from each point to the next, in pixels and mm. "
                                   "A point is COL,ROW in source pixels (decimals allowed). With "
                                   "--out, the segments are drawn in magenta on a numbered grid "
                                   "of the picture, each labelled with its length in mm.")
    s.add_argument("image")
    s.add_argument("--mm-per-px", type=float, required=True, metavar="S")
    s.add_argument("points", nargs="+", type=point_arg, metavar="COL,ROW")
    s.add_argument("--out", help="PNG to write")
    add_box(s)
    add_drawing(s, 2)
    s.set_defaults(run=cmd_measure)

    s = sub.add_parser("frame", help="the Frame(...) or RightFrame(...) line for a gun's frame.py",
                       description="Prints the constructor line for lib/weapon_kit/frame.py's "
                                   "Frame (muzzle to the left) or, with --right, RightFrame (muzzle "
                                   "to the right), with the picture's width and height read from "
                                   "it, and the mm per pixel it implies (--overall over the muzzle "
                                   "to butt columns). Without --muzzle or --butt, they are the "
                                   "masked object's first and last columns.")
    s.add_argument("image")
    s.add_argument("--muzzle", type=float, metavar="COL", help="muzzle column")
    s.add_argument("--butt", type=float, metavar="COL", help="butt column")
    s.add_argument("--overall", type=float, required=True, metavar="M",
                   help="published overall length in metres")
    s.add_argument("--grip", nargs=2, type=float, required=True, metavar=("COL", "ROW"),
                   help="the frame's origin in the picture")
    s.add_argument("--right", action="store_true",
                   help="the muzzle points right (RightFrame); default left (Frame)")
    s.add_argument("--reference", metavar="PATH",
                   help="text for the reference argument (default IMAGE as given)")
    add_mask(s, required=False)
    add_box(s)
    s.set_defaults(run=cmd_frame)

    s = sub.add_parser("level", help="rotate so that a given edge is level",
                       description="Rotates the picture (bilinear) so that the line from C0,R0 "
                                   "to C1,R1 is horizontal, by the smaller turn. The output is "
                                   "enlarged to hold the whole picture; new corners are white "
                                   "and transparent. angle_deg is the line's angle below "
                                   "horizontal; points gives where the two ends land.")
    s.add_argument("image")
    s.add_argument("--line", nargs=4, type=float, required=True, metavar=("C0", "R0", "C1", "R1"))
    s.add_argument("--out", required=True, help="PNG to write")
    s.set_defaults(run=cmd_level)

    s = sub.add_parser("scale-sheet", help="several pictures at one mm scale, aligned at the muzzle",
                       description="Stacks pictures at --px-per-mm, each scaled so its muzzle to "
                                   "butt columns span its LENGTH_MM, muzzles on one column and "
                                   "pointing right (a picture with the muzzle on the left is "
                                   "mirrored), with ticks every --tick mm from the muzzle, "
                                   "labelled in mm. Bands are numbered from 1 in the order given. "
                                   "IMAGE:LENGTH_MM takes the muzzle and butt from the first and "
                                   "last columns of the dark 0.6 mask, muzzle on the right; "
                                   "IMAGE:LENGTH_MM:left the same with the muzzle on the left; "
                                   "IMAGE:LENGTH_MM:MUZZLE_COL:BUTT_COL gives the columns (find "
                                   "them with frame or profile when the mask catches more than "
                                   "the gun).")
    s.add_argument("items", nargs="+", type=sheet_item,
                   metavar="IMAGE:LENGTH_MM[:left|:MUZZLE_COL:BUTT_COL]")
    s.add_argument("--out", required=True, help="PNG to write")
    s.add_argument("--px-per-mm", type=float, default=2.0, help="output scale (default 2)")
    s.add_argument("--tick", type=int, default=50, help="tick spacing in mm (default 50)")
    s.add_argument("--font", type=int, default=2, help="digit size, pixels per dot (default 2)")
    s.set_defaults(run=cmd_scale_sheet)

    s = sub.add_parser("overlay", help="IoU and outline differences between a picture and a render",
                       description="Compares a reference picture with a render as a build's "
                                   "--review does (Review.compare): the picture is shrunk by "
                                   "--shrink (mean of K x K blocks, edges that do not fill a block "
                                   "dropped), both are cut to their common size from the top left, "
                                   "and the masks give the IoU and the picture-only and "
                                   "render-only pixel counts. The PNG has three panels, top to "
                                   "bottom: picture, render on white, and the overlap (grey "
                                   "both, blue picture only, red render only). With --mm-per-px, "
                                   "at every --step columns of the overlay the top and bottom "
                                   "rows of each mask; top_mm and bottom_mm are their difference "
                                   "(render minus picture: positive means the render's edge is "
                                   "lower), for reading. top_off_mm and bottom_off_mm are how far "
                                   "the outlines are apart there: the larger of the distance from "
                                   "the render's edge point to the nearest picture edge and from "
                                   "the picture's to the nearest render edge, positive when the "
                                   "render is proud (its point outside the picture's mask), so a "
                                   "steep edge a pixel to the side counts a pixel, not its height. "
                                   "worst_mm is the larger of the two; the ten worst stations come "
                                   "first. A station where only one mask has pixels is measured "
                                   "the same way (its whole height only when the other mask is "
                                   "empty); a length error reads best from ends. Rows and col are "
                                   "overlay pixels; picture_col is the column in the source "
                                   "picture, the pixels of the gun's frame.py: col times --shrink, "
                                   "times --source-width over the reference's width when the "
                                   "reference is a resized copy. picture_row gives the picture's "
                                   "and the render's top and bottom rows scaled the same way, so "
                                   "they are source rows too (the top-left source pixel of each "
                                   "overlay pixel). The JSON is also written beside "
                                   "the PNG with the PNG's name and .json, for history.")
    s.add_argument("reference")
    s.add_argument("render")
    s.add_argument("--ref-mask", type=mask_arg, default=commands.dark_spec(0.6),
                   metavar="dark:T|alpha:T|colour:R,G,B:T",
                   help="mask of the picture (default dark:0.6, as Review.compare): mean RGB below "
                        "T, alpha above T, or within T of a colour (0 to 255 per channel)")
    s.add_argument("--render-mask", type=mask_arg, default=commands.alpha_spec(0.5),
                   metavar="dark:T|alpha:T|colour:R,G,B:T",
                   help="mask of the render (default alpha:0.5), in the same form as --ref-mask")
    s.add_argument("--source-width", type=int, metavar="W",
                   help="when REFERENCE is a resized copy, the width of the source picture it was "
                        "made from (the width in the gun's frame.py line); picture_col and the mm "
                        "are then in source pixels. Default: REFERENCE is the source")
    s.add_argument("--shrink", type=int, metavar="K",
                   help="shrink the picture by K first (default: its width over the render's, "
                        "rounded; Review.compare uses 1 / its scale, rounded)")
    s.add_argument("--mm-per-px", type=float, metavar="S",
                   help="mm per pixel of the source picture (as in its frame.py)")
    s.add_argument("--step", type=int, default=10,
                   help="station spacing in overlay pixels (default 10)")
    s.add_argument("--out", required=True, help="PNG to write; NAME.json goes beside it")
    s.add_argument("--all", action="store_true",
                   help="print every station, not only the ten worst (overlay.json has them all)")
    s.set_defaults(run=cmd_overlay)

    s = sub.add_parser("landmarks", help="residuals of named landmarks between picture and render",
                       description="Each --pairs entry is NAME:COL,ROW:COL,ROW, the landmark in "
                                   "the source picture (the pixels of the gun's frame.py) and then "
                                   "in the render (its own pixels). A render point is taken into "
                                   "the source picture as COL * K + (K - 1) / 2, the centre of the "
                                   "pixels it covers, with K = --shrink times --source-width over "
                                   "the reference's width (K = --shrink without --source-width, "
                                   "when REFERENCE is the source). The residual is the distance in "
                                   "mm, flagged against the close-enough margin for a position "
                                   "(25 mm); worst first.")
    s.add_argument("reference")
    s.add_argument("render")
    s.add_argument("--pairs", nargs="+", type=pair_arg, required=True,
                   metavar="NAME:COL,ROW:COL,ROW")
    s.add_argument("--mm-per-px", type=float, required=True, metavar="S",
                   help="mm per pixel of the picture at full size")
    s.add_argument("--shrink", type=int, metavar="K",
                   help="render pixels per picture pixel, inverted (default: picture width over "
                        "render width, rounded)")
    s.add_argument("--source-width", type=int, metavar="W",
                   help="when REFERENCE is a resized copy, the width of the source picture it was "
                        "made from (the width in the gun's frame.py line); the picture points and "
                        "--mm-per-px are then the source's, render points stay render pixels. "
                        "Default: REFERENCE is the source")
    s.set_defaults(run=cmd_landmarks)

    s = sub.add_parser("history", help="IoU and worst station of every pass under a folder",
                       description="Reads every overlay JSON in DIR/iter-*/ (one per compared "
                                   "view, named after its PNG) and prints, per view and in pass "
                                   "order, each pass's IoU, its change from the pass before and "
                                   "its worst station; rising is true when the view's latest pass "
                                   "beat the one before it, never_fell when no pass lost IoU.")
    s.add_argument("dir")
    s.set_defaults(run=cmd_history)

    s = sub.add_parser("selfcheck", help="measure synthetic objects of known size and position",
                       description="Draws synthetic objects, checks every command measures them "
                                   "and follows them when they move or grow; exit status 1 on "
                                   "any failure.")
    s.add_argument("--only", nargs="+", metavar="GROUP", help="run only these check groups")
    s.add_argument("--all", action="store_true", help="include got and want for passing checks")
    s.set_defaults(run=cmd_selfcheck)
    return p


def main(argv):
    p = parser()
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        if e.code:
            emit({"ok": False, "error": "bad arguments, see the usage above"})
        return e.code or 0
    try:
        result = a.run(a)
    except Exception as e:
        emit({"command": a.command, "ok": False, "error": "%s: %s" % (type(e).__name__, e)})
        return 1
    payload = {"command": a.command, "ok": result.pop("ok", True)}
    payload.update(result)
    emit(payload)
    return 0 if payload["ok"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
