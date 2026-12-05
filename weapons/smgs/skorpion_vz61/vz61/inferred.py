INFERRED = [
    ("Scale: 270 mm folded read from the muzzle face to the hinge's rear face",
     "the folded butt reaches no further forward than the muzzle in the picture; checked by "
     "the 115 mm barrel (chamber at the magazine's front wall) and the 148 mm sight radius "
     "(rear sight within 4 mm of its base)", "high"),
    ("Upper receiver 27 mm across, top corners rounded 5 mm", "the published 43 mm width "
     "less two cocking knobs standing 8 mm each; no top or front view", "medium"),
    ("Lower receiver 24 mm across", "a little inside the upper, as the pictures' shading "
     "suggests; no underside view", "low"),
    ("Cocking knobs 16 mm across, out to 21.5 mm each side", "the picture's knob face and "
     "the published 43 mm width, taken as across the knobs", "medium"),
    ("Bolt stroke 74 mm", "the cocking slot's length on the picture less the knob", "low"),
    ("Nose round about the bore, 13 mm across at the collar to 27 mm at the receiver",
     "the picture's outline, assumed round in section", "medium"),
    ("Barrel 11.4 mm across, bore 7.8 mm", "the picture less its highlight; .32 ACP",
     "medium"),
    ("Front sight base 10 mm across, ears 1.6 mm thick 6 mm apart inside, post 1.8 mm",
     "no front view", "low"),
    ("Rear sight base 16 mm across, flip leaf 12 mm", "no top or rear view", "low"),
    ("Hinge ears 5.5 mm thick, 16 mm apart inside; the stock's hub 15 mm across",
     "no top or rear view", "low"),
    ("Grip 30 mm across, four finger grooves 2.6 mm wide and 1.6 mm deep a side",
     "the left picture's grooves; no rear view", "medium"),
    ("Magazine 18 mm across, floor plate 19.6 mm", ".32 ACP double stack; no published "
     "magazine size", "medium"),
    ("Magazine catch where the rear wall meets the well's foot", "the vz. 61's catch is "
     "behind the well; its exact place is not in the picture", "low"),
    ("Stock wire 4.8 mm across, arms 19 mm apart; the butt one wire, down each side of the "
     "barrel, under it on its own side, up the front and joined by one bend over the barrel "
     "(an upside-down U from the front), nothing under the barrel",
     "the left picture's close look follows the near wire down, round, up and over the top; "
     "the owner's note of 4 December; no front or rear view of the butt", "medium"),
    ("PROVISIONAL. Stock open: arms 8.5 degrees below the bore line behind the hinge, the "
     "gun 531 mm, not the published 517 (the tune record's model.scale 1.028 draws it at "
     "531 against the catalogue's 0.517; ruled 4 December: the fold wins, a drooped or "
     "shorter butt is the owner's later choice)",
     "IMFDB's extended picture (8 degrees) and the line drawing "
     "(9); the folded pictures put the butt's front at the muzzle, so fitting 517 level "
     "would pull the butt 15 mm back off the muzzle and its legs into the nose (it could "
     "no longer fold); IMFDB's extended picture itself scales to about 524 mm", "medium"),
    ("Grip's thumb scallop 2.4 mm deep at its fullest, rows 352 to 408, eased out by row "
     "458 and over the corners", "the left picture's ledge and the owner's note; no rear "
     "view", "low"),
    ("Fittings' heights: catch cover 1.6 mm proud, pins and rivets 1.05 to 1.5 mm, the bolt "
     "catch's tab 1.4 mm, the right side's mechanism plate 1.2 mm", "the pictures' "
     "highlights; no top or front view", "low"),
    ("Right side fittings (mechanism cover plate with its hump, the pin over the grip's "
     "front) at IMFDB's columns mapped onto the left picture's", "IMFDB's right side, "
     "traced, at 1.92 of its pixels to one of the left picture's", "medium"),
    ("Trigger guard a strip 2 mm thick and 7 mm wide", "the picture; no underside view",
     "medium"),
    ("Selector lever 1.6 mm proud of the left side, left side only", "the pictures (the "
     "right side shows no lever there)", "medium"),
]


def markdown():
    lines = ["# Skorpion vz. 61 blockout: inferred values", "",
             "Written by weapons/smgs/skorpion_vz61/build.py --review. Values no published figure or "
             "reference picture covers; strike out or correct any that are wrong.", "",
             "| Value | Inferred from | How sure |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % row for row in INFERRED]
    return "\n".join(lines) + "\n"
