import argparse
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'lib')))
import kit_common as kc

kc.ITEM_DIR = os.path.dirname(os.path.abspath(__file__))

NAME = "goggles"

# Proportions measured from the CC0 wz.2005 helmet goggles by miloko73 (helm_wz2005.fbx,
# https://sketchfab.com/miloko73, read 9 Dec), levelled by 28.6 degrees; measured, not copied.
# Level frame below: mm, x right, h up (0 at the reference's origin), plan radius about a centre
# CYL_C ahead of the head centre. The lens is a vertical cylinder of radius LENS_R (straight columns).
LENS_R, LENS_T = 114.0, 2.0
CYL_C = 20.4
FRAME_FRONT, FRAME_BACK = 117.8, 110.3
FOAM_BACK = FRAME_BACK - 8.0
LENS_MID = -16.8
LENS_HALF_X = 89.0
FRAME_HALF_X = 101.6
INSET = 2.5
LENS_TOP = 15.0
LENS_BASE = ((0, -48.4), (31, -48.6), (45, -48.0), (57, -46.0), (73, -42.0), (87, -39.0), (89.5, -38.6))
NOSE_HALF, NOSE_DEPTH = 33.0, 37.0
FRAME_BASE = ((0, -52.6), (30, -52.4), (60, -52.0), (75, -47.5), (90, -42.0), (101.6, -38.5), (105, -38.0))
FRAME_NOSE_HALF, FRAME_NOSE_DEPTH = 38.0, 35.0
K_LOW, K_HIGH = 36, 96

