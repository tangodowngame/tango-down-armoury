"""The hooded post on its tower and the tangent leaf on its block."""
from .. import mesh
from ..mesh import mm_ as mm
from ..shapes import across, side_slab, turned
from . import placed, traced

# from the front sight's drum: its column, and the bore's row
TOWER = traced((1944, 121.5), [
    (1893, 121.5), (1893, 101, 1), (1921, 36, 3), (1922.5, 30, 0), (1963.5, 30, 0), (1963.5, 121.5)])
WINDOW = traced((1944, 121.5), [(1919, 67, 2.4), (1944, 67, 3), (1952, 74, 3), (1952, 91.5, 2.6),
                                (1916, 91.5, 2.6), (1911, 84, 2)])
FOOT = traced((1944, 121.5), [(1893.5, 121.5), (1893.5, 143, 1.5), (1917, 144, 3), (1933, 154, 3),
                              (1957, 154, 3), (1967, 135, 2), (1967, 121.5)])
DRUM_UP = mm(33.3)
EARS = (mm(-8.6), mm(9.0))  # the hood's front and rear from the drum

# from the leaf's pivot
BLOCK = traced((1190, 17.5), [
    (1083, 36, 0.6), (1121, 36, 4), (1135, 30, 3), (1236, 30, 0.8), (1236, 87, 0), (1137, 87, 0),
    (1137, 71, 0), (1092, 71, 0.6), (1092, 50, 0.6), (1083, 46, 0.6)])
RAMP = traced((1190, 17.5), [
    (1085, 40, 0), (1086, 30, 1), (1112, 29, 6), (1158, 20.5, 4), (1167.5, 11, 1.5), (1212, 10.8, 5),
    (1234.5, 14, 5), (1235.2, 40, 0)])
LEAF = traced((1190, 17.5), [
    (1087, 10.5, 0.2), (1196, 10.0, 2.5), (1198, 23, 2.5), (1160, 18.0, 0.5), (1087, 17.8, 0.2)])
NOTCH_PLATE = traced((1190, 17.5), [(1077, 3.4, 0.8), (1086, 5.5, 1.5), (1090, 11, 0.4), (1090, 18, 0.4),
                                    (1086, 21, 0.5), (1078, 21, 0.4)])
SLIDER = traced((1190, 17.5), [(1099.5, 13.5)])[0][:2]
LEVER_PIVOT = traced((1190, 17.5), [(1221, 23.5)])[0][:2]
LEVER = traced((1190, 17.5), [
    (1206, 23, 1), (1189, 40, 0.5), (1170.5, 51.5, 0.6), (1181.5, 64.5, 2), (1196, 58, 0.6), (1232, 37, 3),
    (1234.5, 24, 5), (1222, 11, 5), (1212, 14, 4)])
SWEEP = mm(23.6)


def tower(bm, y, z, half=mm(8.4), foot=mm(6.5), collar=mm(9.6), hood=(mm(9.6), mm(7.7)), segs=28):
    """The sight's base on the barrel. y is the drum's place along the gun, z the bore."""
    e = mm(0.8)
    y0, y1 = y - mm(10.6), y + mm(22.4)
    turned(bm, [(y0, collar - e), (y0 + e, collar), (y1 - e, collar), (y1, collar - e)], z, segs)
    mesh.slab(bm, placed(TOWER, (y, z)), -half, half, mm(1.2), steps=1)
    mesh.slab(bm, placed(FOOT, (y, z)), -foot, foot, mm(1.6), steps=2)
    r, r_in = hood
    y0, y1 = y + EARS[0], y + EARS[1]
    turned(bm, [(y0, r_in), (y0, r - e), (y0 + e, r), (y1 - e, r), (y1, r - e), (y1, r_in)],
           hood_z(z, r), segs, closed=True)


def hood_z(z, r):
    """The hood's axis: its top stands 51.4 mm over the bore."""
    return z + mm(51.4) - r


def tower_cuts(bm, y, z, hood=(mm(9.6), mm(7.7)), gap=mm(4.4)):
    mesh.slab(bm, placed(WINDOW, (y, z)), -mm(15), mm(15), 0.0, segs=4)
    zc = hood_z(z, hood[0])
    y0, y1 = y + EARS[0] - mm(6), y + EARS[1] + mm(12)
    turned(bm, [(y0, hood[1]), (y1, hood[1])], zc, 28)
    mesh.box(bm, (-gap, y0, zc), (gap, y1, zc + mm(20)))


