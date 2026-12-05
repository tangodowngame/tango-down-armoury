import math

from mathutils import Matrix, Vector

from weapon_kit import mesh
from weapon_kit.scene import finish, part
from weapon_kit.union import union

from . import fitted, frame, sights, studied
from .frame import P, Y, Z, mm
from .shading import material
from .shape import along, profiled_ring

STEEL = material("Steel")
TOP = "Top_AKM"

BODY = [(362, 76), (710, 76), (710, 131), (640, 134), (450, 138), (385, 142), (362, 146)]
COVER_TOP = [(frame.GRIP_COL - studied.COVER_REAR_Y / frame.MM_PER_PX,
              frame.GRIP_ROW - studied.COVER_CROWN_Z / frame.MM_PER_PX),
             (672, frame.GRIP_ROW - studied.COVER_CROWN_Z / frame.MM_PER_PX)]
COVER_BOTTOM_ROW = 76
SIGHT_BLOCK = [(672, 32), (772, 34), (772, 72), (672, 72)]
LEAF = [(688, 22), (692, 22), (692, 27.1), (762, 29), (762, 33), (688, 33)]
LEAF_PIVOT = (758, 31)
TRIGGER_PIVOT = (frame.GRIP_COL - studied.TRIGGER_PIVOT_MM[0] / frame.MM_PER_PX,
                 frame.GRIP_ROW - studied.TRIGGER_PIVOT_MM[1] / frame.MM_PER_PX)
MAG_CATCH = [(549, 136), (559, 136), (558, 186), (551, 186)]
MAG_CATCH_PIVOT = (554, 139)
SELECTOR_BOSS = (frame.GRIP_COL - studied.SELECTOR_PIVOT_MM[0] / frame.MM_PER_PX,
                 frame.GRIP_ROW - studied.SELECTOR_PIVOT_MM[1] / frame.MM_PER_PX)
SELECTOR_EDGE = ((-39.5, 22.7), (-95.1, 32.9))
SELECTOR_TAB_ROOT = (-66.0, -90.0)
SELECTOR_PLATE_X = (-18.1, -19.94)
SELECTOR_TAB_OUT = 8.5
SELECTOR_TAB_DROOP = 20.0
SELECTOR_TAB_BEND = 1.2
SELECTOR_TAB_RAKE = (4.0, 3.0)

PORT = [(500, 76, 0), (578, 76, 0), (578, 52, 5.0), (670, 52, 0), (670, 81, 0), (500, 81, 0)]
PORT_DEPTH = mm(8.0)
WELL_HALF = 15.2
WELL_Y = (-190.3, -114.6)
WELL_Z = (-10.0, 41.0)
CHANNEL = [(392, 70), (467, 70), (467, 75), (392, 75)]
CHANNEL_DEPTH = mm(1.0)
COVER_RIBS = [((398, 56.5), (554, 59.5)), ((398, 61.5), (554, 64.5))]
RIB_PROUD = mm(1.2)
COVER_FOOT = (0.992, 1.0)

RIVETS = [(384.2, 85.8), (416.7, 103.3), (631.7, 109.2), (674.2, 85.8), (697.5, 85.8)]
RIVET_R = mm(2.4)
PINS = [(476.0, 122.0), (529.5, 114.7), (548.3, 117.6)]
PIN_R = mm(2.2)
HEAD_PROUD = mm(1.3)
DIMPLE = [(587.5, 102.5), (618.3, 102.5), (618.3, 115.0), (587.5, 115.0)]
DIMPLE_R = mm(4.5)
DIMPLE_PROUD = mm(1.2)


def _body(bm):
    mesh.slab(bm, [P(c, r) for c, r in BODY], -frame.RECEIVER_HALF, frame.RECEIVER_HALF,
              mm(1.0))


