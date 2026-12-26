from weapon_kit.markings import Decal

from .frame import mm

SELECTOR = (mm(-10.0), mm(35.0))
SERIAL = "W1234567"
SERIAL_M16 = "W7654321"
SERIAL_M16A2 = "W6543217"
SERIAL_M733 = "W5432176"
LETTER = mm(2.6)


COLT = [(-0.60, 0.44), (-0.61, 0.38), (-0.54, 0.35), (-0.42, 0.40), (-0.33, 0.43),
        (-0.27, 0.32), (-0.25, 0.22), (-0.40, 0.20), (-0.56, 0.18), (-0.60, 0.10),
        (-0.58, 0.00), (-0.64, -0.06), (-0.58, -0.10), (-0.53, -0.03), (-0.52, 0.08),
        (-0.38, 0.10), (-0.33, 0.04), (-0.45, -0.02), (-0.52, -0.16), (-0.48, -0.28),
        (-0.52, -0.34), (-0.44, -0.36), (-0.42, -0.26), (-0.40, -0.16), (-0.28, -0.06),
        (-0.10, -0.16), (0.10, -0.28), (0.08, -0.46), (0.00, -0.62), (0.02, -0.80),
        (-0.04, -0.90), (0.10, -0.92), (0.12, -0.80), (0.14, -0.64), (0.22, -0.52),
        (0.26, -0.70), (0.28, -0.86), (0.24, -0.93), (0.40, -0.93), (0.40, -0.84),
        (0.42, -0.66), (0.44, -0.44), (0.52, -0.38), (0.62, -0.50), (0.68, -0.68),
        (0.74, -0.62), (0.76, -0.44), (0.68, -0.26), (0.54, -0.16), (0.40, -0.06),
        (0.20, 0.10), (0.04, 0.28), (-0.04, 0.42), (-0.12, 0.56), (-0.20, 0.66),
        (-0.21, 0.76), (-0.26, 0.69), (-0.29, 0.76), (-0.33, 0.67), (-0.44, 0.60),
        (-0.54, 0.51)]
KNIGHT = [(-0.10, -0.90), (0.55, -0.90), (0.55, -0.70), (0.42, -0.62), (0.50, -0.20),
          (0.48, 0.20), (0.38, 0.55), (0.18, 0.80), (0.05, 0.95), (-0.02, 0.78),
          (-0.15, 0.82), (-0.22, 0.65), (-0.45, 0.45), (-0.62, 0.20), (-0.60, 0.05),
          (-0.48, 0.00), (-0.30, 0.10), (-0.12, 0.08), (-0.20, -0.20), (-0.30, -0.50),
          (-0.22, -0.62), (-0.10, -0.70)]


def left(name="M4_MarkingsLeft", model="M4A1 CARBINE", serial=SERIAL, third="AUTO"):
    d = Decal(name, (mm(-150.0), mm(4.0), mm(165.0), mm(48.0)))
    sy, sz = SELECTOR
    colt = (mm(-121.5), mm(38.5))
    d.ring(*colt, mm(7.0), mm(0.6))
    d.shape(COLT, colt[0] - mm(0.3), colt[1] + mm(0.25), mm(5.6))
    d.text(["®"], colt[0] + mm(8.6), colt[1] + mm(7.6), height=mm(1.4))
    d.text(["PROPERTY", "OF U.S. GOVT.", model, "CAL. 5.56 MM", serial],
           mm(-121.5), mm(29.0), height=mm(2.4), pitch=1.62)
    d.text(["COLT'S MFG. CO. INC.", "HARTFORD, CONN.", "U.S.A."], mm(-41.0), mm(46.0),
           height=mm(2.1), pitch=1.6)
    d.text(["SAFE"], sy - mm(13.0), sz - mm(4.0), height=LETTER, filled=True)
    d.text(["SEMI"], sy + mm(0.8), sz + mm(8.6), height=LETTER, filled=True)
    d.text([third], sy + mm(14.0), sz - mm(4.0), height=LETTER, filled=True)
    return d


def right(name="M4_MarkingsRight", third="AUTO"):
    d = Decal(name, (mm(-15.0), mm(14.0), mm(55.0), mm(72.0)))
    sy, sz = SELECTOR
    u = lambda y: -y
    d.text([third], u(sy + mm(14.0)), sz + mm(0.3), height=LETTER, filled=True)
    d.text(["SEMI"], u(sy), sz + mm(8.6), height=LETTER, filled=True)
    d.text(["SAFE"], u(sy - mm(14.4)), sz + mm(0.3), height=LETTER, filled=True)
    d.text(["C"], u(mm(-13.4)), mm(83.4), height=mm(2.4))
    d.text(["MP"], u(mm(-24.7)), mm(83.4), height=mm(2.4))
    return d


def left_m16():
    return left("M4_MarkingsLeftM16", "M16A4", SERIAL_M16, "BURST")


def left_m16a2():
    return left("M4_MarkingsLeftM16A2", "M16A2", SERIAL_M16A2, "BURST")


def left_m733():
    return left("M4_MarkingsLeftM733", "M16A2 COMMANDO", SERIAL_M733, "AUTO")


def right_m16():
    return right("M4_MarkingsRightM16", "BURST")


CAN_R = mm(19.05)


def kac():
    d = Decal("M4_MarkingsKAC", (mm(-140.0), mm(-14.0), mm(110.0), mm(28.0)))
    d.shape(KNIGHT, mm(-126.0), mm(0.0), mm(6.0))
    d.text(["KNIGHT'S ARMAMENT CO."], mm(-80.0), mm(7.8), height=mm(2.6))
    d.text(["VERO BEACH FL  U.S.A."], mm(-80.0), mm(2.6), height=mm(2.0))
    d.text(["QDSS-NT4   KAC 01234"], mm(-80.0), mm(-2.4), height=mm(2.0))
    return d


DECALS = {"left": left, "right": right, "left_m16": left_m16, "right_m16": right_m16,
          "left_m16a2": left_m16a2, "right_m16a2": lambda: decal("right_m16"),
          "left_m733": left_m733, "kac": kac}
_made = {}


def decal(name):
    if name not in _made:
        _made[name] = DECALS[name]()
    return _made[name]


def names():
    return ["M4_MarkingsLeft", "M4_MarkingsRight", "M4_MarkingsLeftM16", "M4_MarkingsRightM16",
            "M4_MarkingsLeftM16A2", "M4_MarkingsLeftM733", "M4_MarkingsKAC"]
