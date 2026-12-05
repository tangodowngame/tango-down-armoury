INFERRED = [
    ("Upper receiver 30 mm across", "the receiver's height on the picture and FAL receiver "
     "proportions; no top view", "low"),
    ("Magazine well 32 mm across outside", "the magazine's 26 mm plus 3 mm walls", "low"),
    ("Trigger frame 27 mm across", "narrower than the receiver it hinges under; the picture "
     "shows its lower edge proud of the receiver by about 2 mm", "low"),
    ("Magazine 26 mm across", "two staggered columns of the 7.62x51 mm NATO case head "
     "(11.94 mm) need 22.3 mm inside; 0.9 mm steel walls and 1.2 mm ribs each side", "medium"),
    ("Magazine lips 22 mm above the catch notch", "hidden in the well on every picture",
     "low"),
    ("Fixed butt 30 mm across at the receiver, 44 mm at the butt plate, the plate hollowed "
     "4 mm across", "rifle butt proportions; no top or rear view", "low"),
    ("Pistol grip 27 mm across at the top, 31 mm at the bottom, front strap 25% narrower",
     "the grip in hand; no rear view", "low"),
    ("Forend 50 mm across at the rear, 46 mm at the front, round below and flatter above",
     "the picture's height (55 mm) and a hand's grip; no front view", "low"),
    ("Receiver's front ring 36 mm across", "about the forend's width less its rounding",
     "low"),
    ("Front sight block 24 mm across, the hood 14 mm", "no front view", "low"),
    ("Barrel 14 mm across at the muzzle, collar 18 mm, flash hider 20 mm",
     "the picture's heights, which are the diameters for round parts", "medium"),
    ("Carry handle bar 17 mm across, its arm a 5 mm wire on the centre line",
     "the picture's heights", "medium"),
    ("Folding stock struts 14 mm across, hinge block 30 mm, butt plate 40 mm", "no top or "
     "rear view of a 50.61", "low"),
    ("Folding stock's length: placed by the 50.61's published 549 mm sight radius, about "
     "20 mm uncertain", "the 50.61 picture is not one scale end to end: fitted to the "
     "receiver instead it would sit 19 mm further back", "medium"),
    ("Folding stock folds forward along the right side about a vertical pin on the hinge "
     "block's right rear corner", "the FN picture of the folded Para (wp-04)", "medium"),
    ("Bolt face at the ejection port's front edge", "the bolt closed; the barrel from there "
     "to the muzzle reads 553 mm against the published 533 mm (under 4%), so the barrel stays "
     "marked provisional. The scale itself agrees with the published 553 mm sight radius "
     "within 0.1 mm", "low"),
]


def markdown():
    lines = ["# FN FAL blockout: inferred values", "",
             "Written by weapons/rifles/fn_fal/build.py --review. Values no published figure or "
             "reference picture covers; strike out or correct any that are wrong.", "",
             "| Value | Inferred from | How sure |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % row for row in INFERRED]
    return "\n".join(lines) + "\n"
