INFERRED = [
    ("Upper receiver body width 25 mm", "AR-pattern upper proportions against the 21.2 mm "
     "Picatinny top; no top view", "medium"),
    ("Lower receiver body width 23 mm, magazine well 30 mm outside", "STANAG body width "
     "(22.5 mm, itself inferred) plus 3.75 mm walls; the left picture's well looks proud of the "
     "body", "medium"),
    ("Buffer tower 36 mm across", "receiver extension 29.1 mm (vendor) plus a 3.5 mm wall",
     "medium"),
    ("Pistol grip 26 mm across at the top, 30 mm at the bottom, front strap 28% narrower",
     "A2 grip in hand; no rear or underside view", "low"),
    ("Stock slide 34 to 45 mm across (body to butt), butt pad 44 mm", "no top or rear view; "
     "the TM figure gives only length", "low"),
    ("Stock latch housing 16 mm across", "the right picture's lever depth", "low"),
    ("Handguard round, 72 mm across at the rear tapering to 67 mm, centred 3.5 mm below the "
     "bore", "the right picture's height, assumed round in section; no front view", "medium"),
    ("Handguard grooves: 11 round it, 2.4 mm wide, 4.5% deep", "counted on the right picture",
     "medium"),
    ("Barrel 19 mm across under the handguard and at the launcher cut 17.2 mm, 19.8 mm ahead "
     "of the front sight", "the picture less 4 px blur each side; M4 profile from memory",
     "low"),
    ("Flash hider 22.2 mm across, 25.4 mm long", "the TM's 368 mm barrel and 394 mm with "
     "compensator; diameter from memory of the A2 hider", "medium"),
    ("Bolt face 8.9 mm behind the upper's front face", "the TM's overall length and barrel "
     "length taken together off the picture; I expected 15 to 19 mm, so the picture may run "
     "6 to 10 mm long forward of the receiver", "low"),
    ("Front sight ears 4.5 mm thick, 12 mm apart inside; sight base collar 28 mm across",
     "no front view", "low"),
    ("Delta ring 58 mm across at its rear, tapering to 52 mm", "the right picture", "medium"),
    ("Carry handle loop 19 mm across, clamp base 30 mm, knobs 14 mm on the left",
     "the left picture's knobs; no top view", "low"),
    ("Charging handle T 32 mm across, latch on the left", "no top view; the left picture's "
     "latch", "medium"),
    ("STANAG body 22.5 mm across, 62 mm front to back at the top, 182 mm lips to floor plate, "
     "curved 14.5 mm (front) and 22.5 mm (rear) forward at the floor plate", "the right picture's "
     "outline below the well and memory; no published body dimensions", "medium"),
    ("STANAG catch slot on the left wall, 32 mm below the lips, 17 mm ahead of the rear wall",
     "read off the CC0 model's magazine (magazines/from_cc0.py)", "high"),
    ("Stock positions: 6, evenly spaced over the 82 mm travel", "TM closed and open lengths; "
     "the even spacing is assumed", "medium"),
    ("Receiver extension's centre 2 mm below the bore", "the right picture", "medium"),
    ("Upper and lower split 14.4 mm below the bore; pins 4.4 mm below the split",
     "the right picture", "medium"),
    ("M16A4: stock 280 mm from the receiver to the butt, against about 267 mm for a real A2 "
     "stock", "set so the rifle comes to the published 1000 mm; the M4's fitted receivers run "
     "short", "medium"),
    ("M16A4: stock 35 to 38 mm across", "no top view", "low"),
    ("M16A4: handguard round, 62 mm across at the rear tapering to 51 mm, 14 vents top and "
     "bottom", "side photographs, assumed round in section", "medium"),
    ("M16A4: barrel 16.2 mm across under the handguard, 18.6 mm ahead of the front sight",
     "A2 profile from memory and the photographs", "medium"),
    ("M16A4: butt plate trap door, screw and latch positions", "memory of the A2 butt plate",
     "low"),
    ("M16A4: serial number and the layout of the receiver markings", "made up, on the M4's "
     "layout", "low"),
    ("Model 733: 749 mm long with the stock out, 667 mm with it in", "a right side photograph, "
     "scaled by the receiver and checked with the 292 mm barrel", "medium"),
    ("Model 733: stock slides 82 mm between two positions", "a photograph of the Model 723 with "
     "its stock in; published lengths of the older XM177 give 69 mm", "medium"),
    ("Model 733: stock and butt plate widths, and the butt's face", "no top or rear view", "low"),
    ("Model 733: handguard round, 55 mm across at the rear tapering to 50 mm, 6 vents top and "
     "bottom", "the right picture's height; no front, top or underside view", "medium"),
    ("Model 733: rear sight's leaf and left screw, the hollow's depth and the whole left side",
     "no left or top view; the M16A2's left side", "low"),
    ("Model 733: serial number and receiver markings", "made up, on the M16A2's layout", "low"),
]


def markdown():
    lines = ["# M4A1 blockout: inferred values", "",
             "Written by weapons/rifles/m16_family/build.py --review. Values no published figure or "
             "reference picture covers; strike out or correct any that are wrong.", "",
             "| Value | Inferred from | How sure |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % row for row in INFERRED]
    return "\n".join(lines) + "\n"