def cover_build(front_y=None):
    def build(bm):
        top = [P(c, r) for c, r in COVER_TOP]
        if front_y is not None:
            top[-1] = (front_y, top[-1][1])
        z0 = Z(COVER_BOTTOM_ROW)
        rings = []
        for y, z in top:
            k = max(0.02, min(1.0, ((z - z0) * 1000 - 1.5) / studied.COVER_DEPTHS[-1]))
            depths = tuple(d * k for d in studied.COVER_DEPTHS)
            rings.append(profiled_ring(y, frame.COVER_HALF, z0, z, studied.COVER_DOME,
                                       (1.0, 1.0, 1.0), COVER_FOOT,
                                       (depths, (0.5, 1.0)), (0.25, 0.5, 0.75)))
        mesh.loft(bm, rings)
    return build


def _well(bm):
    mesh.box(bm, (-mm(WELL_HALF), mm(WELL_Y[0]), mm(WELL_Z[0])),
             (mm(WELL_HALF), mm(WELL_Y[1]), mm(WELL_Z[1])))


def _body_cut(bm):
    _port(bm, frame.RECEIVER_HALF)
    _well(bm)


def _port(bm, half, depth=PORT_DEPTH):
    outline = mesh.fillet([P(c, r) + (mm(rad),) for c, r, rad in PORT], 0.0, 4)
    mesh.prism(bm, outline, -half - mm(10.0), -depth)


def _cover_cut(bm):
    _port(bm, frame.COVER_HALF)
    a, b = studied.COVER_SLOPE
    y0, y1 = -4.0, studied.COVER_REAR_Y + 5.0
    mesh.prism(bm, [(mm(y0), mm(a - b * y0)), (mm(y1), mm(a - b * y1)), (mm(y1), mm(95.0)),
                    (mm(y0), mm(95.0))], -frame.COVER_HALF - mm(5.0), frame.COVER_HALF + mm(5.0))
    g = mm(studied.BUTTON_WINDOW_GAP)
    half = mm(studied.BUTTON_HALF) + g
    ys = [mm(y) for y, _ in studied.BUTTON_PROFILE]
    zs = [mm(z) for _, z in studied.BUTTON_PROFILE]
    mesh.box(bm, (-half, min(ys) - mm(1.0), min(zs) - g), (half, mm(30.0), max(zs) + g))
    for s in (1, -1):
        x0, x1 = sorted((s * (frame.COVER_HALF - CHANNEL_DEPTH), s * (frame.COVER_HALF + mm(3))))
        mesh.prism(bm, [P(c, r) for c, r in CHANNEL], x0, x1)


def _crown(front_y=None):
    def build(bm):
        top = [P(c, r) for c, r in COVER_TOP]
        y_front = (front_y if front_y is not None else top[-1][0]) - mm(1.0)
        w, h, sink = mm(studied.COVER_BEAD_HALF), mm(studied.COVER_BEAD_HIGH), mm(0.5)
        taper = mm(studied.COVER_BEAD_TAPER)
        arc = [math.radians(a) for a in range(0, 181, 30)]

        def ring(y, k):
            z = along(top, y)
            pts = [(w * max(k, 0.2) * math.cos(a), y,
                    z - sink + (h * k + sink) * math.sin(a) - (1.0 - k) * mm(0.3)) for a in arc]
            return pts + [(0.0, y, z - sink - mm(0.3))]
        for rear, front in studied.COVER_BEAD_SEGMENTS:
            y0, y1 = mm(rear), max(mm(front), y_front + taper)
            if y1 >= y0 - taper:
                continue
            mesh.loft(bm, [ring(y0 + taper, 0.0), ring(y0, 1.0), ring(y1, 1.0),
                           ring(y1 - taper, 0.0)])
        for yc in studied.COVER_CROSS_RIBS:
            if mm(yc) - mm(studied.COVER_CROSS_RIB_WIDTH) < y_front:
                continue
            _cross_rib(bm, mm(yc), along(top, mm(yc)))
    return build


