import math

from weapon_kit import mesh
from weapon_kit.scene import finish, part

from . import frame
from .frame import mm

COLLECTION = "Stock_A2"
OVERALL = mm(1000.0)
FRONT_Y = frame.RECEIVER_REAR_Y + mm(0.1)
BUTT_Y = frame.MUZZLE_Y - mm(139.7) + OVERALL
LENGTH = BUTT_Y - FRONT_Y
PLATE = mm(10.6)
RAKE = mm(8.0)
TOP = mm(17.6)
TOE = mm(-107.0)
N_TOP, N_BOTTOM = 20, 20
SETBACK = mm(2.2)
SETBACK_Z = mm(-12.0)

# distance from the receiver over the length, underside below the bore, half width above and
# below, height of the rounded top and of the rounded underside
STATIONS = [
    (0.000, 33.8, 17.6, 16.4, 17.6, 10.0),
    (0.040, 35.8, 17.6, 16.5, 17.6, 10.5),
    (0.115, 39.6, 17.6, 16.7, 17.6, 11.0),
    (0.200, 43.6, 17.6, 16.9, 17.6, 11.5),
    (0.270, 47.8, 17.6, 17.1, 17.6, 12.0),
    (0.340, 53.4, 17.6, 17.3, 17.4, 12.3),
    (0.420, 60.4, 17.6, 17.6, 17.2, 12.6),
    (0.600, 77.2, 17.7, 18.2, 16.8, 13.0),
    (0.780, 93.0, 17.8, 18.7, 16.4, 13.0),
    (0.900, 102.2, 17.9, 19.0, 16.0, 12.5),
]


def _section(top, bottom, half_top, half_bottom, h_top, h_bottom):
    pts = []
    for i in range(N_TOP + 1):
        a = math.pi * i / N_TOP
        pts.append((half_top * math.cos(a), top - h_top + h_top * math.sin(a)))
    for i in range(N_BOTTOM + 1):
        a = math.pi + math.pi * i / N_BOTTOM
        c, s = math.cos(a), math.sin(a)
        k = 0.8
        pts.append((half_bottom * math.copysign(abs(c) ** k, c),
                    bottom + h_bottom + h_bottom * math.copysign(abs(s) ** k, s)))
    return pts


def _ring(y, sec, rake):
    return [(x, y - rake * (TOP - z) / (TOP - TOE), frame.BORE_Z + z) for x, z in sec]


def _butt(inset=0.0):
    return _section(TOP - inset, TOE + inset, mm(17.9) - inset, mm(19.0) - inset,
                    mm(15.6) - inset, mm(12.0) - inset)


def _body(bm):
    rings = []
    for d, *rest in STATIONS:
        bottom, ht, hb, rt, rb = (mm(v) for v in rest)
        f = max(0.0, (d - 0.5) / 0.4)
        rings.append(_ring(FRONT_Y + d * LENGTH, _section(TOP, -bottom, ht, hb, rt, rb),
                           RAKE * min(1.0, f)))
    end = BUTT_Y - PLATE
    rings += [_ring(end - mm(0.6), _butt(), RAKE), _ring(end, _butt(mm(0.6)), RAKE)]
    mesh.loft(bm, rings)


def _setback(bm):
    mesh.box(bm, (-mm(30), FRONT_Y - mm(5), frame.BORE_Z + SETBACK_Z),
             (mm(30), FRONT_Y + SETBACK, frame.BORE_Z + mm(30)))


def _plate(bm):
    y0, y1 = BUTT_Y - PLATE, BUTT_Y
    rings = [_ring(y0, _butt(mm(0.6)), RAKE), _ring(y0 + mm(0.6), _butt(), RAKE)]
    r = mm(3.0)
    for k in range(4):
        a = math.pi / 2 * k / 3
        rings.append(_ring(y1 - r + r * math.sin(a), _butt(r * (1 - math.cos(a))), RAKE))
    mesh.loft(bm, rings)


def _on_plate(z, back=0.0):
    return BUTT_Y - RAKE * (TOP - z) / (TOP - TOE) - back


DOOR = (mm(-83.0), mm(-21.0), mm(11.0))
SCREW_Z = mm(-3.0)
LATCH_Z = mm(-28.0)


def _plate_cuts(bm):
    z0, z1, half = DOOR
    lean = math.atan2(RAKE, TOP - TOE)

    def frame_of(grow, depth):
        pts = mesh.rounded_rect(0.0, half + grow, z0 - grow, z1 + grow, mm(3.0) + grow,
                                mm(5.0) + grow, corner=4)
        return [(x, _on_plate(z, depth), frame.BORE_Z + z) for x, _, z in pts]
    outer, inner = mm(0.5), -mm(0.5)
    rows = [frame_of(outer, -mm(2.0)), frame_of(outer, mm(1.6)), frame_of(inner, mm(1.6)),
            frame_of(inner, -mm(2.0))]
    vs = [[bm.verts.new(p) for p in row] for row in rows]
    n = len(rows[0])
    for a, b in zip(vs, vs[1:] + vs[:1]):
        for i in range(n):
            j = (i + 1) % n
            mesh._face(bm, (a[i], a[j], b[j], b[i]))
    axis = (0.0, math.cos(lean), -math.sin(lean))
    for z, r, depth in ((SCREW_Z, mm(5.2), mm(2.2)), (LATCH_Z, mm(3.6), mm(1.8))):
        c = (0.0, _on_plate(z, depth), frame.BORE_Z + z)
        mesh.lathe(bm, [(0, r), (mm(6), r)], c, axis, 20)


