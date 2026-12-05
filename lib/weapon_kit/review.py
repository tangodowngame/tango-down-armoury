import os
from collections import namedtuple

import bpy
import numpy as np
from mathutils import Matrix, Vector

GREY = (0.42, 0.43, 0.45)
CAMERA = "ReviewCamera"
WORLD = "ReviewWorld"

Beside = namedtuple("Beside", "tag picture span lift")


def dark_on_light(rgb):
    return rgb.mean(axis=2) < 0.6


def _setup(scene, transparent=True):
    scene.render.engine = "BLENDER_WORKBENCH"
    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "MATERIAL"
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_object_outline = False
    scene.render.film_transparent = transparent
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    scene.view_settings.view_transform = "Standard"
    if scene.world is None:
        scene.world = bpy.data.worlds.new(WORLD)
    scene.world.color = GREY


def camera(scene, eye, target, ortho=None, lens=50, up=(0, 0, 1)):
    cam = bpy.data.objects.get(CAMERA)
    if cam is None:
        cam = bpy.data.objects.new(CAMERA, bpy.data.cameras.new(CAMERA))
        scene.collection.objects.link(cam)
    eye, target = Vector(eye), Vector(target)
    cam.location = eye
    b = (eye - target).normalized()
    r = Vector(up).cross(b).normalized()
    u = b.cross(r)
    cam.rotation_euler = Matrix((r, u, b)).transposed().to_euler()
    cam.data.type = "ORTHO" if ortho else "PERSP"
    if ortho:
        cam.data.ortho_scale = ortho
    else:
        cam.data.lens = lens
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.clip_start, cam.data.clip_end = 0.005, 20
    scene.camera = cam
    return cam


def render(scene, path, w, h):
    scene.render.resolution_x, scene.render.resolution_y = int(w), int(h)
    scene.render.resolution_percentage = 100
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    return path


def load(path):
    img = bpy.data.images.load(path, check_existing=False)
    w, h = img.size
    a = np.empty(w * h * img.channels, dtype=np.float32)
    img.pixels.foreach_get(a)
    ch = img.channels
    bpy.data.images.remove(img)
    a = a.reshape(h, w, ch)[::-1]
    if ch == 3:
        a = np.concatenate([a, np.ones((h, w, 1), np.float32)], axis=2)
    return a


