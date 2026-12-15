import numpy as np


def flatten(rgba, background=1.0):
    if rgba.shape[2] < 4:
        return rgba[..., :3]
    a = rgba[..., 3:4]
    return rgba[..., :3] * a + background * (1.0 - a)


def dark(rgb, threshold):
    return rgb[..., :3].mean(axis=2) < threshold


def alpha(rgba, threshold=0.5):
    if rgba.shape[2] < 4:
        return np.ones(rgba.shape[:2], bool)
    return rgba[..., 3] > threshold


def colour(rgb, rgb255, tol255):
    values = np.rint(rgb[..., :3] * 255.0)
    return (np.abs(values - np.asarray(rgb255, np.float32)) <= tol255).all(axis=2)


def check_box(box, shape):
    h, w = shape[:2]
    if box is None:
        return (0, 0, w, h)
    x0, y0, x1, y1 = (int(v) for v in box)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
    if x1 <= x0 or y1 <= y0:
        raise ValueError("box %s is empty inside a %d x %d image" % (list(box), w, h))
    return (x0, y0, x1, y1)


def boxed(mask, box):
    x0, y0, x1, y1 = check_box(box, mask.shape)
    out = np.zeros_like(mask)
    out[y0:y1, x0:x1] = mask[y0:y1, x0:x1]
    return out


def edge(mask):
    p = np.pad(mask, 1, constant_values=False)
    inner = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    return mask & ~inner


def describe(kind, **values):
    d = {"kind": kind}
    d.update(values)
    return d
