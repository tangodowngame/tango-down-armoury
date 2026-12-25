"""The PSO-1, the Soviet 4x24 sight, on its clamp for a side rail.

Its side views are traced from pictures of both sides, at the scale of the SVD it stands on. No
picture shows it from the front or above, so how far its parts stand out is judged.

Origin: the middle of the rail's outer face, at the middle of the clamp. The rail is on the gun's
left; `rail` builds one that fits. The optical axis runs along +Y through AXIS, and lies AXIS_IN
towards the gun from the rail's face.
"""
import math

from mathutils import Vector

from weapon_kit import mesh
from weapon_kit.scene import finish
from weapon_kit.settle import settle

from .placing import fitted
from .pso1_frame import AXIS, AXIS_IN, AXIS_UP, FRONT, left, right
from .shading import material

mm = mesh.mm_

RAIL_OUT = mm(6.5)  # the rail's outer face from the gun's side
NECK, EDGE, JAW = 5.0, 8.0, 11.0  # half heights of the rail's neck and edge and of the clamp, in mm
SEGS = 20
HOOD_DROP = mm(1.4)
# (mm from the front rim, radius in mm)
OBJECTIVE = [(28.0, 0.0), (28.0, 12.2), (0.4, 14.0), (0.0, 15.2), (1.0, 15.9), (62.4, 15.9), (63.4, 15.1),
             (66.0, 15.5), (105.4, 15.5), (105.4, 0.0)]
TUBE = [(104.6, 0.0), (104.6, 19.4), (105.5, 20.3), (163.6, 20.3), (164.8, 19.4),
        (166.0, 20.3), (168.8, 20.3), (169.8, 19.0), (171.0, 12.2), (174.5, 10.75), (200.0, 10.75),
        (229.6, 14.0), (230.2, 16.9), (239.8, 16.9), (240.2, 18.3), (245.0, 18.3), (245.0, 0.0)]
CUP = [(243.0, 0.0), (243.0, 18.6), (243.8, 19.6), (262.6, 19.6), (264.4, 17.9), (303.4, 17.3),
       (306.0, 15.4), (310.6, 18.2), (315.0, 15.4), (319.6, 18.4), (323.4, 16.4), 
       (331.0, 23.6), (330.0, 21.6), (324.6, 14.6), (254.0, 14.6), (254.0, 0.0)]
SADDLE = ((80.0, 15.0), (83.5, 17.9), (107.6, 17.9))

ARMS = (17.6, 24.6)  # the arms' faces, in mm to the left of the optical axis
BASE = [(520, 372, 0), (520, 470, 0), (640, 470, 0), (662, 432, 3), (946, 432, 3), (962, 470, 0),
        (1058, 470, 0), (1058, 372, 0)]
FRONT_ARM = [(520, 430, 0), (650, 430, 0), (650, 842, 0), (560, 836, 12), (508, 800, 8), (508, 640, 0)]
REAR_ARM = [(966, 415, 3), (1064, 415, 3), (1062, 620, 0), (1052, 772, 2), (984, 842, 2), (940, 842, 0),
            (940, 700, 0), (962, 560, 20)]
SHOE = [(560, 730, 0), (1000, 730, 0), (1052, 772, 0), (984, 842, 0), (930, 850, 0), (806, 852, 0),
        (640, 834, 0), (560, 836, 0)]
SWITCH_BOX = [(496, 462, 1.6), (657, 462, 1.6), (657, 652, 1.6), (496, 652, 1.6)]
CLAMP = [(802, 732, 1), (930, 732, 1), (930, 860, 1), (802, 860, 1)]
CONTACT = [(655, 552, 0), (740, 550, 5), (764, 585, 6), (764, 612, 6), (740, 642, 5), (655, 640, 0)]
RIBS = (570, 644, 966, 1046)
JAWS = {1: ((516, 648), (944, 1046)), -1: ((566, 980),)}
SCREWS = ((602, 733), (602, 784), (990, 733), (990, 804))
BATTERY = (AXIS[0] + mm(23.5), AXIS_UP - mm(36.4))
BATTERY_R = mm(13.2)
LAMP = (AXIS[0] + mm(6.6), right(1012, 0)[0])
DIAL_Y = right(945, 0)[0]


