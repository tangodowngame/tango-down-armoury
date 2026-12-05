INFERRED = [
    ("Bolt face at the ejection port's front edge (column 673)", "the port's position; it "
     "makes the barrel 395 mm to the crown against the published 415 mm, so either the "
     "picture runs short ahead of the receiver or the breech sits further back. The "
     "overall length (880 mm) is kept", "low"),
    ("Barrel 15.6 mm across behind the gas block, 14 mm ahead of it", "the picture's 19 and "
     "16 px plus the edge the alpha cut leaves; a 14 mm muzzle thread from memory", "medium"),
    ("Gas tube 19.2 mm across", "the picture's 25 px plus the soft edge", "medium"),
    ("Rear sight leaf 16 mm across", "no top view; the block is measured (akm/studied.py)",
     "low"),
    ("AK-74 lower handguard 42 mm across at its rear, 38 mm at its front (the AKM's is "
     "measured, akm/studied.py)", "no top or front view; the reference model is an AKM",
     "low"),
    ("Handguard slots 3 to 4 mm deep; the 74s' finger grooves 2.5 mm deep, 16 and 18 mm "
     "round", "their outlines read off the side pictures; depth from no picture", "low"),
    ("AKM butt plate dished 3 mm to the shoulder", "the owner's MP5 rule; the side picture "
     "shows the plate near flat and no rear view exists", "low"),
    ("AK-74 and AKS-74U pistol grip 22.3 mm across, the AKM's", "the reference model is an "
     "AKM", "medium"),
    ("7.62 magazine body 22.8 mm across, 25.0 over its ribs and floor plate", "the double "
     "column it holds (11.35 mm rims, centres 9.4 mm apart: 20.75 mm inside) in 0.9 mm "
     "pressed steel, to the owner's ruling of about 25 mm; no published body dimensions",
     "medium"),
    ("Selector finger tab 8.5 mm out from the lever's plate, drooping 20 degrees, 24 mm along "
     "its lower edge", "the owner's photographs show it from the side and at 45 degrees, not "
     "from above; the lever itself is Dmitry's", "low"),
    ("Front sight base 20 mm across; the ears 3 mm thick, 11 mm apart inside (17 mm across "
     "the AKM's and the AK-74's, 18 mm the AKS-74U's)", "no front or rear view", "low"),
    ("Front sight post 1.8 mm across, its tip 2.5 mm under the ears' tops; the elevation "
     "drum's heads 1.2 mm proud of the ears", "no rear view; the side pictures show the "
     "drum's round head (the blockout cut it as a hole) but not its depth", "low"),
    ("Rear sight notch a U 2 mm wide and 1.8 mm deep, in a tab 3.8 mm over the leaf's rear "
     "end", "the tab read off IMFDB's AK-74 at 0.24 mm a pixel; the notch from no picture",
     "low"),
    ("AKS-74U rear sight housing: two walls 2.5 mm thick, 16 mm across, the flip leaf 2 mm "
     "thick standing at the housing's middle, its notch's top 2 mm under the walls' tops",
     "no rear or top view", "low"),
    ("Slant brake 18.4 mm across", "the picture's 25 px less the soft edge", "medium"),
    ("AK-74 front end placed by the front trunnion's face, its stock and grip by the tang",
     "the shared receiver is the AKM pictures' 255 mm (two pictures agree); IMFDB's AK-74 "
     "reads that stretch 262 mm, so the AK-74 builds about 9 mm under its published 943 mm. "
     "Which picture is right decides whether the AKM or the AK-74 is off", "medium"),
    ("AK-74 brake 25.2 mm across, its side ports 14 x 15 mm", "the picture's 107 px; ports "
     "read off the picture", "medium"),
    ("7.62 magazine's four ribs and front panel seam: 2.6 and 1.8 mm wide, 1.1 mm proud, "
     "from below the receiver to short of the floor plate", "their lines read off the museum "
     "AKM at three times its size; width and height from no picture (1.1 mm keeps them clear "
     "of the asset QA's z-fighting distance)", "medium"),
    ("5.45 magazine's rib 1.6 mm wide, 1.1 mm proud, two thirds of the way forward",
     "its line read off IMFDB's AK-74; its height from no picture", "medium"),
    ("Floor plates 4 mm deep, 1.1 mm past the body all round", "no underside or front view",
     "low"),
    ("Feed lips: a wall 1.2 mm thick (0.9, the steel, on the 7.62) and a lip turned in over "
     "the rear 44 mm (7.62, reaching 1 mm over the top round) and 46 mm (5.45) of the top; the top round's centre 0.6 of its radius above the "
     "body's top, the next touching it in the double column (columns 9.4 and 8.4 mm apart)",
     "no picture shows a magazine's top; the rounds' sizes are published", "low"),
    ("The rounds' extractor groove, shoulder and ogive stations", "drawings, not published "
     "figures (magazines/round_ak.py)", "medium"),
    ("5.45 magazine body 26 mm across", "a double column of 5.45x39 (10 mm rim) in bakelite; "
     "no published body dimensions", "medium"),
    ("AK-74 stock's lightening cut 3.5 mm deep each side", "no top or rear view; the "
     "picture shows its outline only", "low"),
    ("AKS-74U registered as the AK-74 (trunnion face, receiver's rear face)", "its picture "
     "reads the receiver 267 mm against the AKM pictures' 255 mm; the variant builds "
     "about 14 mm under the catalogue's 735 mm", "medium"),
    ("AKS-74U rear sight housing seated on the shared cover, not at the picture's height",
     "the picture's receiver stands taller than the shared one; placed by its rows the "
     "housing floated 8.6 mm above the cover", "medium"),
    ("AKS-74U booster 27.8 mm across, flash cone 12 mm at its neck and 23.8 mm at its mouth",
     "the picture; no front view", "medium"),
    ("AKS-74U stock struts 14 and 12 mm across, the butt 18 mm, folding about a pin on the "
     "left at the receiver's rear", "no top or rear view; the left side picture's hinge",
     "low"),
]


def markdown():
    lines = ["# AKM blockout: inferred values", "",
             "Values taken from neither a published figure nor the right side picture.", "",
             "| Value | Inferred from | Confidence |", "|---|---|---|"]
    lines += ["| %s | %s | %s |" % row for row in INFERRED]
    return "\n".join(lines) + "\n"