def _cross_rib(bm, yc, crown):
    half_w = mm(studied.COVER_CROSS_RIB_WIDTH) / 2
    h0, h1, xr = studied.COVER_CROSS_RIB_HIGH
    depth = studied.COVER_CROSS_RIB_DEPTH
    rows = (0.0,) + tuple(d for d in studied.COVER_DEPTHS if d < depth) + (depth,)
    ds = [depth - 0.5] + [(a + b) / 2 for a, b in zip(rows[-2::-1], rows[-3::-1])]
    side = [(frame.COVER_HALF * studied.cover_half(d), crown - mm(d)) for d in ds]
    path = [(-x, z) for x, z in side] + [(x, z) for x, z in reversed(side)]
    arc = [math.radians(a) for a in range(0, 181, 30)]
    rings = []
    for i, (x, z) in enumerate(path):
        (xa, za), (xb, zb) = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        n = math.hypot(xb - xa, zb - za)
        nx, nz = (zb - za) / n, -(xb - xa) / n
        if nz < 0:
            nx, nz = -nx, -nz
        end = i in (0, len(path) - 1)
        hh = -mm(0.3) if end else mm(h0 + (h1 - h0) * min(1.0, abs(x) * 1000 / xr))
        sink = mm(0.25)
        ring = [(x + nx * (-sink + (hh + sink) * math.sin(a)), yc + half_w * math.cos(a),
                 z + nz * (-sink + (hh + sink) * math.sin(a))) for a in arc]
        rings.append(ring + [(x - nx * (sink + mm(0.3)), yc, z - nz * (sink + mm(0.3)))])
    mesh.loft(bm, rings)


def finish_cover(ob, front_y=None):
    union(ob, _crown(front_y))
    return finish(ob, mm(0.5), segments=1, angle=35.0, cut=_cover_cut)


def cover_x(z):
    crown = Z(COVER_TOP[-1][1])
    return frame.COVER_HALF * studied.cover_half((crown - z) * 1000)


def _ribs(bm):
    for (c0, r0), (c1, r1) in COVER_RIBS:
        zt, zb = Z(r0), Z(r1)
        pb, pt = (cover_x(zb), zb), (cover_x(zt), zt)
        length = math.hypot(pt[0] - pb[0], pt[1] - pb[1])
        nx, nz = (pt[1] - pb[1]) / length, -(pt[0] - pb[0]) / length
        devs = [(cover_x(z) - pb[0]) * nx + (z - pb[1]) * nz
                for z in (zb + (zt - zb) * i / 40 for i in range(41))]
        out, sink = max(devs) + RIB_PROUD, min(devs) - mm(0.5)
        sec = [(pb[0] + nx * sink, pb[1] + nz * sink), (pb[0] + nx * out, pb[1] + nz * out),
               (pt[0] + nx * out, pt[1] + nz * out), (pt[0] + nx * sink, pt[1] + nz * sink)]
        for s in (1, -1):
            ring = [(s * x, z) for x, z in sec]
            mesh.extrude_y(bm, ring if s > 0 else ring[::-1], Y(c1), Y(c0))


def _button(bm):
    half = mm(studied.BUTTON_HALF)
    mesh.prism(bm, [(mm(y), mm(z)) for y, z in studied.BUTTON_PROFILE], -half, half)


def cover_button(name, collection, cover):
    button = part(name, collection, _button, STEEL, parent=cover)
    return finish(button, mm(0.2), segments=1)


def cover_ribs(name, collection, cover):
    ribs = part(name, collection, _ribs, STEEL, parent=cover)
    return finish(ribs, mm(0.3), segments=1)


def _head(bm, c, r, radius, x_wall):
    s = 1.0 if x_wall > 0 else -1.0
    y, z = P(c, r)
    h = HEAD_PROUD + mm(0.5)
    mesh.lathe(bm, [(0, radius), (h * 0.45, radius * 0.92), (h * 0.8, radius * 0.6), (h, 0.0)],
               (x_wall - s * mm(0.5), y, z), (s, 0, 0), 12)