def _hardware(bm):
    lean = math.atan2(RAKE, TOP - TOE)
    axis = (0.0, math.cos(lean), -math.sin(lean))
    c = (0.0, _on_plate(SCREW_Z, mm(4.0)), frame.BORE_Z + SCREW_Z)
    mesh.lathe(bm, [(0, mm(4.6)), (mm(2.4), mm(4.6)), (mm(3.0), mm(3.8))], c, axis, 20)
    c = (0.0, _on_plate(LATCH_Z, mm(4.0)), frame.BORE_Z + LATCH_Z)
    mesh.lathe(bm, [(0, mm(3.0)), (mm(3.0), mm(3.0)), (mm(3.4), mm(2.6))], c, axis, 16)


def _screw_slot(bm):
    y = _on_plate(SCREW_Z)
    z = frame.BORE_Z + SCREW_Z
    mesh.box(bm, (-mm(6), y - mm(1.9), z - mm(0.6)), (mm(6), y + mm(3), z + mm(0.6)))


SWIVEL_BACK = mm(28.0)
LOOP = [(mm(2.5), 0.0), (mm(5.0), 0.0, mm(3)), (mm(16.5), mm(-7.0), mm(4)),
        (mm(16.5), mm(-23.0), mm(4)), (-mm(16.5), mm(-23.0), mm(4)),
        (-mm(16.5), mm(-7.0), mm(4)), (-mm(5.0), 0.0, mm(3)), (-mm(2.5), 0.0)]
LOOP_LEAN = 38.0


def _underside(y):
    d = (y - FRONT_Y) / LENGTH
    line = [(s[0], s[1]) for s in STATIONS] + [(1.0 - PLATE / LENGTH, -TOE * 1000)]
    for (d0, b0), (d1, b1) in zip(line, line[1:]):
        if d <= d1:
            return frame.BORE_Z - mm(b0 + (b1 - b0) * (d - d0) / (d1 - d0))
    return frame.BORE_Z + TOE


def _swivel(bm):
    y = BUTT_Y - RAKE - SWIVEL_BACK
    z = _underside(y + mm(4)) - mm(4.2)
    slope = mesh.about((0, y, z), (1, 0, 0), -18.0)
    with mesh.transformed(bm, slope):
        mesh.slab(bm, mesh.fillet([(y - mm(8), z + mm(1.8)), (y + mm(8), z + mm(1.8)),
                                   (y + mm(8), z + mm(8)), (y - mm(8), z + mm(8))], mm(1.0), 2),
                  -mm(5.5), mm(5.5), mm(0.8))
        mesh.slab(bm, mesh.fillet([(y - mm(3.6), z - mm(3.4)), (y + mm(3.6), z - mm(3.4)),
                                   (y + mm(4.4), z + mm(4)), (y - mm(4.4), z + mm(4))],
                                  mm(2.4), 3), -mm(4.0), mm(4.0), mm(0.6))
    path = mesh.fillet([(p[0], p[1], p[2] if len(p) > 2 else 0.0) for p in LOOP], 0.0, 3,
                       closed=False)
    with mesh.transformed(bm, mesh.about((0, y, z), (1, 0, 0), -LOOP_LEAN)):
        mesh.sweep(bm, [(x, y, z + v) for x, v in path], mm(1.6), 8)


def build():
    body = part("M16_Stock", COLLECTION, _body, "M4_Polymer",
                origin=(0.0, frame.RECEIVER_REAR_Y, frame.BORE_Z))
    finish(body, mm(0.5), segments=1, angle=50, cut=_setback)
    plate = part("M16_ButtPlate", COLLECTION, _plate, "M4_Polymer", parent=body,
                 origin=(0.0, BUTT_Y, frame.BORE_Z))
    finish(plate, mm(0.2), segments=1, angle=60, cut=_plate_cuts)
    hw = part("M16_ButtScrews", COLLECTION, _hardware, "M4_Steel", parent=body,
              origin=(0.0, BUTT_Y, frame.BORE_Z))
    finish(hw, mm(0.2), segments=1, angle=60, cut=_screw_slot)
    sw = part("M16_SlingSwivel", COLLECTION, _swivel, "M4_Steel", parent=body,
              origin=(0.0, BUTT_Y - RAKE - SWIVEL_BACK, frame.BORE_Z + TOE))
    finish(sw, mm(0.2), segments=1, angle=60)
    for ob in (body, plate, hw, sw):
        ob.modifiers.remove(ob.modifiers["Bevel"])
    return body