HEAD_X, HEAD_Z = 80.0, 100.0
STRAP_W, STRAP_T = 32.3, 5.3
STRAP_Y = -10.0 - LENS_MID
SLOT = (34.5, 6.5)
SLIDE_AT = 95.0
BACK_Z = 108.5
LOGO_AT = 40.0
LOGO_HALF = 16.0
LOGO_PX = 6.0
LOGO_U0 = 820.0
# Original procedural camo: layers of (colour, blotch size mm, threshold, seed) over the fabric colour,
# soft blend width in noise units, pixel grid in mm (0 = none). Every pattern repeats exactly every
# CAMO_PERIOD mm along the strap, so the low strap can still tile.
CAMO_PERIOD = 96.0
SNOW_CAMO = ([("#c8cacb", 14.0, 0.53, 1.0), ("#b3bec8", 10.0, 0.58, 2.0)], 0.0, 0.08)
# The game's US Woodland (M81): the camo library's swatch (tango-down-assets materials/camo/woodland.png,
# colours per materials/camo.yaml), sampled along the strap at real scale: one swatch = 0.6 m of fabric.
# textures/camo_woodland_m81.png is a copy of tango-down-assets materials/camo/woodland.png (unchanged),
# kept here because the bake samples it.
WOODLAND_M81 = ("image", os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures", "camo_woodland_m81.png"), 0.6)
# Colourways: strap fabric, strap camo (or None), logo ink (light on dark straps, dark on light ones),
# frame body and slides (matte moulded plastic). Foam and lens are the same on every variant.
# The bake shares the normal/ORM set and swaps one base-colour map per variant.
VARIANTS = {
    "black": ("#1d1d1e", None, "#d9d1bb", "#1b1c1d", "#161616"),
    "grey": ("#7a7c7d", None, "#2b2a27", "#4a4d50", "#161616"),
    "od": ("#4b5233", None, "#d9d1bb", "#3b4128", "#161616"),
    "desert": ("#a88c63", None, "#3a3026", "#86704f", "#161616"),
    "navy": ("#1e2840", None, "#d9d1bb", "#1b1c1d", "#161616"),
    "ranger": ("#3a4233", None, "#d9d1bb", "#353d2f", "#161616"),
    "snow": ("#e6e6e2", SNOW_CAMO, "#2b2d30", "#dedcd5", "#e4e3de"),
    "woodland": ("#2d341f", WOODLAND_M81, "#cfc8b0", "#454b2e", "#161616"),
}


def gm(p):
    return kc.game(p[0] / 1000.0, p[1] / 1000.0, p[2] / 1000.0)


def interp(table, x):
    x = abs(x)
    for (x0, y0), (x1, y1) in zip(table, table[1:]):
        if x <= x1:
            u = (x - x0) / (x1 - x0)
            u = u * u * (3 - 2 * u)
            return y0 + (y1 - y0) * u
    return table[-1][1]


def notch(x, half, depth):
    return depth * 0.5 * (1.0 + math.cos(math.pi * x / half)) if abs(x) < half else 0.0


# Owner's trim (9 Dec): the whole visor a tad lower (heights scaled by V_SCALE about the lens middle,
# 74 -> 69 mm) and the top bar sloping down towards the ends (TOP_SLOPE at the end, half of it on the
# bottom bar) so the ends clear the helmet's ear cut.
V_SCALE = 0.93
TOP_SLOPE = 4.0


def vs(h):
    return LENS_MID + (h - LENS_MID) * V_SCALE


def slope(x):
    u = min(max((abs(x) - 40.0) / (FRAME_HALF_X - 40.0), 0.0), 1.0)
    return TOP_SLOPE * u * u * (3 - 2 * u)


def lens_top(x):
    return vs(LENS_TOP) - slope(x)


def lens_bottom(x):
    return vs(interp(LENS_BASE, x) + notch(x, NOSE_HALF, NOSE_DEPTH)) - 0.5 * slope(x)


END_SIDE_R, END_PLAN_R, END_TAPER = 6.0, 5.0, 0.5


def fillet(x, radius):
    """How far a quarter-circle fillet of this radius pulls an edge in, at x from the frame end."""
    a = min(max(abs(x) - (FRAME_HALF_X - radius), 0.0), radius)
    return radius - math.sqrt(radius * radius - a * a)


def end_pull(x):
    """Top and bottom bars curve into the frame end (side-view fillet) and taper towards the strap slot."""
    u = min(max((abs(x) - 80.0) / (FRAME_HALF_X - 80.0), 0.0), 1.0)
    return fillet(x, END_SIDE_R) + END_TAPER * u * u


def frame_top(x):
    return vs(21.6 - 2.1 * (min(abs(x), FRAME_HALF_X) / 90.0) ** 2) - slope(x) - end_pull(x)


def frame_bottom(x):
    return vs(interp(FRAME_BASE, x) + notch(x, FRAME_NOSE_HALF, FRAME_NOSE_DEPTH)) - 0.5 * slope(x) + end_pull(x)


# the strap runs through the middle of the frame ends
STRAP_Y = (frame_top(FRAME_HALF_X) + frame_bottom(FRAME_HALF_X)) / 2 - LENS_MID


def cyl(theta, h, r):
    """Level point (angle about the plan centre, height, radius) to game mm (forward -Z)."""
    return Vector((r * math.sin(theta), h - LENS_MID, -(CYL_C + r * math.cos(theta))))


def radial(theta):
    return Vector((math.sin(theta), 0.0, -math.cos(theta)))


THETA_LENS = math.asin(LENS_HALF_X / LENS_R)
THETA_OPEN = THETA_LENS - INSET / LENS_R
# The frame's plan circles: centre FRONT_C (y' ahead of the head centre), front radius FRONT_R, BAND
# from front to back. Separate front/back circles (centre 14.6 fuller sides; centre 26.8 with a 9 mm
# band) both scored worse in the top-view compare (0.696, 0.659 against 0.763), so these stay
# concentric with the lens until the reference plan is measured per face.
FRONT_C = CYL_C
FRONT_R = CYL_C + FRAME_FRONT - FRONT_C
BAND = FRAME_FRONT - FRAME_BACK


def front_t(theta, radius=FRONT_R):
    """Distance from the lens plan centre to a frame plan circle along angle theta."""
    d = CYL_C - FRONT_C
    c = math.cos(theta)
    return -d * c + math.sqrt(max(d * d * c * c - d * d + radius * radius, 0.0))


def frame_r(theta, r):
    """Profile radius r (FRAME_BACK..FRAME_FRONT, foam below) placed on the frame's own circles."""
    if r >= FRAME_BACK:
        radius = FRONT_R - BAND * (FRAME_FRONT - r) / (FRAME_FRONT - FRAME_BACK)
        mid = (FRAME_FRONT + FRAME_BACK) / 2
        if r > mid:
            # round the front corner of the frame end in plan
            radius -= fillet(FRAME_FRONT * math.sin(theta), END_PLAN_R) * (r - mid) / (FRAME_FRONT - mid)
    else:
        radius = FRONT_R - BAND - (FRAME_BACK - r)
    return front_t(theta, radius)


def _solve_theta_frame():
    lo, hi = 0.5, 1.4
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if front_t(mid) * math.sin(mid) < FRAME_HALF_X else (lo, mid)
    return lo


THETA_FRAME = _solve_theta_frame()


def outer_theta(theta):
    u = abs(theta) / THETA_OPEN
    return math.copysign(abs(theta) + (THETA_FRAME - THETA_OPEN) * u ** 4, theta)


def frame_loop(k_cols):
    """Opening (inner) and frame outline (outer) points as (theta, h) pairs: bottom left to right,
    then top right to left. Inner points sit INSET inside the lens edge so the lens hides in the bar."""
    thetas = [-THETA_OPEN + 2 * THETA_OPEN * (0.5 - 0.5 * math.cos(math.pi * k / k_cols)) for k in range(k_cols + 1)]
    loop = []
    for t in thetas:
        x, xo, to = LENS_R * math.sin(t), FRAME_FRONT * math.sin(outer_theta(t)), outer_theta(t)
        loop.append(((t, lens_bottom(x) + INSET), (to, frame_bottom(xo))))
    for t in reversed(thetas):
        x, xo, to = LENS_R * math.sin(t), FRAME_FRONT * math.sin(outer_theta(t)), outer_theta(t)
        loop.append(((t, lens_top(x) - INSET), (to, frame_top(xo))))
    return loop


# Across a bar: (fraction inner -> outer, radius). Closed, front face round-edged.
FRAME_PROFILE = [(0.0, FRAME_BACK), (0.0, FRAME_FRONT - 1.6), (0.12, FRAME_FRONT), (0.88, FRAME_FRONT),
                 (1.0, FRAME_FRONT - 1.8), (1.0, FRAME_BACK)]
FOAM_PROFILE = [(0.08, FOAM_BACK + 1.0), (0.04, FRAME_BACK + 0.4), (0.96, FRAME_BACK + 0.4), (0.92, FOAM_BACK + 1.0),
                (0.78, FOAM_BACK), (0.22, FOAM_BACK)]


def loop_bm(loop, profile, seg_mat=None):
    bm = bmesh.new()
    n, m = len(loop), len(profile)
    rows = []
    for (ti, hi), (to, ho) in loop:
        rows.append([bm.verts.new(gm(cyl(ti + (to - ti) * f, hi + (ho - hi) * f, frame_r(ti + (to - ti) * f, r))))
                     for f, r in profile])
    for i in range(n):
        j = (i + 1) % n
        for a in range(m):
            b = (a + 1) % m
            face = bm.faces.new((rows[i][a], rows[i][b], rows[j][b], rows[j][a]))
            face.material_index = (seg_mat or {}).get(a, 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


LENS_SEAT = (1.2, 1.2, 0.8)  # mm the lens edge stops short in the frame groove: top, bottom, ends (hidden)


def lens_bm(k_cols):
    """A 2 mm lens on the plan circle, straight vertical columns, closed at the edge (its edge sits in
    the frame groove, LENS_SEAT clear of the vent floors and the end walls)."""
    bm = bmesh.new()
    theta = THETA_LENS - LENS_SEAT[2] / LENS_R
    thetas = [-theta + 2 * theta * k / k_cols for k in range(k_cols + 1)]
    ts = (0.0, 0.5, 1.0)

    def point(t, f, r):
        x = LENS_R * math.sin(t)
        lo, hi = lens_bottom(x) + LENS_SEAT[1], lens_top(x) - LENS_SEAT[0]
        return bm.verts.new(gm(cyl(t, lo + (hi - lo) * f, r)))

    front = [[point(t, f, LENS_R) for t in thetas] for f in ts]
    back = [[point(t, f, LENS_R - LENS_T) for t in thetas] for f in ts]
    rows = len(ts)
    for k in range(k_cols):
        for r in range(rows - 1):
            bm.faces.new((front[r][k], front[r][k + 1], front[r + 1][k + 1], front[r + 1][k]))
            bm.faces.new((back[r][k], back[r + 1][k], back[r + 1][k + 1], back[r][k + 1]))
        for r in (0, rows - 1):
            bm.faces.new((front[r][k], back[r][k], back[r][k + 1], front[r][k + 1]))
    for k in (0, k_cols):
        for r in range(rows - 1):
            bm.faces.new((front[r][k], front[r + 1][k], back[r + 1][k], back[r][k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def box_bm(centre, ax, ay, az, dims):
    bm = bmesh.new()
    verts = {}
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (-1, 1):
                p = centre + ax * (i * dims[0] / 2) + ay * (j * dims[1] / 2) + az * (k * dims[2] / 2)
                verts[(i, j, k)] = bm.verts.new(gm(p))
    for quad in (((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1)),
                 ((-1, -1, 1), (-1, 1, 1), (1, 1, 1), (1, -1, 1)),
                 ((-1, -1, -1), (-1, -1, 1), (1, -1, 1), (1, -1, -1)),
                 ((-1, 1, -1), (1, 1, -1), (1, 1, 1), (-1, 1, 1)),
                 ((-1, -1, -1), (-1, 1, -1), (-1, 1, 1), (-1, -1, 1)),
                 ((1, -1, -1), (1, -1, 1), (1, 1, 1), (1, 1, -1))):
        bm.faces.new([verts[c] for c in quad])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def catmull(points, per=30):
    pts = [points[0] * 2 - points[1]] + list(points) + [points[-1] * 2 - points[-2]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for j in range(per):
            t = j / per
            out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(points[-1])
    return out


class Path:

    def __init__(self, control):
        dense = catmull([Vector(p) for p in control])
        self.pos, self.s = [dense[0]], [0.0]
        for a, b in zip(dense, dense[1:]):
            self.pos.append(b)
            self.s.append(self.s[-1] + (b - a).length)
        self.length = self.s[-1]

    def at(self, s):
        s = min(max(s, 0.0), self.length)
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.s[mid] <= s:
                lo = mid
            else:
                hi = mid
        f = (s - self.s[lo]) / max(self.s[hi] - self.s[lo], 1e-9)
        pos = self.pos[lo].lerp(self.pos[hi], f)
        a, b = max(lo - 3, 0), min(hi + 3, len(self.s) - 1)
        t = (self.pos[b] - self.pos[a]).normalized()
        n = Vector((-t.y, t.x))
        if n.dot(pos) < 0:
            n = -n
        return pos, t, n


STRAP_DROP = 10.0


def game3(pos, o_n, n, y):
    drop = STRAP_DROP * (max(pos.y, 0.0) / BACK_Z) ** 2
    return Vector((pos.x + n.x * o_n, STRAP_Y + y - drop, pos.y + n.y * o_n))


def sample(s0, s1, step):
    out, k = [s0], math.floor(s0 / step + 1e-6) + 1
    while k * step < s1 - 1.5:
        out.append(k * step)
        k += 1
    return out + [s1]


def ribbon_bm(path, svals, off, width_fn=None, uv_for=None, dirty=None, uv2=None):
    bm = bmesh.new()
    info = {}
    rows = []
    for s in svals:
        pos, _, n = path.at(s)
        hw = (width_fn(s) if width_fn else STRAP_W) / 2
        row = {}
        for oi, o in ((0, off - STRAP_T / 2), (1, off + STRAP_T / 2)):
            for yi, y in ((0, -hw), (1, hw)):
                v = bm.verts.new(gm(game3(pos, o, n, y)))
                info[v] = (s, oi, y)
                row[(oi, yi)] = v
        rows.append(row)
    roles = {}

    def add(role, s_ref, verts):
        roles[bm.faces.new(verts)] = (role, s_ref)

    spans = sorted(range(len(rows) - 1), key=lambda i: not (dirty and dirty(svals[i], svals[i + 1])))
    for i in spans:
        a, b, r = rows[i], rows[i + 1], svals[i]
        add("outer", r, (a[(1, 0)], a[(1, 1)], b[(1, 1)], b[(1, 0)]))
        add("inner", r, (a[(0, 0)], b[(0, 0)], b[(0, 1)], a[(0, 1)]))
        add("top", r, (a[(0, 1)], b[(0, 1)], b[(1, 1)], a[(1, 1)]))
        add("bottom", r, (a[(0, 0)], a[(1, 0)], b[(1, 0)], b[(0, 0)]))
    add("cap0", svals[0], (rows[0][(0, 0)], rows[0][(0, 1)], rows[0][(1, 1)], rows[0][(1, 0)]))
    add("cap1", svals[-1], (rows[-1][(0, 0)], rows[-1][(1, 0)], rows[-1][(1, 1)], rows[-1][(0, 1)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    if uv_for:
        layer = bm.loops.layers.uv.new("UVMap")
        for face, (role, s_ref) in roles.items():
            for loop in face.loops:
                s, oi, y = info[loop.vert]
                loop[layer].uv = uv_for(role, s, s_ref, oi, y)
    if uv2:
        layer2 = bm.loops.layers.uv.new("LogoUV")
        for face, (role, s_ref) in roles.items():
            for loop in face.loops:
                s, oi, y = info[loop.vert]
                loop[layer2].uv = uv2(role, s, s_ref, oi, y)
    return bm


def high_uv(role, s, s_ref, oi, y):
    if role in ("outer", "inner"):
        return (s / 1000.0, y / 1000.0)
    if role in ("top", "bottom"):
        return (s / 1000.0, oi * STRAP_T / 1000.0)
    return (oi * STRAP_T / 1000.0, y / 1000.0)


STRAP_ROWS_PX = 204.0
SHEET = 1024.0


def low_uv_with(centres, length):
    """Tiled strap UVs, except the outer face of each logo patch: one island at LOGO_PX px/mm that
    both patches share (same print, so the bake may keep either)."""
    def uv(role, s, s_ref, oi, y):
        for c in centres:
            if role == "outer" and c - LOGO_HALF - 1e-6 <= s_ref < c + LOGO_HALF - 1e-6:
                return ((LOGO_U0 + (s - c + LOGO_HALF) * LOGO_PX) / SHEET, (4 + (y + STRAP_W / 2) * LOGO_PX) / SHEET)
        return plain(role, s, s_ref, oi, y)
    plain = low_uv_for(length)
    return uv


def logo_uv_with(centres):
    """LogoUV on the high strap: the 32 mm patch round each centre maps to 0..1; the rest lies outside."""
    def uv(role, s, s_ref, oi, y):
        if role != "outer":
            return (-1.0, -1.0)
        c = min(centres, key=lambda k: abs(k - s_ref))
        return ((s - c) / (2 * LOGO_HALF) + 0.5, y / (2 * LOGO_HALF) + 0.5)
    return uv


# Low strap UVs (px on the 1024 sheet, the bottom STRAP_ROWS_PX rows): outer and inner faces unique at
# STRAP_PX px/mm, a third of the strap per row (outer column, then inner: their tangent frames differ, so
# they must not share a normal map); the edges repeat every CAMO_PERIOD mm at EDGE_PX px/mm; the caps;
# the logo patch at LOGO_PX from LOGO_U0.
STRAP_PX, EDGE_PX = 2.0, 2.0


def low_uv_for(length):
    third = length / 3.0

    def uv(role, s, s_ref, oi, y):
        across = (y + STRAP_W / 2)
        if role in ("outer", "inner"):
            row = min(int((s_ref + 1e-6) // third), 2)
            u = (5, 346)[role == "inner"] + (s - row * third) * STRAP_PX
            v = (5, 72, 139)[row] + across * STRAP_PX
        elif role in ("top", "bottom"):
            along = s - math.floor(s_ref / CAMO_PERIOD + 1e-6) * CAMO_PERIOD
            u, v = (686, 700)[role == "bottom"] + oi * STRAP_T * EDGE_PX, 4 + along * EDGE_PX
        else:
            u, v = 714 + oi * STRAP_T * EDGE_PX, (4, 74)[role == "cap1"] + across * EDGE_PX
        return (u / SHEET, v / SHEET)
    return uv


def csg(base, steps):
    obj = kc._link("csg_base", base)
    tools = []
    for operation, tool in steps:
        cutter = kc._link("csg_tool", tool)
        tools.append(cutter)
        mod = obj.modifiers.new("csg", "BOOLEAN")
        mod.operation, mod.solver, mod.object = operation, "EXACT", cutter
        kc.apply_modifiers(obj)
    result = bmesh.new()
    result.from_mesh(obj.data)
    for o in tools + [obj]:
        mesh = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(mesh)
    return result


def slide_bm(path, s_c, tunnel=(0.6, 1.2)):
    """38 along, 43 across, 11.6 thick; outer bars 7, centre bar 5, two windows the strap threads."""
    pos, t, n = path.at(s_c)
    t3, n3, up = Vector((t.x, 0, t.y)), Vector((n.x, 0, n.y)), Vector((0, 1, 0))

    def part(s_a, n_a, ds, dn, dy):
        return box_bm(game3(pos, n_a, n, 0.0) + t3 * s_a, t3, up, n3, (ds, dy, dn))

    return csg(part(0, 0.0, 38.0, 11.6, 43.0), [
        ("DIFFERENCE", part(-7.25, 0.0, 9.5, 14.0, 36.0)),
        ("DIFFERENCE", part(7.25, 0.0, 9.5, 14.0, 36.0)),
        ("DIFFERENCE", part(0.0, 0.0, 44.0, STRAP_T + tunnel[0], STRAP_W + tunnel[1]))])


def logo_a_mask(px=512):
    """The round TD mark as a soft 0..1 mask over a 32 x 32 mm patch (16 px/mm): a stencil ring,
    22 mm across with four bridges, round box-built T and D stencil capitals."""
    import numpy as np
    c = (np.arange(px) + 0.5) / px * 2 * LOGO_HALF - LOGO_HALF
    x, y = np.meshgrid(c, c)
    r, phi = np.hypot(x, y), np.arctan2(y, x)
    gap = np.abs((phi - math.pi / 4 + math.pi / 4) % (math.pi / 2) - math.pi / 4) * r
    mask = (r >= 9.3) & (r <= 11.0) & (gap > 0.55)
    for poly in logo_a()[0]:
        inside = np.zeros_like(mask)
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            cross = ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
            inside ^= cross
        mask |= inside
    soft = mask.astype(np.float32)
    for _ in range(2):
        pad = np.pad(soft, 1, mode="edge")
        soft = sum(pad[i:i + px, j:j + px] for i in range(3) for j in range(3)) / 9.0
    image = bpy.data.images.new("goggles_logo_a_mask", px, px, alpha=False)
    image.colorspace_settings.name = "Non-Color"
    rgba = np.repeat(soft[:, :, None], 4, axis=2)
    rgba[:, :, 3] = 1.0
    image.pixels.foreach_set(rgba.ravel())
    image.pack()
    return image


def materials(strap="black"):
    hexc = kc.hex_colour
    m = {}
    def worn(hex_value):
        c = hexc(hex_value)
        return tuple(v * 0.8 for v in c) if max(c) > 0.5 else tuple(min(1.0, v * 1.8 + 0.03) for v in c)

    m["frames"], m["slides"] = {}, {}
    for key, (_, _, _, body, clip) in VARIANTS.items():
        frame = kc.pbr("goggles_frame_" + key, hexc(body), 0.0, 0.55)
        kc.variation(frame, scale=0.03, colour=0.12, roughness=0.12, seed=1.0)
        kc.bump(frame, "noise", pitch=0.0006, depth=0.00008)
        kc.edge_wear(frame, colour=worn(body), width=0.0006, metallic=0.0, roughness=0.7)
        m["frames"][key] = frame
        slide = kc.pbr("goggles_slide_" + key, hexc(clip), 0.0, 0.42)
        kc.variation(slide, scale=0.02, colour=0.1, roughness=0.08, seed=5.0)
        kc.edge_wear(slide, colour=worn(clip), width=0.0006, metallic=0.0, roughness=0.6)
        m["slides"][key] = slide
    m["frame"], m["slide"] = m["frames"][strap], m["slides"][strap]
    m["dark"] = kc.pbr("goggles_vent_dark", hexc("#080808"), 0.0, 0.95)
    foam = kc.pbr("goggles_foam", hexc("#202122"), 0.0, 0.96)
    kc.variation(foam, scale=0.012, colour=0.25, roughness=0.05, seed=3.0)
    kc.bump(foam, "noise", pitch=0.0011, depth=0.0005)
    m["foam"] = foam
    mask = logo_a_mask()
    m["straps"] = {key: weave_material("goggles_strap_" + key, hexc(fabric), rib=0.0012, thread=0.0012, depth=0.00015,
                                       ink=(mask, hexc(ink)), pattern=pattern)
                   for key, (fabric, pattern, ink, _, _) in VARIANTS.items()}
    m["strap"] = m["straps"][strap]
    lens = kc.pbr("goggles_lens", hexc("#2a2e30"), 0.0, 0.03)
    shader = kc._principled(lens)
    shader.inputs["Alpha"].default_value = 0.55
    shader.inputs["Specular IOR Level"].default_value = 0.8
    lens.surface_render_method = "BLENDED"
    lens.use_backface_culling = True
    m["lens"] = lens
    return m


def ink_colour(nt, base, image, ink):
    """Mix a printed mark into the fabric colour through the LogoUV mask, with a noisy, slightly
    broken edge and worn patches, so it reads as ink in the weave rather than a plate."""
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "LogoUV"
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image, tex.extension, tex.interpolation = image, "CLIP", "Linear"
    nt.links.new(uvn.outputs["UV"], tex.inputs["Vector"])
    noises = []
    for scale, detail in ((110.0, 4.0), (10.0, 3.0)):
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = scale, detail
        nt.links.new(uvn.outputs["UV"], noise.inputs["Vector"])
        noises.append(noise.outputs["Fac"])
    edge = kc._math(nt, "ADD", tex.outputs["Color"], kc._math(nt, "MULTIPLY_ADD", noises[0], 0.5, -0.75))
    cover = kc._math(nt, "MULTIPLY_ADD", edge, 7.0, 0.5, clamp=True)
    wear = kc._math(nt, "MULTIPLY_ADD", noises[1], -4.0, 3.4, clamp=True)
    fac = kc._math(nt, "MULTIPLY", kc._math(nt, "MULTIPLY", cover, kc._math(nt, "MULTIPLY_ADD", wear, 0.7, 0.3)), 0.95)
    return kc._mix(nt, "RGBA", fac, base, tuple(ink) + (1.0,))[1]


def swatch_colour(nt, path, tile):
    """A tiling camo swatch at real scale: the strap's UVMap is in metres along and across the strap."""
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    scale = nt.nodes.new("ShaderNodeVectorMath")
    scale.operation = "SCALE"
    scale.inputs["Scale"].default_value = 1.0 / tile
    nt.links.new(uvn.outputs["UV"], scale.inputs[0])
    tex = nt.nodes.new("ShaderNodeTexImage")
    image = bpy.data.images.load(path, check_existing=True)
    image.pack()
    tex.image, tex.extension, tex.interpolation = image, "REPEAT", "Linear"
    nt.links.new(scale.outputs["Vector"], tex.inputs["Vector"])
    return tex.outputs["Color"]


def camo_colour(nt, base, pattern):
    """A blotch (or pixel) camo over the fabric colour, periodic along the strap (UVMap is metres)."""
    layers, pixel, soft = pattern
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs["Vector"])
    s, y = kc._math(nt, "MULTIPLY", sep.outputs["X"], 1000.0), kc._math(nt, "MULTIPLY", sep.outputs["Y"], 1000.0)
    if pixel:
        s = kc._math(nt, "MULTIPLY", kc._math(nt, "FLOOR", kc._math(nt, "DIVIDE", s, pixel)), pixel)
        y = kc._math(nt, "MULTIPLY", kc._math(nt, "FLOOR", kc._math(nt, "DIVIDE", y, pixel)), pixel)
    angle = kc._math(nt, "MULTIPLY", s, 2 * math.pi / CAMO_PERIOD)
    radius = CAMO_PERIOD / (2 * math.pi)
    vec = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(kc._math(nt, "MULTIPLY", kc._math(nt, "COSINE", angle), radius), vec.inputs["X"])
    nt.links.new(kc._math(nt, "MULTIPLY", kc._math(nt, "SINE", angle), radius), vec.inputs["Y"])
    nt.links.new(y, vec.inputs["Z"])
    colour = base
    for hexc, size, threshold, seed in layers:
        noise = nt.nodes.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["W"].default_value = seed * 7.3
        noise.inputs["Scale"].default_value = 1.0 / size
        noise.inputs["Detail"].default_value = 2.0
        nt.links.new(vec.outputs["Vector"], noise.inputs["Vector"])
        fac = kc._math(nt, "MULTIPLY_ADD", noise.outputs["Fac"], 1.0 / soft, 0.5 - threshold / soft, clamp=True)
        colour = kc._mix(nt, "RGBA", fac, colour, tuple(kc.hex_colour(hexc)) + (1.0,))[1]
    return colour


def weave_material(name, colour, rib=0.0020, thread=0.0020, depth=0.0004, ink=None, pattern=None):
    mat = kc.pbr(name, colour, 0.0, 0.93)
    nt, shader = mat.node_tree, kc._principled(mat)
    base = kc._current(shader, "Base Color")
    if pattern and pattern[0] == "image":
        base = swatch_colour(nt, pattern[1], pattern[2])
    elif pattern:
        base = camo_colour(nt, base, pattern)
    if ink:
        base = ink_colour(nt, base, ink[0], ink[1])
    uvn = nt.nodes.new("ShaderNodeUVMap")
    uvn.uv_map = "UVMap"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs["Vector"])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    ribs = kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", v, 2 * math.pi / rib)), 0.5, 0.5)
    cross = kc._math(nt, "MULTIPLY_ADD", kc._math(nt, "SINE", kc._math(nt, "MULTIPLY", u, 2 * math.pi / thread)), 0.1, 0.9)
    height = kc._math(nt, "MULTIPLY", ribs, cross)
    shade = kc._math(nt, "MULTIPLY_ADD", height, 0.38, 0.62)
    grey = nt.nodes.new("ShaderNodeCombineColor")
    for channel in ("Red", "Green", "Blue"):
        nt.links.new(shade, grey.inputs[channel])
    mix, out = kc._mix(nt, "RGBA", 1.0, base, grey.outputs["Color"])
    mix.blend_type = "MULTIPLY"
    nt.links.new(out, shader.inputs["Base Color"])
    node = nt.nodes.new("ShaderNodeBump")
    node.inputs["Distance"].default_value = depth
    nt.links.new(height, node.inputs["Height"])
    nt.links.new(node.outputs["Normal"], shader.inputs["Normal"])
    return mat


def vent_cutters():
    """A few slots through the top and bottom bars: (theta, h, along, tall)."""
    out = []
    for x in (-48.0, -16.0, 16.0, 48.0):
        t = math.asin(x / LENS_R)
        out.append((t, (lens_top(x) - INSET + frame_top(x)) / 2 + 0.3, 11.0, 2.6))
    for x in (-66.0, -46.0, 46.0, 66.0):
        t = math.asin(x / LENS_R)
        xo = FRAME_FRONT * math.sin(outer_theta(t))
        out.append((t, (lens_bottom(x) + INSET + frame_bottom(xo)) / 2 - 0.5, 10.0, 2.4))  # clear of the lens edge
    return out


def radial_box(theta, h, along, tall, r_mid, depth):
    ax = Vector((math.cos(theta), 0.0, math.sin(theta)))
    return box_bm(cyl(theta, h, r_mid), ax, Vector((0, 1, 0)), radial(theta), (along, tall, depth))


def end_blocks(stations=10, corner=3.5, arc=4):
    """The frame end blocks the strap threads, x 92 to 101.6, 13 deep (level): lofted rounded-rectangle
    sections that follow the bars' curve into the end in side view and round off in plan."""
    out = []
    for sign in (-1, 1):
        bm = bmesh.new()
        rings = []
        for k in range(stations + 1):
            x = FRAME_HALF_X - 9.6 + 9.6 * (1 - (1 - k / stations) ** 1.6)
            top, bottom = frame_top(x) - 0.4, frame_bottom(x) + 0.4
            hc, hh = (top + bottom) / 2, (top - bottom) / 2
            dd = 6.5 - fillet(x, END_PLAN_R) * 0.9
            rc = min(corner, hh - 0.1, dd - 0.1)
            pts = []
            for cy, cz, a0 in ((1, 1, 0.0), (-1, 1, 90.0), (-1, -1, 180.0), (1, -1, 270.0)):
                for j in range(arc + 1):
                    a = math.radians(a0 + 90.0 * j / arc)
                    pts.append((cy * (hh - rc) + rc * math.cos(a), cz * (dd - rc) + rc * math.sin(a)))
            rings.append([bm.verts.new(gm(Vector((sign * x, hc - LENS_MID + py, -78.5 + pz)))) for py, pz in pts])
        n = len(rings[0])
        for r0, r1 in zip(rings, rings[1:]):
            for i in range(n):
                bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        out.append(bm)
    return out


def to_game_mm(p):
    return Vector((p.x * 1000.0, p.z * 1000.0, -p.y * 1000.0))


def cut(obj, tools_bm, dark_test=None, add=()):
    for bm in add:
        tool = kc._link("block", bm)
        mod = obj.modifiers.new("Add", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "UNION", "EXACT", tool
        kc.apply_modifiers(obj)
        mesh = tool.data
        bpy.data.objects.remove(tool)
        bpy.data.meshes.remove(mesh)
    tools = [kc._link("cutter", bm) for bm in tools_bm]
    for tool in tools:
        mod = obj.modifiers.new("Cut", "BOOLEAN")
        mod.operation, mod.solver, mod.object = "DIFFERENCE", "EXACT", tool
        kc.apply_modifiers(obj)
    for tool in tools:
        mesh = tool.data
        bpy.data.objects.remove(tool)
        bpy.data.meshes.remove(mesh)
    if dark_test:
        for poly in obj.data.polygons:
            if dark_test(to_game_mm(poly.center), Vector((poly.normal.x, poly.normal.z, -poly.normal.y))):
                poly.material_index = 1
    return obj


def vent_dark(p, nrm):
    for t, h, along, tall in vent_cutters():
        c = cyl(t, h, (FRAME_FRONT + FRAME_BACK) / 2)
        ax = Vector((math.cos(t), 0.0, math.sin(t)))
        d = p - c
        if abs(d.dot(ax)) < along / 2 + 0.3 and abs(d.y) < tall / 2 + 0.3 and abs(nrm.dot(radial(t))) < 0.5:
            return True
    return False


def smooth(obj, degrees=40.0):
    kc.smooth_by_angle(obj, degrees)
    return obj


def strap_path(head_ahead=0.0, face=None, standoff=2.5):
    """The face-worn loop: out of the frame-end slots and round a head whose centre is head_ahead mm
    in front of the goggles' build origin (the face fit moves the head forward, not the slots)."""
    start = Vector(cyl(THETA_FRAME - 0.06, 0, (FRAME_FRONT + FRAME_BACK) / 2))
    out = Vector(cyl(THETA_FRAME + 0.12, 0, (FRAME_FRONT + FRAME_BACK) / 2))
    loop = [Vector((101.0, -40.0)), Vector((94.0, -12.0)), Vector((87.0, 12.0)), Vector((80.5, 40.0)),
            Vector((66.0, 70.0)), Vector((40.0, 96.0)), Vector((0.0, BACK_Z))]
    loop = [p - Vector((0.0, head_ahead)) for p in loop]
    if face is not None:
        # lay the loop on the operative's balaclava at strap height (his head centre at game z -head_ahead),
        # a control point every 10 degrees from beside the frame end to the back
        bvh = face[0]
        fitted = []
        first = math.degrees(math.atan2(out.x, -(out.z + head_ahead))) + 14.0
        angles = [first + (180.0 - first) * k / 20 for k in range(21)]
        loop = [Vector((math.sin(math.radians(a)) * 100.0, math.cos(math.radians(a)) * -100.0 - head_ahead))
                for a in angles]
        def need(a):
            """Radius (mm, about his head centre) that keeps the strap's inner face `standoff` off him."""
            rel = Vector((math.sin(math.radians(a)) * 100.0, math.cos(math.radians(a)) * -100.0))
            d = Vector((rel.x, -rel.y, 0.0)).normalized()
            height = Vector((0, 0, (STRAP_Y - STRAP_DROP * (max(rel.y - head_ahead, 0.0) / BACK_Z) ** 2) / 1000.0))
            hits = [bvh.ray_cast(height + Vector((0, 0, k * STRAP_W / 2000.0)) + d * 0.3, -d, 0.3)[0]
                    for k in (-1.15, -0.6, 0.0, 0.6, 1.15)]
            hits = [h for h in hits if h is not None]
            if not hits:
                return None
            return max(Vector((h.x, h.y)).length for h in hits) * 1000.0 + STRAP_T / 2 + standoff

        for p, a in zip(loop, angles):
            rel = Vector((p.x, p.y + head_ahead))
            # the most any head feature (the ear) needs within the span either side of this point
            rs = [r for r in (need(a + k) for k in range(-8, 9)) if r is not None]
            if not rs:
                fitted.append(p)
                continue
            rel2 = Vector((rel.x, rel.y)).normalized() * max(rs)
            fitted.append(Vector((rel2.x, rel2.y - head_ahead)))
        loop = fitted
    right = [Vector((start.x, start.z)), Vector((out.x, out.z))] + loop
    left = [Vector((-p.x, p.y)) for p in right]
    return Path(left + right[::-1][1:])


def slot_bm(path, s):
    pos, t, n = path.at(s)
    t3, n3 = Vector((t.x, 0, t.y)), Vector((n.x, 0, n.y))
    return box_bm(game3(pos, 0.0, n, 0.0), t3, Vector((0, 1, 0)), n3, (24.0, SLOT[0], SLOT[1]))


# ---- strap mark: 2D outlines in mm, x along the strap (read left to right from outside), y up ----

def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def logo_a():
    """'TD' stencil capitals for the round mark (its ring is drawn in logo_a_mask), 22 mm across."""
    t = [_rect(-7.6, 4.6, -0.7, 7.0), _rect(-5.35, -7.0, -2.95, 4.1)]
    upper = [(0.7, 0.25), (3.1, 0.25), (3.1, 4.6), (4.9, 4.6), (5.3, 4.2), (5.3, 0.25), (7.6, 0.25), (7.6, 5.2),
             (5.8, 7.0), (0.7, 7.0)]
    lower = [(x, -y) for x, y in reversed(upper)]
    return [[(0.7 * x, 0.7 * y) for x, y in poly] for poly in t + [upper, lower]], 22.0


def hidden_foam(foam, frame, eps=1.0):
    """Delete the low foam's faces that lie on the frame (within eps mm, parallel): its frame-side face,
    sunk 0.4 mm into the frame, and its ends where they meet the end blocks. They are covered and would
    z-fight or waste tris."""
    from mathutils.bvhtree import BVHTree
    fb = bmesh.new()
    fb.from_mesh(frame.data)
    fb.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(fb)
    bm = bmesh.new()
    bm.from_mesh(foam.data)
    gone = []
    for f in bm.faces:
        pts = [f.calc_center_median()]
        covered = True
        for p in pts:
            hit = tree.find_nearest(p, eps / 1000.0)
            if hit[0] is None or abs(hit[1].dot(f.normal)) < 0.98:
                covered = False
                break
        if covered:
            gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(foam.data)
    bm.free()
    fb.free()
    print("goggles: low foam: %d faces on the frame removed" % len(gone))


def clearance(path, head_ahead=0.0):
    ring = [(HEAD_X * math.cos(a * math.pi / 180), HEAD_Z * math.sin(a * math.pi / 180) - head_ahead)
            for a in range(0, 360)]
    worst = 1e9
    for i in range(0, 400):
        s = path.length * i / 400
        pos, _, n = path.at(s)
        if pos.y < -20:
            continue
        inner = pos - n * (STRAP_T / 2)
        worst = min(worst, min(math.hypot(inner.x - x, inner.y - z) for x, z in ring))
    return worst


def build(m, face=None):
    """face: the operative's balaclava BVH (build space before the lift, his socket.head at the origin,
    facing the lens) for the face fit, or None."""
    ahead, fit = 0.0, None
    if face is not None:
        probe = kc._link("fit_foam", loop_bm(frame_loop(K_HIGH // 2), FOAM_PROFILE))
        ahead = face_seat(probe, face)
        bpy.data.objects.remove(probe)
        fit = (ahead, face)
    path = strap_path(ahead, face)
    slides = (SLIDE_AT, path.length - SLIDE_AT)
    marks = (LOGO_AT, path.length - LOGO_AT)
    print("goggles: strap path %.0f mm, %.1f mm clear of the %dx%d head" % (
        path.length, clearance(path, ahead), 2 * HEAD_X, 2 * HEAD_Z))
    r_mid = (FRAME_FRONT + FRAME_BACK) / 2
    vents = lambda: [radial_box(t, h, a, tall, r_mid, 16.0) for t, h, a, tall in vent_cutters()]
    slots = lambda: [slot_bm(path, 2.0), slot_bm(path, path.length - 2.0)]

    high = []

    def keep(obj, mat, bevel=0.0006, segments=2):
        if mat:
            obj.data.materials.append(mat)
        if bevel:
            kc.bevel(obj, bevel, segments)
            kc.apply_modifiers(obj)
        smooth(obj)
        high.append(obj)
        return obj

    frame = kc._link("hi_frame", loop_bm(frame_loop(K_HIGH), FRAME_PROFILE), m["frame"])
    frame.data.materials.append(m["dark"])
    cut(frame, vents() + slots(), vent_dark, end_blocks())
    keep(frame, None, 0.0007, 2)
    foam = keep(kc._link("hi_foam", loop_bm(frame_loop(K_HIGH // 2), FOAM_PROFILE)), m["foam"], 0.0008, 2)
    if fit:
        contour_foam(foam, *fit)
    keep(kc._link("hi_strap", ribbon_bm(path, sample(0.0, path.length, 2.0), 0.0, None, high_uv,
                                                uv2=logo_uv_with(marks))), m["strap"], 0.0006, 2)
    for side, s in zip("lr", slides):
        keep(kc._link("hi_slide_" + side, slide_bm(path, s)), m["slide"], 0.0006, 2)

    plain = kc.pbr("goggles_low_plain", kc.hex_colour("#808080"), 0.0, 0.7)
    lo_frame = kc._link("lo_frame", loop_bm(frame_loop(K_LOW), FRAME_PROFILE), plain)
    cut(lo_frame, vents() + slots(), add=end_blocks(4, 3.5, 2))
    lo_foam = kc._link("lo_foam", loop_bm(frame_loop(K_LOW // 2), FOAM_PROFILE), plain)
    if fit:
        contour_foam(lo_foam, *fit, report=False)
    parts = [lo_frame, lo_foam]
    # the low slides' strap tunnel clears the strap by 1.2 mm a side (QA: no hidden faces within 1 mm)
    parts += [kc._link("lo_slide_" + side, slide_bm(path, s, (2.4, 2.6)), plain) for side, s in zip("lr", slides)]
    hidden_foam(lo_foam, lo_frame)
    rest = kc.join(parts, "lo_rest")
    kc._ensure_uv(rest, 1024, 4)
    scale = (1024.0 - STRAP_ROWS_PX) / 1024.0
    layer = rest.data.uv_layers.active
    layer.name = "UVMap"
    for item in layer.data:
        item.uv = (item.uv[0] * scale, item.uv[1] * scale + STRAP_ROWS_PX / 1024.0)

    def dirty(a, b):
        near_slide = any(b > s - 22.0 and a < s + 22.0 for s in slides)
        return near_slide or a < 14.0 or b > path.length - 14.0

    edges = [c + d for c in marks for d in (-LOGO_HALF, LOGO_HALF)]
    # UV seams: the logo patches, the three rows and every edge repeat
    edges += [path.length / 3, 2 * path.length / 3] + [k * CAMO_PERIOD for k in range(1, int(path.length // CAMO_PERIOD) + 1)]
    svals = sorted(set([v for v in sample(0.0, path.length, 8.0) if all(abs(v - e) > 2.0 for e in edges)] + edges))
    main_low = kc._link("lo_strap", ribbon_bm(path, svals, 0.0, None, low_uv_with(marks, path.length), dirty), plain)
    low = kc.join([rest, main_low], "goggles")
    bm = bmesh.new()
    bm.from_mesh(low.data)
    merged = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=2e-5)
    merged -= len(bm.verts)
    ngons = [f for f in bm.faces if len(f.verts) > 4]
    bmesh.ops.triangulate(bm, faces=ngons, quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    bm.to_mesh(low.data)
    bm.free()
    print("goggles: low mesh: %d duplicate verts merged, %d n-gons triangulated" % (merged, len(ngons)))
    kc.smooth_by_angle(low, 35.0)

    lens = kc._link("goggles_lens", lens_bm(K_LOW), m["lens"])
    kc._ensure_uv(lens, 1024, 4)
    smooth(lens, 60.0)

    every = high + [low, lens]
    pts = kc._corners([low, lens])
    lift = -min(p.z for p in pts)
    shift = Matrix.Translation(Vector((0, 0, lift)))
    for obj in every:
        obj.data.transform(shift)
    return high + [lens], low, lens, lift * 1000.0, path, ahead


def volume(obj):
    deps = bpy.context.evaluated_depsgraph_get()
    mesh = obj.evaluated_get(deps).to_mesh()
    total = 0.0
    for tri in mesh.loop_triangles:
        a, b, c = (mesh.vertices[i].co for i in tri.vertices)
        total += a.dot(b.cross(c)) / 6.0
    obj.evaluated_get(deps).to_mesh_clear()
    return total * 1e9


def head_ghost(lift):
    bm = bmesh.new()
    rings = []
    for y in (lift - 70.0, lift + 50.0):
        rings.append([bm.verts.new(gm((HEAD_X * math.cos(2 * math.pi * i / 64), y,
                                       HEAD_Z * math.sin(2 * math.pi * i / 64)))) for i in range(64)])
    for i in range(64):
        j = (i + 1) % 64
        bm.faces.new((rings[0][i], rings[0][j], rings[1][j], rings[1][i]))
    bm.faces.new(rings[1])
    bm.faces.new(rings[0][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return kc._link("head_ghost", bm, kc.pbr("goggles_head_ghost", kc.hex_colour("#b98f76"), 0.0, 0.8))


def still(path, objects, eye, target, scale, res=(1200, 800)):
    """One orthographic still from eye to target (Blender metres) in a throwaway scene."""
    scene = bpy.data.scenes.new("goggles_still")
    made = []
    try:
        render = scene.render
        render.engine = "BLENDER_EEVEE"
        render.resolution_x, render.resolution_y, render.resolution_percentage = res[0], res[1], 100
        render.image_settings.file_format = "PNG"
        scene.view_settings.view_transform = "Standard"
        scene.eevee.taa_render_samples = 48
        kc._studio_world(scene)
        for obj in objects:
            scene.collection.objects.link(obj)
        cam_data = bpy.data.cameras.new("goggles_cam")
        cam_data.type, cam_data.ortho_scale = "ORTHO", scale
        cam_data.clip_start, cam_data.clip_end = 0.001, 10.0
        cam = bpy.data.objects.new("goggles_cam", cam_data)
        scene.collection.objects.link(cam)
        scene.camera = cam
        made += [cam, cam_data]
        f = (target - eye).normalized()
        cam.matrix_world = Matrix.Translation(eye) @ f.to_track_quat("-Z", "Y").to_matrix().to_4x4()
        for label, d, strength in (("key", (-0.5, 0.3, -1.0), 3.2), ("fill", (0.6, -0.4, -0.3), 1.0)):
            data = bpy.data.lights.new("goggles_" + label, "SUN")
            data.energy = strength
            sun = bpy.data.objects.new("goggles_" + label, data)
            scene.collection.objects.link(sun)
            dv = (f + Vector(d)).normalized()
            sun.rotation_euler = dv.to_track_quat("-Z", "Z").to_euler()
            made += [sun, data]
        os.makedirs(os.path.dirname(path), exist_ok=True)
        render.filepath = path
        bpy.ops.render.render(write_still=True, scene=scene.name)
    finally:
        for obj in list(scene.collection.objects):
            scene.collection.objects.unlink(obj)
        world = scene.world
        bpy.data.scenes.remove(scene)
        if world:
            bpy.data.worlds.remove(world)
        for block in made:
            coll = bpy.data.objects if isinstance(block, bpy.types.Object) else (
                bpy.data.cameras if isinstance(block, bpy.types.Camera) else bpy.data.lights)
            coll.remove(block)
    print("goggles: still %s" % path)


def logo_stills(high, path, lift):
    """Close-ups of the round TD mark on both sides of the strap, from outside."""
    folder = os.path.join(kc.OUT_DIR, NAME, "logos")
    up = Vector((0, 0, lift / 1000.0))
    for side, s in (("left", LOGO_AT), ("right", path.length - LOGO_AT)):
        pos, _, n = path.at(s)
        target = gm(game3(pos, STRAP_T / 2, n, 0.0)) + up
        eye = gm(game3(pos, STRAP_T / 2 + 300.0, n, 0.0)) + up
        still(os.path.join(folder, "logo_a_round_%s.png" % side), high, eye, target, 0.06)


def wear_variant(m, key):
    """Swap the strap, frame body and slide materials to one colourway (slot 0 on each)."""
    for name, mats in (("hi_strap", m["straps"]), ("hi_frame", m["frames"]), ("hi_slide_l", m["slides"]),
                       ("hi_slide_r", m["slides"])):
        bpy.data.objects[name].data.materials[0] = mats[key]


def strap_stills(high, m, path, lift, chosen):
    """Each colourway: the left side of the strap (frame end to slide, mark included) and a quarter view."""
    up = Vector((0, 0, lift / 1000.0))
    pos, _, n = path.at(LOGO_AT + 22.0)
    target = gm(game3(pos, STRAP_T / 2, n, 0.0)) + up
    eye = gm(game3(pos, STRAP_T / 2 + 300.0, n, 0.0)) + up
    base = high
    folder = os.path.join(kc.OUT_DIR, NAME, "straps")
    for key in VARIANTS:
        wear_variant(m, key)
        still(os.path.join(folder, "%s.png" % key), base, eye, target, 0.13, (1200, 600))
        still(os.path.join(folder, "%s_quarter.png" % key), base, up + Vector((0.42, 0.30, 0.16)),
              up + Vector((0, 0.02, 0)), 0.36)
    wear_variant(m, chosen)


def add_rear_view():
    kc.VIEWS["rear"] = ((0.5, -0.35, -0.8), (0, 1, 0))
    kc.VIEWS["left"] = ((0.9, -0.4, 0.25), (0, 1, 0))


HELMET_GLB = os.path.normpath(os.path.join(kc.ITEM_DIR, "..", "..", "..", "out", "armour", "pasgt_helmet.glb"))
HELMET_PROUD = 1.75
HELMET_BLEND = (12.0, 40.0)
HELMET_BACK_RAISE = 22.0
HELMET_GOGGLES_STUDY = (0.0, 8.0, -15.0)  # the helmet's socket.goggles in the reference study frame, mm


OPERATIVE_GLB = os.path.normpath(os.path.join(kc.ITEM_DIR, "..", "..", "..", "out", "armour", "study", "operative_helmet",
                                              "operative_parts.glb"))
FACE_CONTACT = 0.3


def load_meshes(glb, names, matrix):
    """World vertices and polygons of named meshes from a glb, moved by matrix (Blender metres)."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    out = {}
    try:
        bpy.context.view_layer.update()
        for o in new:
            if o.type == "MESH" and o.name in names:
                out[o.name] = ([matrix @ o.matrix_world @ v.co for v in o.data.vertices],
                               [tuple(p.vertices) for p in o.data.polygons])
    finally:
        for o in new:
            bpy.data.objects.remove(o)
    return out


SEAT_B = ((0.0, 22.0, 6.0), -6.0)  # helmet socket.head from the operative's: up 22, back 6 mm, 6 deg front down


def load_face(glb):
    """The operative's balaclava as a BVH, his socket.head at the origin and his face towards the lens
    (build space before the lift)."""
    from mathutils.bvhtree import BVHTree
    meshes = load_meshes(glb, ("op_balaclava",), Matrix.Rotation(math.pi, 4, "Z"))
    verts, polys = meshes["op_balaclava"]
    return BVHTree.FromPolygons(verts, polys), (verts, polys)


def foam_weight(v):
    """0 where the foam meets the frame, 1 on its face side (plan distance from the lens centre)."""
    g = to_game_mm(v)
    r = math.hypot(g.x, g.z + CYL_C)
    return min(max((FRAME_BACK - r) / (FRAME_BACK - FOAM_BACK), 0.0), 1.0)


def face_seat(foam, face):
    """How far the head sits ahead of the build origin once the foam rests on the brow (FACE_CONTACT)."""
    bvh = face[0]
    gaps = []
    for v in foam.data.vertices:
        g = to_game_mm(v.co)
        if foam_weight(v.co) > 0.9 and g.y > 5.0 and abs(g.x) < 45.0:
            hit = bvh.ray_cast(v.co, Vector((0, -1, 0)), 0.2)[0]
            if hit is not None:
                gaps.append((v.co - hit).length * 1000.0)
    ahead = min(gaps) - FACE_CONTACT
    print("goggles: face fit: the head sits %.1f mm further forward; brow foam touches" % ahead)
    return ahead


def contour_foam(obj, ahead, face, report=True, reach=14.0, fade=8.0, keep=1.0):
    """Shape the foam's face side to the operative: towards his head axis until it touches (cheekbones
    get deeper foam), thinner where the face comes forward (nose), at least keep mm of foam, smoothed."""
    bvh = face[0]
    shift = Vector((0, -ahead / 1000.0, 0))
    thick = FRAME_BACK - FOAM_BACK
    moves = {}
    for v in obj.data.vertices:
        w = foam_weight(v.co)
        if w <= 0.0:
            continue
        p = v.co + shift
        d = Vector((-p.x, -p.y, 0.0)).normalized()
        near, nrm, _, _ = bvh.find_nearest(p)
        signed = (p - near).length * 1000.0 * (1 if (p - near).dot(nrm) >= 0 else -1)
        hit = bvh.ray_cast(p, d, 0.05)[0]
        g = (p - hit).length * 1000.0 if hit is not None else 50.0
        if signed < 1.0:
            g = min(g, signed)
        e = g - FACE_CONTACT
        if e < 1.0:
            e, w = e - 1.5, 1.0
        if e > reach:
            e = reach * max(0.0, 1.0 - (e - reach) / fade)
        e = max(e, -(thick - keep))
        moves[v.index] = [e, d, max(w, 0.0)]
    near = {i: [] for i in moves}
    for edge in obj.data.edges:
        a, b = edge.vertices
        if a in near and b in near:
            near[a].append(b)
            near[b].append(a)
    for _ in range(4):
        new = {i: (moves[i][0] + sum(moves[j][0] for j in near[i])) / (1 + len(near[i])) for i in moves}
        for i, e in new.items():
            moves[i][0] = min(e, moves[i][0]) if moves[i][0] < 0 else e
    for i, (e, d, w) in moves.items():
        obj.data.vertices[i].co += d * (e * w / 1000.0)
    for i in moves:
        # nothing of the foam inside the face: push stragglers out along the face normal
        v = obj.data.vertices[i]
        near, nrm, _, _ = bvh.find_nearest(v.co + shift)
        signed = (v.co + shift - near).length * 1000.0 * (1 if (v.co + shift - near).dot(nrm) >= 0 else -1)
        if signed < 0.3:
            v.co += nrm * ((0.3 - signed) / 1000.0)
    if report:
        deep = [e * w for e, d, w in moves.values()]
        print("goggles: face fit: foam reshaped %.1f to %+.1f mm on its face side" % (min(deep), max(deep)))


def squash_foam(obj, bvh, need=1.3, keep=2.0, squeeze=2.0, only=None, name="on_helmet"):
    """Shape key `name` (goggles up at socket.mount; bvh: the shell there, build space): the foam's face
    side compresses where it presses on the cover. Cast in from the frame side, radially about the lens
    axis, and stop the foam `need` mm short of the shell (at least `keep` mm of foam), with a soft
    falloff into its neighbours. The basis keeps the face-fitted foam."""
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    blocks = obj.data.shape_keys.key_blocks
    key = blocks[name] if name in blocks else obj.shape_key_add(name=name, from_mix=False)
    axis = Vector((0.0, CYL_C / 1000.0))
    ids = [v.index for v in obj.data.vertices if foam_weight(v.co) > 0.0 and (only is None or only(v))]
    near = {i: set() for i in ids}
    for edge in obj.data.edges:
        a, b = edge.vertices
        if a in near and b in near:
            near[a].add(b)
            near[b].add(a)
    moved = 0.0
    # at least `keep` mm of foam; only where the cover comes closer than that to the frame (low centre, by
    # the nose notch) does it squash further, down to `squeeze` mm
    for r_out in [(FRAME_BACK - keep) / 1000.0] * 3 + [(FRAME_BACK - squeeze) / 1000.0] * 3:
        push = {}
        for i in ids:
            co = key.data[i].co
            plan = Vector((co.x, co.y)) - axis
            u = Vector((plan.x, plan.y, 0.0)).normalized()
            # in from the frame side: the face side stops `need` short of the cover, but no further out
            # than r_out (the foam keeps its thickness and presses on the cover there)
            back = FRAME_BACK / 1000.0
            origin = Vector((axis.x, axis.y, co.z)) + u * back
            reach = back - plan.length + need / 1000.0
            if reach <= 0.0 or plan.length >= r_out:
                continue
            hit = bvh.ray_cast(origin, -u, reach)[0]
            if hit is not None:
                want = min(back - (origin - hit).length + need / 1000.0, r_out)
                if want > plan.length:
                    push[i] = (want - plan.length) * 1000.0
        if not push:
            continue
        for _ in range(3):
            push.update({i: max(push.get(i, 0.0), 0.6 * max(push.get(j, 0.0) for j in near[i]))
                         for i in ids if any(j in push for j in near[i])})
        for i, mm in push.items():
            co = key.data[i].co
            plan = Vector((co.x, co.y)) - axis
            step = max(min(mm, r_out * 1000.0 - plan.length * 1000.0), 0.0)
            out = plan.normalized() * (step / 1000.0)
            key.data[i].co = Vector((co.x + out.x, co.y + out.y, co.z))
            moved = max(moved, (key.data[i].co - obj.data.vertices[i].co).length * 1000.0)
    keyed = [key.data[i].co for i in ids]
    gap = min((p - bvh.find_nearest(p)[0]).length for p in keyed) * 1000.0
    thick = [FRAME_BACK - (Vector((p.x, p.y)) - axis).length * 1000.0 for p, i in zip(keyed, ids)
             if foam_weight(obj.data.vertices[i].co) > 0.9]
    thin = [t for t in thick if t < keep - 0.05]
    # how far the foam presses into the cover: along the ray in from the frame side, past the first hit
    deep = 0.0
    for p in keyed:
        plan = Vector((p.x, p.y)) - axis
        u = Vector((plan.x, plan.y, 0.0)).normalized()
        origin = Vector((axis.x, axis.y, p.z)) + u * (FRAME_BACK / 1000.0)
        span = FRAME_BACK / 1000.0 - plan.length
        hit, nrm, _, _ = bvh.ray_cast(origin, -u, span) if span > 0 else (None, None, None, None)
        if hit is not None:
            nrm = nrm if nrm.dot(origin - hit) > 0 else -nrm
            deep = max(deep, -(p - hit).dot(nrm) * 1000.0)
    print("goggles: %s %s: foam presses up to %.2f mm into the cover (normal to it)" % (name, obj.name, deep))
    print("goggles: %s %s: foam squashed up to %.1f mm where it presses on the cover; least gap %.1f mm, "
          "foam at least %.1f mm thick (%d of %d face-side vertices under %.0f mm)" % (
              name, obj.name, moved, gap, min(thick), len(thin), len(thick), keep))


def foam_thickness(obj, only=None):
    """Least face-side foam thickness (mm) in the basis: frame-side radius minus the face side's."""
    axis = Vector((0.0, CYL_C / 1000.0))
    return min(FRAME_BACK - (Vector((v.co.x, v.co.y)) - axis).length * 1000.0 for v in obj.data.vertices
               if foam_weight(v.co) > 0.9 and (only is None or only(v)))


def face_report(objects, ahead, lift, face):
    """Signed gaps (mm) of the fitted goggles to the balaclava; negative is inside."""
    bvh = face[0]
    shift = Vector((0, -ahead / 1000.0, -lift / 1000.0))
    for obj in objects:
        gaps = []
        for v in obj.data.vertices:
            p = v.co + shift
            near, nrm, _, _ = bvh.find_nearest(p)
            gaps.append(((p - near).length * 1000.0 * (1 if (p - near).dot(nrm) >= 0 else -1), p))
        g, p = min(gaps, key=lambda e: e[0])
        cross = clear_of_shell(bvh, [v.co for v in obj.data.vertices], [e.vertices for e in obj.data.edges],
                               Matrix.Translation(shift), 0.0)
        print("goggles: face fit: %s least gap %.1f mm at %s game mm (unsigned %.1f, -1 = an edge crosses)" % (
            obj.name, g, tuple(round(c) for c in to_game_mm(p)), cross))


def load_helmet(glb, head_socket, pose=None):
    """The helmet shell (object pasgt_helmet) in this build's space, posed so its socket.goggles meets
    head_socket (a matrix), or by pose (helmet glb space to build space): (vertices, polygons), metres."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    try:
        shell = next(o for o in new if o.type == "MESH" and o.name.split(".")[0] == "pasgt_helmet"
                     and "." not in o.name)
        sg = next(o for o in new if o.name.startswith("socket.goggles"))
        bpy.context.view_layer.update()
        to_here = (pose if pose is not None else head_socket @ sg.matrix_world.inverted()) @ shell.matrix_world
        verts = [to_here @ v.co for v in shell.data.vertices]
        polys = [tuple(p.vertices) for p in shell.data.polygons]
        load_helmet.to_glb = to_here.inverted()
        load_helmet.goggles_socket = sg.matrix_world.translation.copy()
    finally:
        for o in new:
            bpy.data.objects.remove(o)
    return verts, polys


class HelmetStrap:
    """The strap's centreline wrapped round the helmet shell, HELMET_PROUD mm off the cover, in the
    goggles' horizontal plane at strap height; it leaves the frame-end slots on the face-worn path and
    blends onto the shell between HELMET_BLEND mm from each end. Frames are (origin, along, out, up)."""

    def __init__(self, path, lift, verts, polys, back_z=None, keep_missing=False, above_rim=False, blend=HELMET_BLEND):
        from mathutils.bvhtree import BVHTree
        self.path, self.lift = path, lift / 1000.0
        self.bvh = BVHTree.FromPolygons(verts, polys)
        lo = Vector([min(v[i] for v in verts) for i in range(3)])
        hi = Vector([max(v[i] for v in verts) for i in range(3)])
        centre = (lo + hi) / 2
        self.step = 2.0
        self.svals = [i * self.step for i in range(int(path.length / self.step) + 1)] + [path.length]
        import numpy as np
        self.np = np
        self.origins = np.array([tuple(self.basis(s)[0]) for s in self.svals])
        hits = []
        self.blend = blend
        ys = [self.basis(s)[0].y for s in self.svals]
        front, back = ys[0], min(ys)
        heights = []
        for s, y in zip(self.svals, ys):
            b = self.basis(s)[0]
            u = min(max((front - y) / (front - back), 0.0), 1.0)
            raise_back = HELMET_BACK_RAISE / 1000.0 if back_z is None else back_z - self.basis(path.length / 2)[0].z
            heights.append(b.z + raise_back * u * u * (3 - 2 * u))
        if above_rim:
            # keep the whole width on the cover: centreline at least half a strap and 4 mm above the rim
            rim = {}
            for v in verts:
                a = round(math.degrees(math.atan2(v.x - centre.x, v.y - centre.y))) % 360
                rim[a] = min(rim.get(a, 1e9), v.z)
            need = []
            for s in self.svals:
                b = self.basis(s)[0]
                a = round(math.degrees(math.atan2(b.x - centre.x, b.y - centre.y)))
                low = min(rim.get((a + k) % 360, 1e9) for k in range(-5, 6))
                need.append(low + (STRAP_W / 2 + 4.0) / 1000.0 if low < 1e8 else -1e9)
            heights = [max(h, n) for h, n in zip(heights, need)]
            for _ in range(3):
                heights = [max(heights[max(0, i - 6):i + 7]) for i in range(len(heights))]
                heights = [sum(heights[max(0, i - 8):i + 9]) / len(heights[max(0, i - 8):i + 9]) for i in range(len(heights))]
        for s, h in zip(self.svals, heights):
            b = self.basis(s)[0]
            o = Vector((centre.x, centre.y, h))
            d = Vector((b.x - o.x, b.y - o.y, 0.0)).normalized()
            hit, nrm, _, _ = self.bvh.ray_cast(o + d * 0.5, -d, 1.0)
            if hit is None:
                if back_z is not None and not keep_missing:
                    # below the rim (face-worn, near the slots): stay on the face-worn path
                    bo = self.basis(s)
                    hits.append((bo[0] - bo[2] * (HELMET_PROUD + STRAP_T / 2) / 1000.0, bo[2]))
                else:
                    hits.append(None)
                continue
            nrm = nrm if nrm.dot(d) > 0 else -nrm
            hits.append((hit, nrm))
        missing = sum(h is None for h in hits)
        if missing:
            print("goggles: helmet strap: %d of %d rays missed the shell" % (missing, len(hits)))
        last = next(h for h in hits if h)
        hits = [last := (h or last) for h in hits]
        k = 3
        pts, nrms = [], []
        for i in range(len(hits)):
            win = hits[max(0, i - k):i + k + 1]
            n = sum((h[1] for h in win), Vector()).normalized()
            p = sum((h[0] for h in win), Vector()) / len(win)
            nrms.append(n)
            pts.append(p + n * (HELMET_PROUD + STRAP_T / 2) / 1000.0)
        self.frames = []
        for i, (p, n) in enumerate(zip(pts, nrms)):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            self.frames.append(self._orient(p, t, n, self.basis(self.svals[i])))
        # lift the strap over bumps (screws, edges) the smoothing cut through: inner face >= HELMET_PROUD
        for _ in range(3):
            need = [max(0.0, HELMET_PROUD - self.standoff(f)) for f in self.frames]
            if max(need) < 0.05:
                break
            grown = [max(need[max(0, i - 4):i + 5]) for i in range(len(need))]
            lift_by = [sum(grown[max(0, i - 3):i + 4]) / len(grown[max(0, i - 3):i + 4]) + (0.3 if grown[i] else 0.0)
                       for i in range(len(grown))]
            self.frames = [(f[0] + f[2] * (d / 1000.0),) + f[1:] for f, d in zip(self.frames, lift_by)]

    def standoff(self, frame, samples=5):
        """Least gap (mm) between the strap's inner face and the shell, along the face normal."""
        origin, along, out, up = frame
        worst = 1e9
        for k in range(samples):
            y = (k / (samples - 1) - 0.5) * STRAP_W / 1000.0
            p = origin + up * y - out * (STRAP_T / 2000.0)
            hit = self.bvh.ray_cast(p + out * 0.02, -out, 0.06)[0]
            if hit is not None:
                gap = (p + out * 0.02 - hit).length * 1000.0 - 20.0
                worst = min(worst, gap)
        return worst

    @staticmethod
    def _orient(p, t, n, basis):
        up = n.cross(t).normalized()
        if up.dot(basis[3]) < 0:
            up = -up
        out = t.cross(up).normalized()
        if out.dot(n) < 0:
            out = -out
        return (p, t, out, up)

    def basis(self, s):
        pos, t, n = self.path.at(s)
        origin = gm(game3(pos, 0.0, n, 0.0)) + Vector((0, 0, self.lift))
        along = Vector(gm((t.x, 0.0, t.y))).normalized()
        out = Vector(gm((n.x, 0.0, n.y))).normalized()
        return (origin, along, out, Vector((0, 0, 1)))

    def weight(self, s):
        e = min(s, self.path.length - s)
        u = min(max((e - self.blend[0]) / (self.blend[1] - self.blend[0]), 0.0), 1.0)
        return u * u * (3 - 2 * u)

    def helmet(self, s):
        f = min(max(s / self.step, 0.0), len(self.frames) - 1.0)
        i = min(int(f), len(self.frames) - 2)
        u = f - i
        a, b = self.frames[i], self.frames[i + 1]
        return self._orient(a[0].lerp(b[0], u), a[1].lerp(b[1], u).normalized(),
                            a[2].lerp(b[2], u).normalized(), (None, None, None, a[3].lerp(b[3], u)))

    def frame(self, s):
        w = self.weight(s)
        b = self.basis(s)
        if w <= 0.0:
            return b
        h = self.helmet(s)
        if w >= 1.0:
            return h
        f = self._orient(b[0].lerp(h[0], w), b[1].lerp(h[1], w).normalized(), b[2].lerp(h[2], w).normalized(), b)
        # between the slots and the cover: keep the strap outside the shell where it crosses the rim
        g = self.standoff(f)
        if g < HELMET_PROUD:
            f = (f[0] + f[2] * ((HELMET_PROUD - g) / 1000.0),) + f[1:]
        return f

    def nearest_s(self, p):
        s_best = self.svals[int(self.np.argmin(((self.origins - tuple(p)) ** 2).sum(axis=1)))]
        for _ in range(2):
            b = self.basis(s_best)
            s_best = min(max(s_best + (p - b[0]).dot(b[1]) * 1000.0, 0.0), self.path.length)
        return s_best

    def move(self, p, s=None):
        s = self.nearest_s(p) if s is None else s
        b, h = self.basis(s), self.frame(s)
        d = p - b[0]
        return h[0] + h[1] * d.dot(b[1]) + h[2] * d.dot(b[2]) + h[3] * d.dot(b[3])


RETAINER_TOP_EDGE = (0.0, -0.1359, -0.0205)  # helmet glb (Blender axes): strap top edge 1.5 mm under the retainer


def seat_matrix(ahead, lift, seat):
    """Helmet (glb, Blender axes) into this build's space for a seat (up, back mm, pitch deg; negative pitch
    = front down) measured from the operative's socket.head, which sits on the goggles' socket.head."""
    up, back, pitch = seat
    return (Matrix.Translation((0, ahead / 1000.0, lift / 1000.0)) @ Matrix.Translation((0, -back / 1000.0, up / 1000.0))
            @ Matrix.Rotation(math.radians(pitch), 4, "X"))


def seat_b_matrix(ahead, lift):
    (_, up, back), pitch = SEAT_B
    return seat_matrix(ahead, lift, (up, back, pitch))


def clear_of_shell(bvh, points, edges, to_local, need=2.0):
    """Least distance (mm) of the points to the shell, or -1 when an edge passes through it."""
    local = [to_local @ p for p in points]
    worst = min((bvh.find_nearest(p)[0] - p).length for p in local) * 1000.0
    if worst < need:
        return worst
    for a, b in edges:
        pa, pb = local[a], local[b]
        d = pb - pa
        if bvh.ray_cast(pa, d.normalized(), d.length)[0] is not None:
            return -1.0
    return worst


def find_seat(glb, high, ahead, lift):
    """Seat B goggles: the smallest ride-up of the helmet from seat B that clears the face-worn goggles'
    frame, foam and lens by 2 mm. The helmet is raised, and tilted back where that gives a lower brow."""
    from mathutils.bvhtree import BVHTree
    verts, polys = load_helmet(glb, None, Matrix.Identity(4))
    bvh = BVHTree.FromPolygons(verts, polys)
    objs = {o.name: o for o in high}
    points, edges = [], []
    for name in ("hi_frame", "hi_foam", "goggles_lens"):
        base = len(points)
        points += [v.co.copy() for v in objs[name].data.vertices]
        edges += [(base + e.vertices[0], base + e.vertices[1]) for e in objs[name].data.edges]
    centre = [v for v in verts if abs(v.x) < 0.01]

    def brow(pose):
        """Height (mm) of the helmet's front rim on the centreline above the eye line."""
        pts = [pose @ v for v in centre]
        front = max(p.y for p in pts)
        return min(p.z for p in pts if p.y > front - 0.03) * 1000.0 - lift

    (_, up0, back0), pitch0 = SEAT_B
    best = None
    for pitch in (pitch0, pitch0 + 2, pitch0 + 4, pitch0 + 6):
        up = up0
        while up <= up0 + 60:
            gap = clear_of_shell(bvh, points, edges, seat_matrix(ahead, lift, (up, back0, pitch)).inverted())
            if gap >= 2.0:
                break
            up += 1
        if up > up0 + 60:
            continue
        height = brow(seat_matrix(ahead, lift, (up, back0, pitch)))
        print("goggles: seat search: pitch %+d needs up %d (gap %.1f mm), brow %.1f mm above the eye line" % (
            pitch, up, gap, height))
        if best is None or height < best[0]:
            best = (height, (up, back0, pitch), gap)
    height, seat, gap = best
    print("goggles: seat B goggles: up %d, back %d mm, pitch %+d deg; frame/foam/lens clear by %.1f mm; "
          "brow %.1f mm above the eye line (seat B: up %d, back %d, pitch %+d, brow %.1f)" % (
              seat[0], seat[1], seat[2], gap, height, up0, back0, pitch0,
              brow(seat_matrix(ahead, lift, (up0, back0, pitch0)))))
    return seat


def face_over_helmet(glb, high, low, path, lift, ahead, slides, seat):
    """Shape key face_over_helmet: goggles on the face under the helmet at `seat`; the strap leaves the
    slots, climbs and wraps outside the shell, its top edge just under the back retainer."""
    pose = seat_matrix(ahead, lift, seat)
    verts, polys = load_helmet(glb, None, pose)
    target = pose @ Vector(RETAINER_TOP_EDGE)
    back_z = target.z - STRAP_W / 2000.0
    for _ in range(2):
        wrap = HelmetStrap(path, lift, verts, polys, back_z, above_rim=True, blend=(6.0, 100.0))
        origin, along, out, up = wrap.frame(path.length / 2)
        top = origin + up * STRAP_W / 2000.0
        back_z += target.z - top.z
    print("goggles: face_over_helmet back top edge %.1f mm from the target under the retainer" % (
        (target.z - top.z) * 1000.0))
    objs = {o.name: o for o in high}
    for name in ("hi_strap", "hi_slide_l", "hi_slide_r"):
        add_helmet_key(objs[name], wrap, slides, only_near=False, name="face_over_helmet")
    if objs["hi_foam"].data.shape_keys:
        objs["hi_foam"].shape_key_add(name="face_over_helmet", from_mix=False)  # the face-fitted foam
    print("goggles: face_over_helmet key on the low mesh moves %d vertices" % add_helmet_key(
        low, wrap, slides, name="face_over_helmet"))
    print("goggles: face_over_helmet strap gap to the shell %.2f to %.2f mm (median %.2f where fully on)" % helmet_gaps(
        objs["hi_strap"], wrap, "face_over_helmet"))
    return verts, polys


def face_stills(high, m, face, face_helmet, ahead, lift, chosen, up_helmet, seat):
    """The woodland goggles with the operative and the helmet: worn on the face under the helmet at
    `seat` (strap face_over_helmet), and pushed up on the helmet at seat B (strap on_helmet)."""
    def mesh(name, verts, polys, colour, move=Matrix.Identity(4)):
        bm = bmesh.new()
        vs_ = [bm.verts.new(move @ v) for v in verts]
        for poly in polys:
            try:
                bm.faces.new([vs_[i] for i in poly])
            except ValueError:
                pass
        return kc._link(name, bm, kc.pbr(name, kc.hex_colour(colour), 0.0, 0.8))

    (_, up0, back0), pitch0 = SEAT_B
    worn_op = Matrix.Translation((0, ahead / 1000.0, lift / 1000.0))
    up_op = load_helmet.mount_pose @ seat_matrix(0.0, 0.0, (up0, back0, pitch0)).inverted()
    folder = os.path.join(kc.OUT_DIR, NAME)
    wear_variant(m, "woodland")
    for tag, key, shell_data, op in (("worn", "face_over_helmet", face_helmet, worn_op), ("up", "on_helmet", up_helmet, up_op)):
        head = mesh("op_face", *face[1], "#d9d6d0", op)
        shell = mesh("helmet_shell", *shell_data, "#55603f")
        keyed = [o for o in high if o.data.shape_keys and key in o.data.shape_keys.key_blocks]
        for o in keyed:
            o.data.shape_keys.key_blocks[key].value = 1.0
        objs = high + [head, shell]
        centre = op @ Vector((0, 0, 0.03))
        for view, eye, scale in (("front", (0.0, 0.6, 0.05), 0.34), ("side", (0.6, 0.02, 0.05), 0.36),
                                 ("quarter", (0.42, 0.42, 0.2), 0.40)):
            still(os.path.join(folder, "%s_%s.png" % (tag, view)), objs, centre + Vector(eye), centre, scale)
        for o in keyed:
            o.data.shape_keys.key_blocks[key].value = 0.0
        for o in (head, shell):
            data = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(data)
    wear_variant(m, chosen)
    print("goggles: worn at seat (%d, %d, %+d); up on the helmet at seat B" % seat)


def report_back(wrap):
    """The on_helmet strap at the back meridian, for a retainer on the helmet cover just above it:
    centreline and top edge in the helmet glb (m, game axes, origin socket.head) and the study frame (mm)."""
    to_glb = load_helmet.to_glb
    sg = load_helmet.goggles_socket
    sg_game = Vector((sg.x, sg.z, -sg.y))
    head_study = Vector(HELMET_GOGGLES_STUDY) - Vector((sg_game.x, -sg_game.z, sg_game.y)) * 1000.0

    def game(p):
        q = to_glb @ p
        return Vector((q.x, q.z, -q.y))

    def study(g):
        return head_study + Vector((g.x, -g.z, g.y)) * 1000.0

    def direction(v):
        q = to_glb.to_3x3() @ v
        return Vector((q.x, q.z, -q.y)).normalized()

    origin, along, out, up = wrap.frame(wrap.path.length / 2)
    for label, p in (("centreline", origin), ("top edge", origin + up * STRAP_W / 2000.0),
                     ("top edge, outer face", origin + up * STRAP_W / 2000.0 + out * STRAP_T / 2000.0)):
        g = game(p)
        print("goggles: on_helmet back %s: glb (%.4f, %.4f, %.4f) m, study (%.1f, %.1f, %.1f) mm" % (
            label, *g, *study(g)))
    print("goggles: on_helmet back strap directions (glb game axes): along %s, across (up the band) %s, out %s" % tuple(
        tuple(round(c, 3) for c in direction(v)) for v in (along, up, out)))


def add_helmet_key(obj, strap, slides, only_near=True, name="on_helmet"):
    """Shape key on_helmet: strap vertices follow the wrapped path, slides move rigidly with it."""
    if obj.data.shape_keys is None:
        obj.shape_key_add(name="Basis", from_mix=False)
    key = obj.shape_key_add(name=name, from_mix=False)
    moved = 0
    half_w, half_t = STRAP_W / 2 + 1.0, STRAP_T / 2 + 1.0
    for i, v in enumerate(obj.data.vertices):
        p = v.co.copy()
        slide = next((c for c in slides if (p - strap.basis(c)[0]).length < 0.032), None)
        if slide is not None and not obj.name.startswith("hi_slide"):
            b = strap.basis(slide)
            d = (p - b[0]) * 1000.0
            if abs(d.dot(b[2])) <= STRAP_T / 2 + 0.1 and abs(d.dot(b[3])) <= STRAP_W / 2 + 0.1:
                slide = None
        if slide is not None:
            key.data[i].co = strap.move(p, slide)
            moved += 1
            continue
        s = strap.nearest_s(p)
        b = strap.basis(s)
        d = (p - b[0]) * 1000.0
        if only_near and (abs(d.dot(b[2])) > half_t or abs(d.dot(b[3])) > half_w or abs(d.dot(b[1])) > 1.0):
            continue
        key.data[i].co = strap.move(p, s)
        moved += 1
    return moved


def helmet_gaps(obj, strap, name="on_helmet"):
    """Gap (mm) between the strap's inner face and the shell along the face normal, sampled across the
    width wherever the strap is (partly) on the helmet; negative means the shell comes through it."""
    gaps = []
    for s in strap.svals:
        if strap.weight(s) <= 0.0:
            continue
        g = strap.standoff(strap.frame(s))
        if g < 1e8:
            gaps.append((g, s))
    lo, hi = min(gaps), max(gaps)
    print("goggles: " + name + " strap gap: min %.2f mm at s %.0f, max %.2f mm at s %.0f (of %.0f)" % (
        lo[0], lo[1], hi[0], hi[1], strap.path.length))
    inner = sorted(g for g, s in gaps if strap.weight(s) >= 1.0)
    print("goggles: " + name + " strap fully on the shell: inner-face gap %.2f to %.2f mm" % (inner[0], inner[-1]))
    return lo[0], hi[0], inner[len(inner) // 2]


def mounted_stills(high, helmet):
    """Side and quarter views of the goggles on the helmet shell with the strap's on_helmet key at 1."""
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in helmet[0]]
    for poly in helmet[1]:
        try:
            bm.faces.new([vs[i] for i in poly])
        except ValueError:
            pass
    shell = kc._link("helmet_shell", bm, kc.pbr("goggles_helmet_shell", kc.hex_colour("#55603f"), 0.0, 0.8))
    keyed = [o for o in high if o.data.shape_keys and "on_helmet" in o.data.shape_keys.key_blocks]
    for o in keyed:
        o.data.shape_keys.key_blocks["on_helmet"].value = 1.0
    objs = high + [shell]
    pts = kc._corners(objs)
    centre = sum(pts, Vector()) / len(pts)
    folder = os.path.join(kc.OUT_DIR, NAME)
    still(os.path.join(folder, "mounted_side.png"), objs, centre + Vector((0.6, 0, 0)), centre, 0.36)
    still(os.path.join(folder, "mounted_quarter.png"), objs, centre + Vector((0.45, 0.38, 0.25)), centre, 0.40)
    for o in keyed:
        o.data.shape_keys.key_blocks["on_helmet"].value = 0.0
    mesh = shell.data
    bpy.data.objects.remove(shell)
    bpy.data.meshes.remove(mesh)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--tag", default="v1")
    parser.add_argument("--bake", action="store_true")
    parser.add_argument("--low", action="store_true", help="also render the unbaked low mesh")
    parser.add_argument("--rear", action="store_true", help="add a view from behind")
    parser.add_argument("--only", help="render only these high objects (comma separated), close up")
    parser.add_argument("--head", action="store_true", help="also render the goggles on a 160 x 200 mm head")
    parser.add_argument("--qa", action="store_true", help="QA the unbaked low mesh and stop")
    parser.add_argument("--strap", choices=list(VARIANTS), default="black", help="strap colourway")
    parser.add_argument("--strap-stills", action="store_true", help="render each strap colourway to <out>/goggles/straps/")
    parser.add_argument("--logo-stills", action="store_true", help="render the strap mark close-ups to <out>/goggles/logos/")
    parser.add_argument("--no-iteration", action="store_true", help="skip the iteration stills")
    parser.add_argument("--visor-glb", help="export the high frame and lens (level, mm-true) here for a compare")
    parser.add_argument("--helmet-glb", default=HELMET_GLB, help="helmet whose shell the on_helmet strap key wraps")
    parser.add_argument("--operative-glb", default=OPERATIVE_GLB, help="the operative's head, for the face fit")
    parser.add_argument("--face-stills", action="store_true", help="render the woodland goggles worn under the helmet")
    parser.add_argument("--fit-only", action="store_true", help="report the face fit and stop")
    parser.add_argument("--mounted-stills", action="store_true", help="render the goggles on the helmet, strap on_helmet")
    parser.add_argument("--wip", help="save a copy of the high scene to this .blend (and one per strap colourway)")
    args = parser.parse_args(argv)
    if args.rear:
        add_rear_view()

    kc.reset_scene()
    m = materials(args.strap)
    face = load_face(args.operative_glb) if args.operative_glb and os.path.isfile(args.operative_glb) else None
    high, low, lens, lift, path, ahead = build(m, face)

    # socket.head: the wearer's head point at eye level, -Z forward; the face fit put it `ahead` mm in
    # front of the build origin. The helmet's socket.goggles was set for the old one (the build origin).
    head = kc.socket("socket.head", (0.0, lift / 1000.0, -ahead / 1000.0), low)
    bpy.context.view_layer.update()
    # socket.mount: where the goggles ride pushed up on a helmet (its socket.goggles meets this); the
    # build origin, 17.2 mm behind socket.head, as before the face fit. Same axes as socket.head.
    kc.socket("socket.mount", (0.0, lift / 1000.0, 0.0), low)
    bpy.context.view_layer.update()
    old_head = Matrix.Translation((0, 0, lift / 1000.0))
    print("goggles: socket.head at (0, %.1f, %.1f) mm (game, from the lowest point; was (0, %.1f, 0))" % (
        lift, -ahead, lift))
    objs = {o.name: o for o in high}
    if face:
        face_report([objs[n] for n in ("hi_foam", "hi_frame", "goggles_lens", "hi_strap")], ahead, lift, face)
    if args.fit_only:
        return
    helmet = face_helmet = seat = None
    if args.helmet_glb and os.path.isfile(args.helmet_glb):
        verts, polys = load_helmet(args.helmet_glb, old_head)
        load_helmet.mount_pose = load_helmet.to_glb.inverted()
        target = load_helmet.to_glb.inverted() @ Vector(RETAINER_TOP_EDGE)
        back_z = target.z - STRAP_W / 2000.0
        for _ in range(2):
            wrap = HelmetStrap(path, lift, verts, polys, back_z, keep_missing=True)
            origin, along, out, up = wrap.frame(path.length / 2)
            back_z += target.z - (origin + up * STRAP_W / 2000.0).z
        slides = (SLIDE_AT, path.length - SLIDE_AT)
        objs = {o.name: o for o in high}
        for name in ("hi_strap", "hi_slide_l", "hi_slide_r"):
            add_helmet_key(objs[name], wrap, slides, only_near=False)
        print("goggles: on_helmet key on the low mesh moves %d vertices" % add_helmet_key(low, wrap, slides))
        print("goggles: on_helmet strap gap to the shell %.2f to %.2f mm (median %.2f where fully on)" % helmet_gaps(
            objs["hi_strap"], wrap))
        helmet = (verts, polys)
        from mathutils.bvhtree import BVHTree
        bvh = BVHTree.FromPolygons(verts, polys)
        rows = STRAP_ROWS_PX / SHEET
        rest = set(lp.vertex_index for lp, uv in zip(low.data.loops, low.data.uv_layers["UVMap"].data) if uv.uv[1] > rows)
        low_foam = lambda v: v.index in rest and to_game_mm(v.co).z < -40.0
        print("goggles: basis foam at least %.1f mm thick (high), %.1f mm (low)" % (
            foam_thickness(objs["hi_foam"]), foam_thickness(low, low_foam)))
        squash_foam(objs["hi_foam"], bvh)
        squash_foam(low, bvh, only=low_foam)
        for name in ("hi_frame", "hi_foam", "goggles_lens"):
            ob = objs[name]
            keys = ob.data.shape_keys
            pts = [k.co.copy() for k in keys.key_blocks["on_helmet"].data] if keys and "on_helmet" in keys.key_blocks \
                else [v.co.copy() for v in ob.data.vertices]
            print("goggles: on_helmet %s least gap to the shell %.1f mm (-1 = an edge crosses)" % (
                name, clear_of_shell(bvh, pts, [e.vertices for e in ob.data.edges], Matrix.Identity(4), 0.0)))
        zs = [v.co.z for v in objs["hi_frame"].data.vertices]
        print("goggles: frame height %.1f mm overall" % ((max(zs) - min(zs)) * 1000.0))
        report_back(wrap)
        if face:
            seat = find_seat(args.helmet_glb, high, ahead, lift)
            face_helmet = face_over_helmet(args.helmet_glb, high, low, path, lift, ahead, slides, seat)
    else:
        print("goggles: WARNING no helmet glb at %s; no on_helmet shape key" % args.helmet_glb)

    print("goggles: low %d tris (lens %d), high %d tris, %s mm (x/y/z), eye height %.1f mm" % (
        kc.tris([low, lens]), kc.tris([lens]), kc.tris(high), kc.dimensions_mm([low, lens]), lift))
    for obj in high:
        print("goggles: high %s %d tris" % (obj.name, kc.tris([obj])))
    for obj in high + [low, lens]:
        if volume(obj) < 0:
            print("goggles: WARNING %s has inward-facing normals" % obj.name)
    if args.qa:
        result = kc.qa([low, lens])
        for line in result["errors"] + result["warnings"]:
            print("goggles: QA %s" % line)
        for poly in low.data.polygons:
            if poly.area < 1e-8:
                print("goggles: zero-area face at %s mm (%d verts)" % (to_game_mm(poly.center), len(poly.vertices)))
        return
    if args.visor_glb:
        visor = [o for o in high if o.name in ("hi_frame", "goggles_lens")]
        bpy.ops.object.select_all(action="DESELECT")
        for o in visor:
            o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=args.visor_glb, use_selection=True, export_format="GLB")
    if args.mounted_stills and helmet:
        mounted_stills(high, helmet)
    if args.face_stills and face and helmet:
        face_stills(high, m, face, face_helmet, ahead, lift, args.strap, helmet, seat)
    if args.mounted_stills:
        end = Vector(gm((-FRAME_HALF_X + 6.0, -10.0 - LENS_MID + lift, -84.0)))
        still(os.path.join(kc.OUT_DIR, NAME, "ends_quarter.png"), high, end + Vector((-0.25, 0.42, 0.10)), end + Vector((0.03, 0.0, 0.0)), 0.16)
    if args.logo_stills:
        logo_stills(high, path, lift)
    if args.strap_stills:
        strap_stills(high, m, path, lift, args.strap)
    shown = [o for o in high if not args.only or o.name in args.only.split(",")]
    if not args.no_iteration:
        kc.render_iteration(NAME, args.tag, shown)
    if args.low:
        kc.render_iteration(NAME, args.tag + "-low", [low, lens])
    if args.head:
        head = head_ghost(lift)
        kc.render_iteration(NAME, args.tag + "-head", high + [head])
        bpy.data.objects.remove(head)
    if args.wip:
        for o in high:  # new shape keys come in at 1.0; the wips rest on the face-fitted basis
            for k in (o.data.shape_keys.key_blocks if o.data.shape_keys else []):
                k.value = 0.0
        bpy.data.objects.remove(low)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.wip), copy=True)
        for key in VARIANTS:
            wear_variant(m, key)
            stem = os.path.splitext(os.path.abspath(args.wip))[0]
            bpy.ops.wm.save_as_mainfile(filepath="%s_strap_%s.blend" % (stem, key), copy=True)
        return
    if not args.bake:
        return

    body_high = [o for o in high if o is not lens]
    for o in high:
        if o.data.shape_keys:
            o.shape_key_clear()  # the bake reads the basis; the glb's morph targets live on the low mesh
    wear_variant(m, "black")
    print("goggles: low keys before the bake: %s, show only %s, active %d" % (
        [(k.name, round(k.value, 2), k.mute) for k in low.data.shape_keys.key_blocks], low.show_only_shape_key,
        low.active_shape_key_index))
    for k in low.data.shape_keys.key_blocks:
        k.value = 0.0
    low.show_only_shape_key = False
    low.active_shape_key_index = 0
    images = kc.bake_high_to_low(low, body_high, NAME, size=1024, extrusion=0.004, max_ray_distance=0.009)
    colours = {"black": images["basecolor"]}
    for key in VARIANTS:
        if key != "black":
            wear_variant(m, key)
            colours[key] = bake_basecolour(low, body_high, "%s_basecolor_%s" % (NAME, key), 0.004, 0.009)
    wear_variant(m, "black")
    result = kc.qa([low, lens])
    print("goggles: QA pass=%s" % result["pass"])
    for line in result["errors"]:
        print("goggles: QA ERROR %s" % line)
    for line in result["warnings"]:
        print("goggles: QA warning %s" % line)
    for obj in body_high:
        obj.hide_set(True)
        obj.hide_render = True
    node = next(n for n in low.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and n.label == "basecolor")
    folder = os.path.join(kc.OUT_DIR, NAME, "baked")
    for key in VARIANTS:
        node.image = colours[key]
        kc.export_glb(NAME if key == "black" else "%s_%s" % (NAME, key), [low, lens])
        still(os.path.join(folder, "%s_quarter.png" % key), [low, lens], Vector((0.42, 0.30, 0.16 + lift / 1000.0)),
              Vector((0, 0.02, lift / 1000.0)), 0.36)
    node.image = colours["black"]
    # keep only the baked maps (the variants' base colours ride along as fake users) for textures/
    baked = set(images.values()) | set(colours.values())
    for obj in body_high:
        bpy.data.objects.remove(obj)
    for img in list(bpy.data.images):
        if img in baked:
            img.use_fake_user = True
        elif img.type == "IMAGE":
            bpy.data.images.remove(img)
    kc.save_blend(NAME)
    kc.render_iteration(NAME, "baked", [low, lens])
    print("goggles: low %d tris, %s mm" % (kc.tris([low, lens]), kc.dimensions_mm([low, lens])))


def bake_basecolour(low, high, name, extrusion, max_ray, size=1024, margin=4):
    """One more base-colour map on the low mesh's UVs (the variant now on the high objects); the low
    mesh's baked material is put back afterwards."""
    scene = bpy.context.scene
    previous = scene.render.engine
    scene.render.engine = "CYCLES"
    kc._use_gpu(scene)
    scene.cycles.samples = 16
    scene.cycles.use_denoising = False
    scene.cycles.use_adaptive_sampling = False
    image = bpy.data.images.new(name, size, size, alpha=False)
    image.colorspace_settings.name = "sRGB"
    keep = list(low.data.materials)
    target = kc._target_material(name + "_target")
    low.data.materials.clear()
    low.data.materials.append(target)
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in high:
        o.hide_set(False)
        o.hide_render = False
        o.select_set(True)
    low.select_set(True)
    bpy.context.view_layer.objects.active = low
    nodes = kc._set_target([target], image)
    sampled = [slot.material for o in high for slot in o.material_slots]
    with kc._Swap(sampled, "Base Color"):
        bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, margin=margin, margin_type="EXTEND",
                            use_clear=True, target="IMAGE_TEXTURES", uv_layer=low.data.uv_layers.active.name,
                            cage_extrusion=extrusion, max_ray_distance=max_ray)
    low.data.materials.clear()
    for mat in keep:
        low.data.materials.append(mat)
    bpy.data.materials.remove(target)
    image.pack()
    scene.render.engine = previous
    print("goggles: baked %s" % name)
    return image


main()