def _detail(bm):
    for s in (1, -1):
        x = s * frame.RECEIVER_HALF
        for c, r in RIVETS:
            _head(bm, c, r, RIVET_R, x)
        for c, r in PINS:
            _head(bm, c, r, PIN_R, x)
        x0, x1 = sorted((s * (frame.RECEIVER_HALF - mm(1.0)), s * (frame.RECEIVER_HALF + DIMPLE_PROUD)))
        mesh.slab(bm, [P(c, r) + (DIMPLE_R,) for c, r in DIMPLE], x0, x1, mm(0.6))


def _sight_block(bm):
    half = mm(studied.SIGHT_BLOCK_HALF)
    (c0, r0), (c1, r1) = SIGHT_BLOCK[0], SIGHT_BLOCK[1]
    z0 = Z(SIGHT_BLOCK[2][1])
    rings = [profiled_ring(Y(c), half, z0, Z(r), studied.SIGHT_BLOCK_TOP, (1.0, 1.0, 1.0),
                           (0.99, 1.0), (studied.SIGHT_BLOCK_DEPTHS, (0.5, 1.0)),
                           (0.25, 0.5, 0.75)) for c, r in ((c0, r0), (c1, r1))]
    mesh.loft(bm, rings)
    yc = (Y(700) + Y(712)) / 2
    z0, z1 = Z(31), Z(24)
    mesh.box(bm, (-mm(studied.SLIDER_HALF), yc - mm(3.0), z0),
             (mm(studied.SLIDER_HALF), yc + mm(3.0), z1))
    r, h = mm(studied.SLIDER_BUTTON_R), mm(studied.SLIDER_BUTTON_HALF)
    length = 2 * h
    dome = [(0.0, 0.0), (mm(0.4), r * 0.72), (mm(1.1), r * 0.95), (mm(1.8), r)]
    prof = dome + [(length - t, rr) for t, rr in reversed(dome)]
    mesh.lathe(bm, prof, (-h, yc, (z0 + z1) / 2), (1, 0, 0), 16)


def _leaf(bm):
    mesh.prism(bm, [P(c, r) for c, r in LEAF], -mm(8.0), mm(8.0))


def _guard(bm):
    fitted.build_guard(bm)


def _trigger(bm):
    fitted.build(bm)


def _mag_catch(bm):
    mesh.slab(bm, [P(c, r) for c, r in MAG_CATCH], -mm(6.0), mm(6.0), mm(1.0))


SELECTOR_AT_REST = 12.0


def _selector(bm):
    y, z = P(*SELECTOR_BOSS)
    with mesh.transformed(bm, mesh.about((0.0, y, z), (1, 0, 0), SELECTOR_AT_REST)):
        fitted.build_selector(bm)
        with mesh.material(1):
            _selector_tab(bm)


SELECTOR_RELIEF_CLEAR = 0.6


def _selector_relief(bm):
    y, z = P(*PINS[1])
    x = -frame.RECEIVER_HALF
    mesh.cylinder(bm, (x + mm(1.0), y, z), (x - mm(2.5), y, z),
                  PIN_R + mm(SELECTOR_RELIEF_CLEAR), 12)