def _left(points):
    return [(*left(x, y), mm(r)) for x, y, r in points]


def rail(bm, side, y0, y1, z):
    """A rail for the clamp: `side` is the gun's left face."""
    lip, out = side + RAIL_OUT - mm(3.0), side + RAIL_OUT
    sec = [(side - mm(1), -mm(NECK + 0.4)), (side + mm(2.4), -mm(NECK + 0.4)), (side + mm(2.4), -mm(NECK)),
           (lip - mm(0.6), -mm(NECK)), (lip, -mm(EDGE)), (out, -mm(EDGE))]
    mesh.extrude_y(bm, [(x, z + h) for x, h in sec] + [(x, z - h) for x, h in reversed(sec)], y0, y1)


def _turned(bm, line, drop=0.0, segs=SEGS):
    t0 = line[0][0]
    return mesh.lathe(bm, [(mm(t - t0), mm(r)) for t, r in line],
                      (AXIS[0], FRONT + mm(t0), AXIS[1] - drop), (0, 1, 0), segs)


def _slab(bm, points, x0, x1, r=0.0):
    """x is in mm to the left of the optical axis."""
    mesh.slab(bm, points, *sorted((AXIS[0] + mm(x0), AXIS[0] + mm(x1))), mm(r), steps=1, segs=2)


def _screw(bm, at, axis, r, high, segs=6):
    mesh.lathe(bm, [(-mm(0.6), mm(r)), (mm(high), mm(r * 0.8))], at, axis, segs)


def _body(bm):
    _turned(bm, OBJECTIVE, HOOD_DROP)
    _turned(bm, TUBE)
    with mesh.material(1):
        _turned(bm, [(26.0, 0.0), (26.6, 7.5), (28.2, 12.6)], HOOD_DROP, 16)
    # the prism-shaped housing in front of the dials
    mesh.loft(bm, [[(AXIS[0] + mm(x), FRONT + mm(t), AXIS[1] + mm(z)) for x, z in
                    ((-9.5, 0), (9.5, 0), (12.5, high * 0.5), (8.6, high - 1.2), (6.0, high),
                     (-6.0, high), (-8.6, high - 1.2), (-12.5, high * 0.5))] for t, high in SADDLE])
    y, z = right(1084, 160)
    mesh.cylinder(bm, (AXIS[0] - mm(18.6), y, z), (AXIS[0] + mm(18.6), y, z), mm(3.6), 10)
    _seats(bm)


def _seats(bm):
    """Flat seats for the two dials, and the plate opposite the side one."""
    y0, y1 = right(1055, 0)[0], right(836, 0)[0]
    x, top = AXIS[0], AXIS_UP + mm(22.4)
    mesh.box(bm, (x - mm(13.0), y0, AXIS_UP + mm(12)), (x + mm(13.0), y1, top))
    mesh.box(bm, (x - mm(22.0), y0, AXIS_UP - mm(9.8)), (x - mm(10), y1, AXIS_UP + mm(9.4)))
    mesh.lathe(bm, [(0, mm(12.6)), (mm(3.0), mm(12.6))], (x, DIAL_Y, AXIS_UP + mm(20.6)), (0, 0, 1), 16)
    for a in (-1, 1):
        for b in (-1, 1):
            _screw(bm, (x - mm(22), DIAL_Y + a * mm(14.0), AXIS_UP + b * mm(6.6)), (-1, 0, 0), 1.9, 1.5)
            _screw(bm, (x + b * mm(8.8), DIAL_Y + a * mm(14.8), top), (0, 0, 1), 1.7, 1.5)
    _slab(bm, _left([(806, 308, 0), (874, 308, 0), (874, 440, 0), (806, 440, 0)]), 13, 22.0)
    _slab(bm, _left([(870, 316, 0), (930, 316, 3), (930, 346, 3), (870, 346, 0)]), 13, 20.8)
    _screw(bm, (x + mm(20.8), *left(921, 331)), (1, 0, 0), 3.8, 2.8, 12)


