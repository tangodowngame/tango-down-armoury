from weapon_kit.review import Beside, Review

from . import ak74, aks74u, barrel, frame, receiver, sights
from .frame import Y, Z, mm


def sight_picture(notch, post, behind=0.25, lens=135):
    ny, nz = notch
    py, pz = post
    k = (ny - py + behind) / (ny - py)
    return ((0.0, py, pz), (0.0, (ny - py) * k, (nz - pz) * k), lens)


NOTCH = (Y(receiver.LEAF[0][0] + 2), Z(receiver.LEAF[0][1]))
POST = (Y(barrel.SIGHT_DRUM[0]), barrel.POST_TOP_Z)

JOINS = {
    "join_tang": ((0, Y(362), Z(110)), (-0.18, 0.06, 0.06), 40),
    "join_tang_left": ((0, Y(362), Z(110)), (0.18, 0.06, 0.06), 40),
    "join_handguard": ((0, Y(712), Z(95)), (-0.15, -0.08, 0.06), 45),
    "join_mag_well": ((0, Y(600), Z(140)), (-0.15, -0.12, -0.12), 45),
    "join_grip": ((0, Y(410), Z(180)), (0.16, 0.05, -0.10), 45),
    "join_gas_block": ((0, Y(1050), Z(75)), (-0.14, -0.06, 0.07), 50),
    "join_front_sight": ((0, Y(1185), Z(70)), (-0.12, -0.08, 0.05), 50),
    "join_rear_sight": ((0, Y(720), Z(40)), (-0.10, 0.10, 0.08), 45),
    "sight_picture": sight_picture(NOTCH, POST),
    "receiver_right": ((0, Y(540), Z(95)), (-0.38, -0.02, 0.03), 50),
    "receiver_left": ((0, Y(540), Z(95)), (0.38, -0.02, 0.03), 50),
    "port": ((0, Y(610), Z(68)), (-0.14, -0.06, 0.06), 45),
    "handguards": ((0, Y(815), Z(85)), (-0.26, -0.04, 0.07), 50),
    "butt": ((0, Y(43), Z(158)), (-0.16, 0.20, 0.04), 50),
    "cover_from_behind": ((0, Y(640), Z(40)), (-0.035, 0.32, 0.075), 50),
    "front_sight_from_behind": ((0, POST[0], POST[1] - mm(8)), (-0.05, 0.12, 0.04), 50),
    "three_quarter": ((0, Y(640), Z(150)), (-0.60, -0.50, 0.35), 50),
    "three_quarter_left": ((0, Y(640), Z(150)), (0.60, 0.50, 0.30), 50),
}


def not_white(rgb):
    return rgb.mean(axis=2) < 0.97


REVIEW = Review(frame.FRAME, frame.variant_collections("AKM"), joins=JOINS,
                beside=Beside("museum-left", frame.LEFT_REFERENCE, 0.9445, 0.0),
                threeq=JOINS["three_quarter"], scale=1.0, reference_mask=not_white)

F74 = ak74.FRONT
POST74 = (F74.Y(ak74.SIGHT_DRUM[0]), F74.Z(3) - mm(2.5))
JOINS74 = {
    "join_gas_block": ((0, F74.Y(3200), F74.Z(190)), (-0.14, -0.06, 0.07), 50),
    "join_brake": ((0, F74.Y(3800), F74.Z(224)), (-0.12, -0.08, 0.05), 50),
    "join_handguard": ((0, frame.RECEIVER_FRONT_Y, frame.BORE_Z), (-0.15, -0.08, 0.06), 45),
    "join_mag_well": ((0, Y(600), Z(140)), (-0.15, -0.12, -0.12), 45),
    "join_stock_cut": ((0, ak74.REAR.Y(420), ak74.REAR.Z(420)), (-0.20, 0.10, 0.05), 45),
    "handguards": ((0, F74.Y(2560), F74.Z(200)), (-0.26, -0.04, 0.07), 50),
    "sight_picture": sight_picture(NOTCH, POST74),
    "front_sight_from_behind": ((0, POST74[0], POST74[1] - mm(8)), (-0.05, 0.12, 0.04), 50),
    "three_quarter": ((0, -0.22, Z(150)), (-0.95, -0.45, 0.40), 35),
}
REVIEW74 = Review(F74, frame.variant_collections("AK74"), joins=JOINS74,
                  threeq=JOINS74["three_quarter"], scale=0.5, reference_mask=not_white)

FU = aks74u.FRONT


def not_shadow(rgb):
    return rgb.mean(axis=2) < 0.85


NOTCHU = aks74u._hump(aks74u.FLIP_COL, aks74u.FLIP_TOP_ROW)
POSTU = (FU.Y(aks74u.SIGHT_DRUM[0]), FU.Z(40) - mm(2.5))

JOINSU = {
    "sight_picture": sight_picture(NOTCHU, POSTU),
    "front_sight_from_behind": ((0, POSTU[0], POSTU[1] - mm(8)), (-0.05, 0.12, 0.04), 50),
    "rear_sight": ((0, NOTCHU[0], NOTCHU[1] - sights.NOTCH_D), (-0.08, 0.10, 0.06), 50),
    "join_cover_sight": ((0, FU.Y(690), FU.Z(70)), (-0.14, 0.06, 0.08), 45),
    "join_front_end": ((0, FU.Y(1090), FU.Z(120)), (-0.16, -0.08, 0.06), 45),
    "join_stock_hinge": ((0, aks74u.REAR.Y(370), aks74u.REAR.Z(170)), (0.18, 0.05, 0.06), 40),
    "join_mag_well": ((0, Y(600), Z(140)), (-0.15, -0.12, -0.12), 45),
    "handguards": ((0, FU.Y(960), FU.Z(125)), (-0.22, -0.04, 0.07), 50),
    "three_quarter": ((0, -0.08, Z(150)), (-0.80, -0.40, 0.36), 35),
}
REVIEWU = Review(FU, frame.variant_collections("AKS74U"), joins=JOINSU,
                 threeq=JOINSU["three_quarter"], scale=1.0, reference_mask=not_shadow)


MAGAZINE_SHOTS = {
    "lips": ((0.0, 0.0, 0.42), (-0.10, -0.08, 0.12), 50),
    "under_left": ((0.0, 0.0, 0.0), (0.24, 0.10, -0.14), 50),
}


def magazines(scene, out, collections):
    import os

    import bpy
    from mathutils import Vector

    from weapon_kit import build as kit
    from weapon_kit import review as kreview

    for name in collections:
        kit.show([c for c in frame.COLLECTIONS if c != "Cutters"], False)
        kit.show([name], True)
        bpy.context.view_layer.update()
        lo, hi = kit.bounds([name])
        c = (lo + hi) / 2
        size = max(hi.y - lo.y, hi.z - lo.z) * 1.15
        kreview._setup(scene, transparent=False)
        kreview.camera(scene, c + Vector((-1.0, 0, 0)), c, ortho=size)
        kreview.render(scene, os.path.join(out, name.lower() + "_right.png"), 900, 900)
        for shot, (t, off, lens) in MAGAZINE_SHOTS.items():
            t = c + Vector(t) * (hi.z - lo.z)
            kreview.camera(scene, t + Vector(off), t, lens=lens)
            kreview.render(scene, os.path.join(out, name.lower() + "_" + shot + ".png"), 900,
                           900)