def post(bm, y, z, drum_r=mm(4.6), half=mm(8.4), tip=mm(48.6)):
    """The elevation drum through the tower and the post standing on it."""
    for s in (1, -1):
        across(bm, (y, z + DRUM_UP), drum_r, s * mm(2), s * (half + mm(1.2)), 20, mm(0.4))
    low = mm(33)
    mesh.lathe(bm, [(0, mm(2.6)), (mm(6.8), mm(2.6)), (mm(7.6), mm(1.1)), (tip - low, mm(1.0))],
               (0, y, z + low), (0, 0, 1), 10)


def rear_block(bm, at, half=mm(11.3), ramp=(mm(6.4), mm(10.2))):
    """The leaf's block with a cam up each side; `at` is the leaf's pivot."""
    mesh.slab(bm, placed(BLOCK, at), -half, half, mm(1.0), steps=1)
    # what the top cover's front end sits in
    mesh.slab(bm, placed(traced((1190, 17.5), [(1078, 41), (1140, 41), (1140, 88), (1078, 88)]), at), -mm(9.2),
              mm(9.2), mm(0.8), steps=1)
    for s in (1, -1):
        side_slab(bm, s, placed(RAMP, at), *ramp, mm(0.6))


def rear_block_cuts(bm, at, half=mm(11.3), depth=mm(1.0)):
    """The round recess the gas tube's lever swings in, on the right."""
    y, z = at[0] + LEVER_PIVOT[0], at[1] + LEVER_PIVOT[1]
    mesh.cylinder(bm, (-half + depth, y, z), (-half - mm(6), y, z), SWEEP, 40)


def leaf_pin(bm, at, reach=mm(11.3)):
    for s in (1, -1):
        across(bm, at, mm(2.3), s * mm(5.9), s * reach, 14, mm(0.6))


def lever(bm, at, x):
    """The lever that locks the gas tube, folded down the block's right side."""
    side_slab(bm, -1, placed(LEVER, at), x, x + mm(2.8), mm(0.5))
    y, z = at[0] + LEVER_PIVOT[0], at[1] + LEVER_PIVOT[1]
    mesh.lathe(bm, [(mm(1.6), mm(5.6)), (mm(3.4), mm(5.6)), (mm(4.6), mm(4.6)), (mm(5.6), mm(2.8)), (mm(6.0), mm(1.0))],
               (-x, y, z), (-1, 0, 0), 20)
    tip = traced((1190, 17.5), [(1174, 53, 1), (1186, 48.5, 2), (1194, 57, 1), (1182.5, 62.5, 1.5)])
    side_slab(bm, -1, placed(tip, at), x + mm(2.1), x + mm(4.4), mm(0.5))


def leaf(bm, at, half=mm(5.6)):
    mesh.slab(bm, placed(LEAF, at), -half, half, mm(0.4), steps=1)
    mesh.slab(bm, placed(NOTCH_PLATE, at), -half - mm(1.0), half + mm(1.0), mm(0.4), steps=1)


def leaf_cuts(bm, at, half=mm(5.6), clicks=8):
    y, z = placed(NOTCH_PLATE, at)[0][:2]
    top = z + mm(0.3)
    w, deep = mm(0.95), mm(2.0)
    mesh.extrude_y(bm, [(-w, top + mm(3)), (-w, top - deep), (w, top - deep), (w, top + mm(3))],
                   y - mm(12), y + mm(6))
    # the slider's clicks down both edges
    for k in range(clicks):
        c = traced((1190, 17.5), [(1114 + 6.4 * k, 0), (1117.4 + 6.4 * k, 0)])
        for s in (1, -1):
            x0, x1 = sorted((s * (half - mm(1.1)), s * (half + mm(3))))
            mesh.box(bm, (x0, at[0] + c[1][0], at[1] - mm(4)), (x1, at[0] + c[0][0], at[1] + mm(6)))


def slider(bm, at, half=mm(5.6)):
    y, z = at[0] + SLIDER[0], at[1] + SLIDER[1]
    x = half + mm(1.7)
    mesh.box(bm, (-x, y - mm(3.4), z - mm(3.6)), (x, y + mm(3.4), z + mm(2.6)))
    for s in (1, -1):
        r = mm(4.4)
        mesh.lathe(bm, [(0, r - mm(0.5)), (mm(0.5), r), (mm(4.4), r), (mm(5.0), r - mm(0.7)), (mm(5.3), r * 0.5)],
                   (s * (x - mm(0.6)), y, z), (s, 0, 0), 18)