def save(path, rgb):
    h, w = rgb.shape[:2]
    img = bpy.data.images.new("sheet", w, h, alpha=True)
    rgba = np.ones((h, w, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(rgba[::-1].ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    bpy.data.images.remove(img)


def _shrink(a, k):
    h, w = a.shape[0] // k * k, a.shape[1] // k * k
    return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean(axis=(1, 3))


def cleanup():
    ob = bpy.data.objects.get(CAMERA)
    if ob:
        bpy.data.objects.remove(ob)
    w = bpy.data.worlds.get(WORLD)
    if w:
        bpy.context.scene.world = None
        bpy.data.worlds.remove(w)


class Review:

    def __init__(self, frame, collections, joins=None, beside=None, threeq=None, scale=0.5,
                 reference_mask=dark_on_light):
        self.frame = frame
        self.collections = tuple(collections)
        self.joins_ = dict(joins or {})
        self.beside_ = beside
        self.threeq = threeq
        self.scale = scale
        self.reference_mask = reference_mask
        self.side_name = "right" if frame.SIDE < 0 else "left"
        self.other_name = "left" if frame.SIDE < 0 else "right"

    def bounds(self):
        from . import build
        return build.bounds([n for n in self.collections
                             if not bpy.data.collections[n].hide_render])

    def _framing(self, whole=False):
        f = self.frame
        c = Vector((0.0, f.Y(f.ref_w / 2), f.Z(f.ref_h / 2)))
        width, w, h = f.px(f.ref_w), f.ref_w * self.scale, f.ref_h * self.scale
        if whole:
            lo, hi = self.bounds()
            if lo.y < c.y - width / 2 or hi.y > c.y + width / 2:
                c.y = (lo.y + hi.y) / 2
                k = max(1.0, (hi.y - lo.y) * 1.04 / width)
                width, w = width * k, w * k
        return c, width, w, h

    def side(self, scene, path, whole=False):
        _setup(scene)
        c, width, w, h = self._framing(whole)
        camera(scene, c + Vector((self.frame.SIDE, 0, 0)), c, ortho=width)
        return render(scene, path, w, h)

    def compare(self, rendered, path):
        ref = _shrink(load(self.frame.reference), int(round(1 / self.scale)))
        ren = load(rendered)
        h, w = min(ref.shape[0], ren.shape[0]), min(ref.shape[1], ren.shape[1])
        ref, ren = ref[:h, :w], ren[:h, :w]
        ref_mask = self.reference_mask(ref[..., :3])
        ren_mask = ren[..., 3] > 0.5
        inter = (ref_mask & ren_mask).sum()
        union = (ref_mask | ren_mask).sum()
        over = np.ones((h, w, 3), np.float32)
        over[ref_mask & ren_mask] = (0.45, 0.45, 0.45)
        over[ref_mask & ~ren_mask] = (0.2, 0.4, 0.95)
        over[~ref_mask & ren_mask] = (0.95, 0.25, 0.2)
        shown = ren[..., :3] * ren[..., 3:4] + 1.0 * (1 - ren[..., 3:4])
        save(path, np.concatenate([ref[..., :3], shown, over], axis=0))
        return {"iou": round(float(inter / union), 4),
                "picture_only": int((ref_mask & ~ren_mask).sum()),
                "render_only": int((~ref_mask & ren_mask).sum())}

    def beside(self, scene, out):
        b = self.beside_
        _setup(scene)
        lo, hi = self.bounds()
        ref = load(b.picture)
        h, w = ref.shape[:2]
        span = (hi.y - lo.y) / b.span
        c = (lo + hi) / 2
        c.z += span * h / w * b.lift
        path = os.path.join(out, self.other_name + ".png")
        camera(scene, (-self.frame.SIDE, c.y, c.z), (0.0, c.y, c.z), ortho=span)
        render(scene, path, w, h)
        ren = load(path)
        shown = ren[..., :3] * ren[..., 3:4] + 1.0 * (1 - ren[..., 3:4])
        save(os.path.join(out, "%s_vs_%s.png" % (self.other_name, b.tag)),
             np.concatenate([ref[..., :3], shown], 0))

    def views(self, scene, out):
        _setup(scene)
        lo, hi = self.bounds()
        c = (lo + hi) / 2
        length = hi.y - lo.y
        across = max(hi.x - lo.x, hi.z - lo.z) * 1.15
        shots = {"front": ((0, -2, 0), across, (0, 0, 1), (1000, 1000)),
                 "rear": ((0, 2, 0), across, (0, 0, 1), (1000, 1000)),
                 "top": ((0, 0, 2), length * 1.05, (1, 0, 0), (2000, 500)),
                 "underside": ((0, 0, -2), length * 1.05, (-1, 0, 0), (2000, 500))}
        for name, (d, scale, up, (w, h)) in shots.items():
            camera(scene, c + Vector(d), c, ortho=scale, up=up)
            render(scene, os.path.join(out, name + ".png"), w, h)

    def joins(self, scene, out):
        _setup(scene, transparent=False)
        for name, (t, off, lens) in self.joins_.items():
            t = Vector(t)
            camera(scene, t + Vector(off), t, lens=lens)
            render(scene, os.path.join(out, name + ".png"), 1400, 900)

    def shots(self, scene, out):
        os.makedirs(out, exist_ok=True)
        self.side(scene, os.path.join(out, self.side_name + ".png"), whole=True)
        c, width, w, h = self._framing(whole=True)
        camera(scene, c + Vector((-self.frame.SIDE, 0, 0)), c, ortho=width)
        render(scene, os.path.join(out, self.other_name + ".png"), w, h)
        _setup(scene, transparent=False)
        t, off, lens = self.threeq
        t = Vector(t)
        camera(scene, t + Vector(off), t, lens=lens)
        render(scene, os.path.join(out, "threeq.png"), 1400, 900)

    cleanup = staticmethod(cleanup)
