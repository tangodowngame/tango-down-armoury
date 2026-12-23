"""Generic suppressors. Origin: the middle of the rear face, on the bore, can along -Y."""
import math

from weapon_kit import mesh
from weapon_kit.scene import finish

from .placing import fitted
from .shading import material

mm = mesh.mm_


def _turned(bm, rings, segs):
    """Rings of (t, r) or (t, r, notch depth, every nth vertex), closed at both ends."""
    out = []
    for t, r, *notch in rings:
        depth, every = notch or (0.0, 1)
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            rr = r - depth if depth and i % every == 0 else r
            ring.append((rr * math.cos(a), -t, rr * math.sin(a)))
        out.append(ring)
    mesh.loft(bm, out)


def _dark(bm, r, t0, t1):
    for f in bm.faces:
        if all(math.hypot(v.co.x, v.co.z) < r + mm(0.05) and t0 < -v.co.y < t1
               for v in f.verts):
            f.material_index = 1


class RifleCan:
    """5.56 to 7.62 mm. Its throat slips over a flash hider up to 23.5 mm across and THROAT
    long, so nothing on the gun is taken off: `seat` is how far behind the muzzle it sits."""

    SET, SUFFIX = "RifleCan", "_RifleCan"
    LENGTH, R = mm(190.0), mm(19.0)
    THROAT_R, THROAT = mm(12.2), mm(84.0)
    BORE_R, BORE = mm(4.2), mm(45.0)
    COLLAR, CAP = mm(27.0), mm(15.0)
    SEGS = 36

    @classmethod
    def build(cls, bm):
        L, R, c, k = cls.LENGTH, cls.R, cls.COLLAR, L_cap(cls)
        rings = [(cls.THROAT, cls.THROAT_R), (mm(1.0), cls.THROAT_R), (0, cls.THROAT_R + mm(1.0)),
                 (0, mm(16.4)), (mm(1.2), mm(17.4)), (mm(3.0), mm(17.4)),
                 (mm(4.2), mm(18.6), mm(1.3), 3), (c - mm(4.0), mm(18.6), mm(1.3), 3),
                 (c - mm(2.8), mm(17.4)), (c - mm(0.8), mm(17.4)), (c, R - mm(0.6)),
                 (c + mm(0.6), R), (c + mm(34.0), R), (c + mm(34.5), R - mm(0.6)),
                 (c + mm(36.0), R - mm(0.6)), (c + mm(36.5), R), (k - mm(1.4), R),
                 (k - mm(0.8), R - mm(0.7)), (k, R - mm(0.7)), (k + mm(0.6), R - mm(0.1), mm(1.4), 6),
                 (L - mm(4.0), R - mm(0.1), mm(1.4), 6), (L - mm(1.2), mm(16.6)), (L, mm(15.2)),
                 (L, mm(8.2)), (L - mm(2.4), mm(6.6)), (L - mm(2.4), cls.BORE_R + mm(0.6)),
                 (L - mm(3.0), cls.BORE_R), (L - cls.BORE, cls.BORE_R)]
        _turned(bm, rings, cls.SEGS)
        _dark(bm, cls.BORE_R, L - cls.BORE - mm(1), L - mm(2.9))
        _dark(bm, cls.THROAT_R, mm(0.9), cls.THROAT + mm(1))
        y0, y1 = -mm(23.0), -mm(5.0)
        lever = [(y0, -mm(3.6), mm(1.5)), (y1, -mm(3.6), mm(1.5)), (y1, mm(3.6), mm(1.5)),
                 (y0, mm(3.6), mm(1.5))]
        mesh.slab(bm, lever, -mm(20.6), -mm(16.5), mm(1.0), steps=1, segs=2)

    @classmethod
    def place(cls, collection, prefix, muzzle, seat, parent=None):
        assert seat < cls.THROAT, "the muzzle device is longer than the can's throat"
        x, y, z = muzzle
        ob = fitted(prefix + cls.SUFFIX, collection, cls.build,
                    [material("CanBlack"), material("Bore")], (x, y + seat, z), parent)
        _finish(ob)
        return ob