def _mount(bm):
    """The base under the tube, two arms down the gun's side and the shoe that grips the rail."""
    face = AXIS_IN / mm(1)
    _slab(bm, _left(BASE), 3.0, 18.7)
    for x in RIBS:
        _slab(bm, _left([(x - 6, 366, 0), (x + 6, 366, 0), (x + 6, 466, 0), (x - 6, 466, 0)]), 12, 19.9)
    _slab(bm, _left(FRONT_ARM), *ARMS)
    _slab(bm, _left(REAR_ARM), *ARMS)
    _slab(bm, _left(SHOE), face + 1.6, ARMS[1] + 1.1)
    _slab(bm, _left(SWITCH_BOX), 14.0, ARMS[1] + 5.0, 1.0)
    _slab(bm, _left(CLAMP), face + 2.8, ARMS[1] + 5.4)
    _slab(bm, _left(CONTACT), 19.0, 21.6)
    for side, spans in JAWS.items():
        jaw = [(face - 6.0, 5.6), (face - 6.0, JAW), (face + 1.8, JAW), (face + 1.8, EDGE + 0.5),
               (face - 3.0, EDGE + 0.5), (face - 3.6, 5.6)]
        for a, b in spans:
            mesh.extrude_y(bm, [(AXIS[0] + mm(x), side * mm(z)) for x, z in jaw], left(a, 0)[0], left(b, 0)[0])
    y0, y1 = right(824, 0)[0], right(700, 0)[0]
    mesh.cylinder(bm, (BATTERY[0], y0, BATTERY[1]), (BATTERY[0], y1, BATTERY[1]), BATTERY_R, 16)
    mesh.lathe(bm, [(0, mm(5.4)), (mm(9.0), mm(5.4)), (mm(9.5), mm(6.4)), (mm(16.4), mm(6.4))],
               (*LAMP, AXIS_UP - mm(18.4)), (0, 0, -1), 10)


def _mount_cuts(bm):
    for at in ((724, 574), (724, 618), (746, 596)):
        y, z = left(*at)
        mesh.cylinder(bm, (AXIS[0] + mm(17), y, z), (AXIS[0] + mm(23.4), y, z), mm(1.7), 6)


def _knob(bm, centre, axis, line, segs=18):
    mesh.lathe(bm, [(mm(t), mm(r)) for t, r in line], centre, axis, segs)


def _dials(bm):
    """The range drum on top and the windage drum on the right; their knurling is in the finish."""
    _knob(bm, (AXIS[0], DIAL_Y, AXIS_UP + mm(23.4)), (0, 0, 1),
          [(0, 11.4), (7.2, 11.4), (7.8, 10.9), (8.4, 11.8), (11.0, 11.8), (11.6, 11.1)])
    x = AXIS[0] - mm(21.6)
    _knob(bm, (x, DIAL_Y, AXIS_UP), (-1, 0, 0), [(0, 11.0), (6.6, 11.0), (7.2, 11.4), (9.8, 11.4), (10.5, 10.7)])
    for k in (-1, 1):
        _screw(bm, (x - mm(10.5), DIAL_Y, AXIS_UP + k * mm(6.8)), (-1, 0, 0), 2.3, 1.6, 10)


