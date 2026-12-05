INFERRED = [
    ("Stock box 54 mm across, butt plate 55 mm", ("Wikipedia's 55 mm overall width, taken as "
     "the widest part; the front three-quarter photographs show the stock as the broadest"),
     "medium"),
    ("Body (the tray under the magazine) 51 mm across", ("the stock's width less the step the "
     "top three-quarter photograph shows"), "low"),
    ("Grip module 33 mm across, the support hand's hook 30 mm", ("no front view; the front "
     "three-quarter photographs, the hand's grip"), "low"),
    ("Sight housing 52 mm across", "the magazine's 46 mm plus 3 mm walls", "medium"),
    ("Rail under the magazine 42 mm across", ("the front three-quarter photograph's step "
     "below the housing"), "low"),
    ("Sight block 30 mm across", "the front three-quarter photographs", "low"),
    ("Magazine 46 mm across", ("a 5.7 x 28 mm round lies across it; no published body "
     "dimensions"), "medium"),
    ("Feed head 45 mm across, 6 mm deep", "the Commons photographs of the magazine", "low"),
    ("Flash hider 20.6 mm across, barrel 15 mm", "the side picture's rows; assumed round",
     "medium"),
    ("Charging handle knobs 4.5 mm proud of the rail, stroke 72 mm", ("the side picture's slot "
     "less the knob"), "low"),
    ("Trigger 7 mm across, pivot at its top", "no view inside the opening", "low"),
    ("Fire selector a 33 mm dial, 3 mm thick, under the trigger", ("the side picture's ribbed "
     "edge either side"), "low"),
    ("Magazine release 48 mm across, pivot at its root", "the side picture", "low"),
    ("Height 199 mm, not the published 210 mm", ("FN's two side photographs at 505 mm agree "
     "within 0.7 mm; the 210 mm is read as the earlier Ring Sights housing's"), "medium"),
]


def markdown():
    rows = ["| Value | Inferred from | Confidence |", "|---|---|---|"]
    rows += ["| {} | {} | {} |".format(*row) for row in INFERRED]
    return "# P90: inferred values\n\n" + "\n".join(rows) + "\n"
