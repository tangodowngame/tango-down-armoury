from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import Y, Z, mm

LENGTHS = {"14.5in": mm(368.3)}
FSB = (2895, 3150)
SEGS = 18


def _barrel(length):
    def build(bm):
        y_mz = frame.BOLT_FACE_Y - length - frame.HIDER
        y_hider = y_mz + frame.HIDER
        y_rf = frame.RECEIVER_FRONT_Y
        c = (0, y_rf, frame.BORE_Z)
        d = y_rf - y_hider
        t_fsb = y_rf - Y(FSB[1])
        prof = [(0, mm(9.5)), (t_fsb, mm(9.5)), (t_fsb + mm(5), mm(9.9)),
                (t_fsb + mm(32), mm(9.9)), (t_fsb + mm(34), mm(8.6)), (t_fsb + mm(52), mm(8.6)),
                (t_fsb + mm(54), mm(9.9)), (d, mm(9.9)), (d, mm(7.0))]
        mesh.lathe(bm, prof, c, (0, -1, 0), SEGS)
    return build


def _hider(length):
    def build(bm):
        y_hider = frame.BOLT_FACE_Y - length
        mesh.lathe(bm, [(0, mm(9.0)), (mm(3), mm(11.1)), (frame.HIDER - mm(1), mm(11.1)),
                        (frame.HIDER, mm(10.0)), (frame.HIDER, mm(3.0))],
                   (0, y_hider, frame.BORE_Z), (0, -1, 0), SEGS)
    return build


def _hider_cut(length):
    def build(bm):
        y_hider = frame.BOLT_FACE_Y - length
        for a in (-60, -30, 0, 30, 60):
            with mesh.transformed(bm, mesh.about((0, 0, frame.BORE_Z), (0, 1, 0), a)):
                mesh.box(bm, (-mm(1.3), y_hider - mm(20), frame.BORE_Z + mm(8)),
                         (mm(1.3), y_hider - mm(6), frame.BORE_Z + mm(13)))
    return build


def _nut(bm):
    y = frame.RECEIVER_FRONT_Y
    mesh.lathe(bm, [(0, mm(16.5)), (mm(2), mm(28.5)), (mm(8), mm(29.0)), (mm(20), mm(27.0)),
                    (mm(24), mm(26.0)), (mm(24), mm(17.0)), (mm(30), mm(17.0)),
                    (mm(30), mm(10))], (0, y, frame.BORE_Z), (0, -1, 0), SEGS)


def _fsb(bm):
    y0, y1 = Y(FSB[0]), Y(FSB[1])
    z = frame.BORE_Z
    mesh.cylinder(bm, (0, y0, z), (0, y1 + mm(3), z), mm(14.0), SEGS)
    mesh.slab(bm, [(Y(3090), Z(470)), (Y(3135), Z(470)), (Y(3135), Z(550)), (Y(3090), Z(550))],
              -mm(5.5), mm(5.5), mm(1.0))
    mesh.slab(bm, [(Y(2960), Z(470)), (Y(3040), Z(470)), (Y(3030), Z(526)), (Y(2970), Z(526))],
              -mm(5.0), mm(5.0), mm(1.0))
    ear = [(Y(2925), Z(345)), (Y(3132), Z(345)), (Y(3128), Z(66)), (Y(3078), Z(66))]
    for x0, x1 in ((mm(6.0), mm(10.5)), (-mm(10.5), -mm(6.0))):
        mesh.slab(bm, ear, x0, x1, mm(1.0))
    mesh.slab(bm, [(Y(2925), Z(380)), (Y(3132), Z(380)), (Y(3132), Z(330)), (Y(2950), Z(330))],
              -mm(10.5), mm(10.5), mm(1.5))
    mesh.cylinder(bm, (0, Y(3100), Z(345)), (0, Y(3100), Z(70)), mm(1.8), 8)


def _cap(bm):
    y = Y(2862)
    mesh.lathe(bm, [(0, mm(33.0)), (mm(4), mm(33.0)), (mm(8), mm(24.0)), (mm(14), mm(22.0)),
                    (mm(14), mm(11.0))], (0, y, frame.BORE_Z - mm(3.5)), (0, -1, 0), SEGS)


def build(length="14.5in"):
    b = part("M4_Barrel", "Base", _barrel(LENGTHS[length]), "M4_Parkerised")
    finish(b, mm(0.4), segments=1)
    h = part("M4_FlashHider", "Base", _hider(LENGTHS[length]), "M4_Parkerised", parent=b,
             origin=(0.0, frame.HIDER_REAR_Y, frame.BORE_Z))
    finish(h, mm(0.4), segments=1, cut=_hider_cut(LENGTHS[length]))
    nut = part("M4_BarrelNut", "Base", _nut, "M4_Parkerised", parent=b)
    finish(nut, mm(0.4), segments=1)
    fsb = part("M4_FrontSightBase", "Base", _fsb, "M4_Parkerised", parent=b)
    finish(fsb, mm(0.5), segments=1)
    cap = part("M4_HandguardCap", "Base", _cap, "M4_Parkerised", parent=b)
    finish(cap, mm(0.4), segments=1)
    return b
