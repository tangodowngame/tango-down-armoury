---
name: reference-measuring
description: "Measure a weapon's reference photographs and check a build's outline against them with tools/refmeasure.py: scale from published lengths, picture columns and rows for a gun's frame.py, the --review overlay, its IoU and where the outline is wrong. Use when measuring a reference photo, putting numbers into frame.py, reading a review overlay or an IoU, or chasing an outline mismatch between a render and its picture."
---

# Reference measuring

A gun's side picture becomes numbers in its `frame.py`: picture columns and rows, turned
into metres by `lib/weapon_kit/frame.py` (`Frame`, or `RightFrame` for a muzzle pointing
right). A build run with `--review DIR` compares its side render with that picture
(`Review.compare` in `lib/weapon_kit/review.py`). Both use `lib/refmeasure/`, and
`tools/refmeasure.py` gives the same measurements on the command line, so a build's numbers
and yours agree. `weapon-research` supplies the pictures and published figures;
`weapon-authoring` builds the gun.

## The method

1. **Choose and level.** References from at least three views. Measure flat, long-lens or
   museum shots: perspective scales the near side. Level a side photo first (`level`).
2. **Scale.** `frame` from the published overall length, then `scale --check` at two or
   three more landmarks before trusting any width. Report each residual.
3. **Read.** `grid` and `profile` on each region, `colour-edges` for a part of its own
   colour. Numbers go into `frame.py` as picture columns and rows, never as guessed
   millimetres.
4. **Compare.** Build with `--review out/<gun>/iter-NN-<part>/`, then `overlay` and
   `landmarks` on the side render. Read the overlay image as well as the numbers, send it to
   the studio item, then delete the pictures; the JSON stays for `history`.
5. **Fix** the worst station first, one change per pass; `history` shows whether the passes
   converge.
6. **Say what the picture cannot settle** (depths, widths seen only from the front) in the
   gun's `inferred.py`, with source and confidence, and in the report.

## Commands

Run with Blender's Python, which has numpy (the system `python3` has neither numpy nor
Pillow). Every command prints exactly one stdout line `REFMEASURE_JSON {...}`; read that and
ignore Blender's own output:

```bash
R="blender -b --factory-startup --python tools/refmeasure.py --"
$R profile PIC.jpg --dark 0.6 2>&1 | grep '^REFMEASURE_JSON ' | cut -c17- | python3 -m json.tool
```

The JSON has `ok`; the exit status is 1 when it is false (the JSON then has `error`) and 2
on bad arguments. Coordinates are source pixels, column from the left and row from the top,
from 0; a box is `X0 Y0 X1 Y1` with X1 and Y1 exclusive. The object is found by a mask:
`--dark T` (mean RGB below T; 0.6 suits a photo on white), `--alpha [T]` or
`--colour R G B --tol T`; `overlay` writes the same as `dark:T`, `alpha:T` or
`colour:R,G,B:T`. `$R COMMAND -h` documents every option. Open any PNG it writes with the
read tool.