def _selector_tab(bm):
    (y0, z0), (y1, z1) = SELECTOR_EDGE
    along = Vector((0.0, y1 - y0, z1 - z0)).normalized()
    down = Vector((0.0, -along.z, along.y))
    if down.z > 0:
        down = -down
    out = Vector((-1.0, 0.0, 0.0))
    xi, xo = (mm(v) for v in SELECTOR_PLATE_X)
    half = (xi - xo) / 2
    r = mm(SELECTOR_TAB_BEND)
    droop = math.radians(SELECTOR_TAB_DROOP)
    line = [(0.0, 0.0), (0.0, mm(0.8))]
    for k in (1, 2):
        th = (math.pi / 2 - droop) * k / 2
        line.append((r - r * math.cos(th), mm(0.8) + r * math.sin(th)))
    s3, q3 = line[-1]
    reach = mm(SELECTOR_TAB_OUT) + half - s3
    line.append((s3 + reach, q3 + reach * math.tan(droop)))
    section = mesh.strip(line, 2 * half)
    t = [(y - y0) / (y1 - y0) for y in SELECTOR_TAB_ROOT]
    start = Vector((0.0, mm(y0), mm(z0)))
    span = Vector((0.0, mm(y1 - y0), mm(z1 - z0))).length
    u0, u1 = t[0] * span, t[1] * span
    origin = start + Vector((xi - half, 0.0, 0.0))
    made = set(bm.verts)
    mesh.prism(bm, section, u0, u1)
    rake_rear, rake_front = mm(SELECTOR_TAB_RAKE[0]), mm(SELECTOR_TAB_RAKE[1])
    lean = mm(SELECTOR_TAB_OUT)
    for v in [v for v in bm.verts if v not in made]:
        u, so, qd = v.co
        f = max(0.0, min(1.0, (so - half) / lean))
        u -= (rake_rear if abs(u - u0) < abs(u - u1) else rake_front) * f
        v.co = origin + along * u + out * so + down * qd
    bm.normal_update()
    weight = bm.edges.layers.float.get("bevel_weight_edge") or \
        bm.edges.layers.float.new("bevel_weight_edge")
    for e in {e for v in bm.verts if v not in made for e in v.link_edges}:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(50.0):
            e[weight] = 1.0


def _carrier(bm):
    lo = P(495, 78)
    hi = P(705, 53)
    mesh.box(bm, (-mm(10.0), hi[0], lo[1]), (mm(10.0), lo[0], hi[1]))
    z0, z1 = (mm(v) for v in studied.HANDLE_Z)
    plan = [(mm(x), mm(y)) for x, y in studied.HANDLE_PLAN]
    with mesh.transformed(bm, Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))):
        mesh.prism(bm, plan, z0, z1)


def build():
    body = part("AKM_Receiver", "Base", _body, STEEL)
    finish(body, mm(0.6), segments=1, cut=_body_cut)
    detail = part("AKM_ReceiverDetail", "Base", _detail, STEEL, parent=body)
    finish(detail, mm(0.3), segments=1, angle=50.0)
    cover = part("AKM_TopCover", TOP, cover_build(), STEEL, parent=body)
    finish_cover(cover)
    cover_ribs("AKM_TopCoverRibs", TOP, cover)
    cover_button("AKM_CoverButton", TOP, cover)
    block = part("AKM_RearSight", TOP, _sight_block, STEEL, parent=body)
    finish(block, mm(0.4), segments=1)
    leaf = part("AKM_RearSightLeaf", TOP, _leaf, STEEL, parent=block,
                origin=(0.0,) + P(*LEAF_PIVOT))
    finish(leaf, mm(0.3), segments=1,
           cut=sights.notch(Y(LEAF[0][0]), Y(LEAF[1][0]), Z(LEAF[0][1])))
    guard = part("AKM_TriggerGuard", "Base", _guard, STEEL, parent=body)
    finish(guard, mm(0.3), segments=1)
    trig = part("AKM_Trigger", "Base", _trigger, STEEL, parent=body,
                origin=(0.0,) + P(*TRIGGER_PIVOT))
    finish(trig, mm(0.3), segments=1)
    catch = part("AKM_MagCatch", "Base", _mag_catch, STEEL, parent=body,
                 origin=(0.0,) + P(*MAG_CATCH_PIVOT))
    finish(catch, mm(0.3), segments=1)
    sel = part("AKM_Selector", "Base", _selector, [STEEL, material("Knurl")], parent=body,
               origin=(-frame.RECEIVER_HALF,) + P(*SELECTOR_BOSS))
    finish(sel, mm(0.3), segments=1, cut=_selector_relief)
    sel.modifiers["Bevel"].limit_method = "WEIGHT"
    sel.modifiers["Cut"].use_self = False
    carrier = part("AKM_BoltCarrier", "Base", _carrier, STEEL, parent=body,
                   origin=(0.0, Y(495), Z(64)))
    finish(carrier, mm(0.4), segments=1)
    return body
