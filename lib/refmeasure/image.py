import os

import bpy
import numpy as np


def _encode_srgb(rgb):
    rgb = np.clip(rgb, 0.0, 1.0)
    return np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.power(rgb, 1 / 2.4) - 0.055)


def load(path):
    path = os.path.abspath(path)
    if not os.path.isfile(path):
        raise FileNotFoundError(path)
    img = bpy.data.images.load(path, check_existing=False)
    try:
        w, h = img.size
        ch = img.channels
        if w == 0 or h == 0:
            raise ValueError("cannot read image %s" % path)
        a = np.empty(w * h * ch, dtype=np.float32)
        img.pixels.foreach_get(a)
        linear = img.is_float and img.colorspace_settings.name.lower().startswith("srgb")
    finally:
        bpy.data.images.remove(img)
    a = a.reshape(h, w, ch)[::-1]
    if ch < 3:
        a = np.concatenate([np.repeat(a[..., :1], 3, axis=2), a[..., 1:]], axis=2)
    if a.shape[2] == 3:
        a = np.concatenate([a, np.ones((h, w, 1), np.float32)], axis=2)
    if linear:
        a[..., :3] = _encode_srgb(a[..., :3])
    return np.ascontiguousarray(a, dtype=np.float32)


def save(path, pixels):
    a = np.asarray(pixels)
    if a.dtype == np.uint8:
        a = a.astype(np.float32) / 255.0
    a = np.clip(a.astype(np.float32), 0.0, 1.0)
    if a.ndim == 2:
        a = np.repeat(a[..., None], 3, axis=2)
    h, w, ch = a.shape
    if ch not in (3, 4):
        raise ValueError("expected RGB or RGBA, got %d channels" % ch)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :ch] = a
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img = bpy.data.images.new("refmeasure", w, h, alpha=ch == 4)
    try:
        img.pixels.foreach_set(np.ascontiguousarray(rgba[::-1]).ravel())
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
    finally:
        bpy.data.images.remove(img)
    return path