- `grid PIC --box X0 Y0 X1 Y1 --zoom 4 --minor 10 --out PNG`: enlarged crop, major lines numbered in source pixels; the callipers you read by eye.
- `profile PIC --dark 0.6 [--box ...] --step 50 [--out PNG]`: first and last column, top and bottom row; at every 50th column its runs (a trigger guard's opening is a gap), at every 50th row its left and right.
- `colour-edges PIC --colour R G B --tol 30 [--box ...]`: per row, the first and last pixel of that colour.
- `scale PIC --a C R --b C R --length MM --check C R C R MM ...`: mm per px, and each check's residual against the close-enough margin.
- `measure PIC --mm-per-px S C,R C,R ... [--out PNG]`: distances from each point to the next, drawn on a numbered grid.
- `frame PIC --overall M --grip C R [--right] [--dark 0.6] [--muzzle C] [--butt C]`: the `Frame(...)` or `RightFrame(...)` line for `frame.py`; ends not given come from the mask.
- `level PIC --line C0 R0 C1 R1 --out PNG`: turns the picture so that edge is level; prints the angle and where the two points land.
- `scale-sheet --out PNG ITEM ...`: several sources at one mm scale, muzzles aligned, ticks every 50 mm, to compare their scales by eye. An item is `PIC:LENGTH_MM` (ends from the dark 0.6 mask, muzzle on the right), `PIC:LENGTH_MM:left` (muzzle on the left) or `PIC:LENGTH_MM:MUZZLE_COL:BUTT_COL` when the mask catches more than the gun.
- `overlay REFERENCE RENDER --mm-per-px S --out PNG [--ref-mask dark:0.6] [--render-mask alpha:0.5] [--source-width W]`: what `Review.compare` does (IoU, picture-only and render-only pixels, three panels), plus the outline offset every 10 overlay columns, ten worst first. The JSON also goes beside the PNG, named after it.
- `landmarks REFERENCE RENDER --pairs NAME:C,R:C,R ... --mm-per-px S [--source-width W]`: named landmarks' residuals in mm, source picture point then render point, worst first; `--source-width` as for `overlay`.
- `history out/<gun>`: every overlay JSON in `iter-*/`, per view and in pass order: IoU, its change and the worst station.
- `selfcheck`: measures synthetic objects of known size, through the library and through this command line; run it after any change to `lib/refmeasure/` or `tools/refmeasure.py`.

Reading `overlay`: the picture is shrunk by `shrink` (2 for the Uzi); `col` and the rows are
overlay pixels. **`picture_col` is the source picture's column, the one `frame.py` uses**:
`col` times `shrink`, and for a resized REFERENCE also times `--source-width` (the width in
the `frame.py` line) over its width, so the mm stay right. `picture_row` gives the
picture's and the render's top and bottom rows scaled the same way, in source rows too.
`top_off_mm` and `bottom_off_mm` are how far the outlines are apart (render edge point to
the nearest picture edge or the reverse, whichever is larger; positive when the render is
proud), so a steep edge a pixel to the side counts a pixel. `worst_mm`, the larger, ranks
`worst`. `top_mm` and `bottom_mm` are plain row differences (render minus picture). A
station with one mask (`only`) is measured the same way; a length reads from `ends`.

## A worked pass: the Uzi

Picture `refs/uzi/images/imfdb-01-Uzi.jpg` (750 x 413, muzzle right), overall 470 mm with
the stock folded, grip point 248, 142.

```text
$R frame refs/uzi/images/imfdb-01-Uzi.jpg --right --dark 0.6 --overall 0.470 --grip 248 142
"bounds": {"first_col": 9, "last_col": 741, "top_row": 4, "bottom_row": 408},
"muzzle_col": 741.0, "butt_col": 9.0, "mm_per_px": 0.6420765027322405,
"line": "RightFrame(\"refs/uzi/images/imfdb-01-Uzi.jpg\", 750, 413, 741.0, 9.0, 0.47, 248.0, 142.0)"
```

`frame.py` has 741 and 8: it took the outer anti-aliased pixel, the mask the first dark
one. A pixel is 0.64 mm.

```text
$R scale refs/uzi/images/imfdb-01-Uzi.jpg --a 741 145 --b 9 145 --length 470 \
   --check 741 89 335 89 260 --check 58 60 599 60 347.5 --check 265 320 316 320 33.3
"mm_per_px": 0.6420765027322405, "all_close_enough": true, "checks": [
 {"a": [741.0, 89.0], "b": [335.0, 89.0], "length_mm": 260.0, "measured_mm": 260.68, "residual_mm": 0.68, ...},
 {"a": [58.0, 60.0], "b": [599.0, 60.0], "length_mm": 347.5, "measured_mm": 347.36, "residual_mm": -0.14, ...},
 {"a": [265.0, 320.0], "b": [316.0, 320.0], "length_mm": 33.3, "measured_mm": 32.75, "residual_mm": -0.55, ...}]
```

The first is the published barrel (muzzle to the port's front); the other two are
`frame.py`'s receiver and magazine, which confirm the columns read, not the scale.

```text
$R scale-sheet --out out/uzi/sheet.png refs/uzi/images/imfdb-01-Uzi.jpg:470 refs/uzi/images/imfdb-02-Uzi-1.jpg:640
"bands": [{"index": 1, "length_mm": 470.0, "muzzle_col": 741.0, "butt_col": 9.0, "ends": "mask", ...},
          {"index": 2, "length_mm": 640.0, "muzzle_col": 1585.0, "butt_col": 16.0, "ends": "mask", ...}]
blender -b --factory-startup --python weapons/smgs/imi_uzi/build.py -- --out /tmp/uzi.blend --review out/uzi/iter-02-stations/
"silhouette": {"iou": 0.9272, "picture_only": 727, "render_only": 996}
```

The build writes `right.png`, `right_vs_imfdb01.png` and `.json` (no `--bake`: it rewrites
the tracked `textures/`). The command line, outside `history`'s reach:

```text
$R overlay refs/uzi/images/imfdb-01-Uzi.jpg out/uzi/iter-01-refactor/right.png \
   --mm-per-px 0.641200545702592 --out out/uzi/iter-01-refactor/cli/overlay.png
"iou": 0.9272, "picture_only": 727, "render_only": 996, "shrink": 2,
"ends": {"first_col_mm": 0.0, "last_col_mm": -1.28, "top_row_mm": 0.0, "bottom_row_mm": 0.0},
"worst": [
 {"col": 120, "picture_col": 240, "picture": [20, 136], "render": [19, 142], "picture_row": {"picture": [40, 272], "render": [38, 284]}, "top_mm": -1.28, "bottom_mm": 7.69, "top_off_mm": 1.28, "bottom_off_mm": 5.44, "worst_mm": 5.44},
 {"col": 20, "picture_col": 40, "picture": [35, 120], "render": [34, 138], "picture_row": {"picture": [70, 240], "render": [68, 276]}, "top_mm": -1.28, "bottom_mm": 23.08, "top_off_mm": 1.28, "bottom_off_mm": 3.85, "worst_mm": 3.85},
 {"col": 10, "picture_col": 20, "picture": [61, 141], "render": [54, 142], "picture_row": {"picture": [122, 282], "render": [108, 284]}, "top_mm": -8.98, "bottom_mm": 1.28, "top_off_mm": 3.63, "bottom_off_mm": 1.28, "worst_mm": 3.63},
 {"col": 300, "picture_col": 600, "picture": [30, 56], "render": [22, 57], "picture_row": {"picture": [60, 112], "render": [44, 114]}, "top_mm": -10.26, "bottom_mm": 1.28, "top_off_mm": 2.87, "bottom_off_mm": 1.28, "worst_mm": 2.87},
 {"col": 320, "picture_col": 640, ..., "worst_mm": 2.87}, {"col": 30, "picture_col": 60, ..., "worst_mm": 2.56}, ...]
```

The PNG is the build's, byte for byte: grey, with rims of colour one to three pixels wide.
Enlarged with `grid`, each worst station is a real corner or step a few pixels out:

- Picture column 240, bottom 5.4 mm: the grip's lower front corner, square in the render,
  rounded in the picture (a red wedge 3 to 4 pixels across).
- 40, bottom 3.9 mm: the butt plate's lower front corner, about 3 pixels red. Its row
  difference is 23 mm only because the station sits on a near-vertical edge.
- 20, top 3.6 mm: the folded stock's strut stands 3 pixels proud.
- 600 and 640, top 2.9 mm: the step in front of the front sight's ears sits 3 pixels
  further back in the render, and the render's top there stands higher.
- The muzzle is 1.3 mm short (`ends.last_col_mm`) and the barrel a pixel high.

`history out/uzi` then gives, per view, each pass's IoU and worst station:

```text
"passes": ["iter-00-baseline", "iter-01-refactor", "iter-02-stations"],
"views": [{"view": "right_vs_imfdb01", "passes": [
  {"pass": "iter-00-baseline", "iou": 0.9272, "worst": {"col": 120, "picture_col": 240, "worst_mm": 5.44, ...}},
  {"pass": "iter-01-refactor", "iou": 0.9272, "worst": {...}, "change": 0.0}, {"pass": "iter-02-stations", ...}],
  "rising": false, "never_fell": true, "best": "iter-00-baseline"}]
```

## Lessons

- **IoU says how much, not where.** A blockout traced from one photograph put the M4's
  takedown pin 21 mm out and scored well because it traced the photo's blur and shadow
  (IoU 0.80, against 0.74 for the far better CC0 geometry). Read the worst stations and
  the overlay image, and check landmarks.
- **Check the scale at two more landmarks** before trusting a width: one length fixes the
  scale, it does not prove it.
- **Colour edges read row by row beat a gridded crop.** A walnut or other colour a picture
  shows is read more surely by each row's first and last matching pixel than by eye: the
  PSG1's grip was 30 px out at its back from the crop.
- **A game model is rarely to scale** (the G3 was 18% large). Scale from the published
  length, then check at a landmark the photo trace also gives (receiver rear to magazine
  catch: 214.6 mm against 214.2) before trusting a single width.
- **The silhouette overlay is necessary, not sufficient.** Render, beside the references:
  the cross-section from front and rear, the underside, and every join (housing to stock,
  handguard to receiver, magazine in the well). `weapon_kit.review.Review` does this once
  the gun gives it its joins and pictures (`../../../weapons/rifles/m16_family`); the
  builds take `--review <dir>`.
- **Read a station's offset, not its row difference.** On a near-vertical edge a pixel to
  the side is the edge's whole height in `top_mm` or `bottom_mm`; `worst_mm` is not
  fooled. A length is read from `ends`.

## Close enough

The owner's ruling, 4 December 2026: a length within 25 mm or 5% of the published figure,
whichever is larger, and a weight or any other figure within 5%, is not a question for the
owner and not provisional. Build to what the pictures show and what works (a stock that
still folds beats an exact overall length), and give both figures in one line of the
report. The Skorpion's open stock at 531 against 517 mm and the FAL's 4.45 against 4.25 kg
are both inside it. Beyond the margin, report it and ask. `scale` flags a check against it;
`landmarks` uses the 25 mm floor, since a position is not a length.