def _fittings(bm):
    """Brass screws, the caps of the battery and the lamp, and the clamp's lever."""
    face = AXIS[0] + mm(ARMS[1])
    for at in SCREWS:
        _screw(bm, (face + (mm(1.1) if at[1] > 720 else 0.0), *left(*at)), (1, 0, 0), 3.5, 1.7, 10)
    _screw(bm, (*LAMP, AXIS_UP - mm(34.6)), (0, 0, -1), 3.5, 5.0, 10)
    y, neck = right(702, 0)[0], BATTERY_R - mm(1.4)
    mesh.cylinder(bm, (BATTERY[0], y, BATTERY[1]), (BATTERY[0], y + mm(5.2), BATTERY[1]), neck, 16)
    with mesh.material(1):
        r, b = BATTERY_R, right(671, 0)[0]
        mesh.lathe(bm, [(0, r), (mm(9.4), r), (mm(9.8), r + mm(1.2)), (mm(17.0), r + mm(1.2)), (mm(18.0), r)],
                   (BATTERY[0], b, BATTERY[1]), (0, 1, 0), 16)
    with mesh.material(2):
        _lever(bm)


def _lever(bm):
    """It lies along the clamp's top, its end turned down for the thumb."""
    y, z = left(856, 700)
    end = left(664, 0)[0]
    x = AXIS[0] + mm(ARMS[1] + 0.6)
    _screw(bm, (x, y, left(0, 733)[1]), (0, 0, 1), 4.0, 7.4, 12)
    z0 = left(0, 716)[1]
    arm = [(x + mm(3.2), y + mm(3)), (x + mm(3.2), y - mm(8)), (x + mm(5.6), end + mm(5)), (x + mm(5.6), end),
           (x - mm(1.8), end), (x - mm(3.2), y - mm(6)), (x - mm(3.2), y + mm(3))]
    ends = [[bm.verts.new((px, py, z0 + dz - (mm(3.0) if py < y - mm(10) else 0.0))) for px, py in arm]
            for dz in (0.0, mm(1.8))]
    mesh._face(bm, ends[0][::-1])
    mesh._face(bm, ends[1])
    for i in range(len(arm)):
        j = (i + 1) % len(arm)
        mesh._face(bm, (ends[0][i], ends[0][j], ends[1][j], ends[1][i]))
    tab = _left([(681, 732, 0), (744, 732, 0), (748, 800, 5), (736, 822, 5), (706, 822, 5), (692, 790, 5)])
    _slab(bm, tab, ARMS[1] + 4.6, ARMS[1] + 6.4)


def _cup(bm):
    """The rubber eyecup; its lip leans back at the temple."""
    rings = _turned(bm, CUP, segs=24)
    for (t, _), ring in zip(CUP, rings):
        if t > 323.5 and len(ring) > 1:
            for v in ring:
                d = Vector((v.co.x - AXIS[0], v.co.z - AXIS[1])).normalized()
                v.co.y += mm(3.4) * (0.5 + 0.5 * d.dot(Vector((0.94, -0.34)))) * (t - 323.0) / 8.0
    with mesh.material(1):
        _turned(bm, [(253.4, 13.0), (255.2, 8.0), (255.8, 0.0)], segs=16)


def _creased(ob, angle):
    finish(ob, mm(0.2), segments=1, angle=179)
    ob.modifiers.remove(ob.modifiers["Bevel"])
    ob.data.set_sharp_from_angle(angle=math.radians(angle))
    return ob


def place(collection, prefix, at, parent=None):
    enamel, lens = material("ScopeEnamel"), material("Lens")

    def fit(name, build, mats, on):
        return fitted(prefix + "_PSO1" + name, collection, build, mats, at, on)
    mount = fit("Mount", _mount, enamel, parent)
    finish(mount, mm(0.4), segments=1, angle=179, cut=_mount_cuts)
    settle(mount, mm(0.12), 40)
    _creased(fit("", _body, [enamel, lens], mount), 40)
    _creased(fit("Dials", _dials, material("Dial"), mount), 35)
    _creased(fit("Fittings", _fittings, [material("ScopeBrass"), enamel, material("ScopeSteel")], mount), 35)
    _creased(fit("Eyecup", _cup, [material("ScopeRubber"), lens], mount), 62)
    return mount