class PistolCan:
    """9 mm to .45. Slim enough (30 mm) to leave the pistol's own sights usable. It comes with
    the threaded end of the longer barrel it needs: `crown` is the plain barrel's muzzle, and
    `gap` how far ahead of it the can's rear face stands, clear of the slide."""

    SET, SUFFIX, THREAD = "PistolCan", "_PistolCan", "_PistolThread"
    LENGTH, R = mm(168.0), mm(15.0)
    BORE_R, BORE = mm(5.4), mm(45.0)
    THREAD_R, SPIGOT_R, THREAD_BORE_R = mm(6.75), mm(5.9), mm(4.7)
    SPIGOT, SOCKET = mm(4.0), mm(12.0)
    REACH = mm(10.0)
    COLLAR, CAP = mm(24.0), mm(11.0)
    SEGS = 32

    @classmethod
    def build(cls, bm):
        L, R, c, k = cls.LENGTH, cls.R, cls.COLLAR, L_cap(cls)
        t = cls.THREAD_R + mm(0.35)
        rings = [(cls.SOCKET, t), (mm(0.8), t), (0, t + mm(0.8)), (0, mm(10.2)),
                 (mm(1.0), mm(11.2)), (mm(4.0), mm(11.2)), (mm(5.6), mm(13.6)),
                 (mm(6.6), mm(14.7), mm(0.9), 2), (c - mm(3.6), mm(14.7), mm(0.9), 2),
                 (c - mm(2.6), mm(13.8)), (c - mm(0.8), mm(13.8)), (c, R - mm(0.5)),
                 (c + mm(0.5), R), (k - mm(1.2), R), (k - mm(0.7), R - mm(0.6)),
                 (k, R - mm(0.6)), (k + mm(0.5), R - mm(0.1), mm(1.1), 4),
                 (L - mm(3.0), R - mm(0.1), mm(1.1), 4), (L - mm(1.0), mm(13.2)), (L, mm(12.0)),
                 (L, mm(8.4)), (L - mm(1.8), mm(7.2)), (L - mm(1.8), cls.BORE_R + mm(0.6)),
                 (L - mm(2.4), cls.BORE_R), (L - cls.BORE, cls.BORE_R)]
        _turned(bm, rings, cls.SEGS)
        _dark(bm, cls.BORE_R, L - cls.BORE - mm(1), L - mm(2.3))
        _dark(bm, t, mm(0.7), cls.SOCKET + mm(1))

    @classmethod
    def thread(cls, bm):
        r, s = cls.THREAD_R, cls.SPIGOT_R
        rings = [(-cls.SPIGOT, cls.THREAD_BORE_R), (-cls.SPIGOT, s), (mm(1.2), s), (mm(1.2), r)]
        t = mm(1.7)
        while t < cls.REACH - mm(1.2):
            rings += [(t, r), (t + mm(0.5), r - mm(0.55))]
            t += mm(1.0)
        rings += [(cls.REACH - mm(0.7), r - mm(0.1)), (cls.REACH, r - mm(0.8)),
                  (cls.REACH, cls.THREAD_BORE_R)]
        mesh.lathe(bm, rings, (0, 0, 0), (0, -1, 0), 24, closed=True)

    @classmethod
    def place(cls, collection, prefix, crown, gap, parent=None):
        x, y, z = crown
        th = fitted(prefix + cls.THREAD, collection, cls.thread, material("Steel"), crown, parent)
        ob = fitted(prefix + cls.SUFFIX, collection, cls.build,
                    [material("CanBlack"), material("Bore")], (x, y - gap, z), th)
        for o in (th, ob):
            _finish(o)
        return ob


def L_cap(can):
    return can.LENGTH - can.CAP


def _finish(ob):
    finish(ob, mm(0.3), segments=1, angle=40)
    ob.modifiers.remove(ob.modifiers["Bevel"])
    ob.data.set_sharp_from_angle(angle=math.radians(28.0))
