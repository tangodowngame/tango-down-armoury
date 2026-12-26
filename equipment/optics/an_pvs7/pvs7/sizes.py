"""Sizes in millimetres. X runs to the wearer's right, Y forwards and Z up.

Two frames. The mount is drawn in the helmet's: its origin is the helmet's socket.head. The goggles are drawn along
the wearer's line of sight, from the point between the eyes, because the helmet sits 6 degrees nose down on the head.
"""
import math

from mathutils import Matrix, Vector

MM = 0.001

# The helmet on the wearer: its socket.head is 22 above and 6 behind the wearer's, pitched 6 degrees front down.
SEAT_UP, SEAT_BACK, SEAT_PITCH = 22.0, 6.0, 6.0
HELMET_TO_WEARER = (Matrix.Translation((0, -SEAT_BACK, SEAT_UP)) @ Matrix.Rotation(math.radians(-SEAT_PITCH), 4, "X"))
WEARER = HELMET_TO_WEARER.inverted()
# The front of the eyes, level with the wearer's socket.head and this far in front of it.
EYE_AHEAD = 87.2
SIGHT = WEARER @ Matrix.Translation((0, EYE_AHEAD, 0))
# The helmet's socket.goggles, measured from its socket.head: pitched back, so that worn goggles look up.
SOCKET_GOGGLES, SOCKET_PITCH = (0.0, -1.6, 12.5), 28.6

EYE_HALF = 32.0
EYE_RELIEF = 20.5

# The helmet's front, read off the armoury's own model: how far forward its cover reaches at a height, by distance
# from the middle, then the rim's lowest point and its inner face.
SHELL_X = (0, 8, 16, 24, 32, 40)
SHELL_Z = (24, 30, 36, 42, 48, 54, 60, 66, 72, 78)
SHELL_Y = ((125.9, 133.6, 133.8, 131.4, 127.7, 123.8, 119.6, 115.3, 111.0, 106.4),
           (125.9, 133.1, 132.9, 130.5, 126.9, 122.9, 118.9, 114.6, 110.4, 105.8),
           (125.7, 132.0, 131.6, 129.1, 125.4, 121.5, 117.6, 113.2, 109.0, 104.4),
           (125.4, 130.1, 129.3, 126.8, 123.3, 119.4, 115.4, 111.1, 106.7, 102.1),
           (124.2, 127.3, 126.0, 123.2, 119.8, 116.0, 112.2, 108.0, 103.5, 98.7),
           (121.9, 123.9, 122.1, 119.2, 115.7, 112.0, 107.9, 103.6, 99.0, 94.0))
RIM_LOW = (23.5, 23.4, 22.6, 21.8, 20.4, 18.6)
RIM_IN = (120.0, 119.4, 118.2, 116.1, 112.9, 109.2)
# Over the crown on the middle line: distance from CROWN (y, z) by angle up from the front.
CROWN = (0.0, 20.0)
OVER = ((20, 125.2), (30, 120.7), (40, 118.2), (50, 116.2), (60, 113.7), (70, 110.6), (80, 108.2), (90, 107.3), (100, 106.9),
        (110, 108.2), (120, 110.9), (130, 113.4), (140, 117.4), (150, 120.9), (160, 123.1), (170, 125.9), (180, 128.6),
        (185, 132.4), (190, 137.0), (195, 139.4), (200, 140.8), (207, 147.0))
NAPE_RIM, NAPE_IN, NAPE_OUT = -61.4, -120.6, -131.2

GAP = 1.5
PLATE = 2.4
HINGE = Vector((0.0, 146.0, 52.0))

# The goggles, along the sight.
LENS_Z = -12.0
BODY_BACK = 42.0
SWITCH = (-46.0, -4.0)
LAMP = (33.0, 11.0)
BATTERY = (84.0, -6.0)
FRONT = 165.5


def _between(xs, ys, x):
    x = min(max(x, xs[0]), xs[-1])
    i = max(k for k in range(len(xs) - 1) if xs[k] <= x)
    t = (x - xs[i]) / (xs[i + 1] - xs[i])
    return ys[i] + (ys[i + 1] - ys[i]) * t


def shell_front(x, z):
    return _between(SHELL_X, [_between(SHELL_Z, row, z) for row in SHELL_Y], abs(x))


def rim_low(x):
    return _between(SHELL_X, RIM_LOW, abs(x))


def rim_inside(x):
    return _between(SHELL_X, RIM_IN, abs(x))


def over_crown(angle, off):
    r = _between(*zip(*OVER), angle) + off
    a = math.radians(angle)
    return Vector((0.0, CROWN[0] + r * math.cos(a), CROWN[1] + r * math.sin(a)))


def smooth(points, x):
    """A smooth curve through rows of (x, value, value...), flat at both ends."""
    xs = [p[0] for p in points]
    x = min(max(x, xs[0]), xs[-1])
    i = max(k for k in range(len(xs) - 1) if xs[k] <= x)
    h, t = xs[i + 1] - xs[i], (x - xs[i]) / (xs[i + 1] - xs[i])

    def slope(k, c):
        if k in (0, len(xs) - 1):
            return 0.0
        a, b = ((points[k][c] - points[k - 1][c]) / (xs[k] - xs[k - 1]), (points[k + 1][c] - points[k][c]) / (xs[k + 1] - xs[k]))
        return 0.0 if a * b <= 0 else 2 * a * b / (a + b)

    return [((2 * t ** 3 - 3 * t ** 2 + 1) * points[i][c] + (t ** 3 - 2 * t ** 2 + t) * h * slope(i, c)
             + (3 * t ** 2 - 2 * t ** 3) * points[i + 1][c] + (t ** 3 - t ** 2) * h * slope(i + 1, c))
            for c in range(1, len(points[0]))]
