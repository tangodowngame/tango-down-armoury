"""The command line a gun's build.py shares: build, bake, measure, review renders, studio
stills, save."""
import json
import os
import sys

import bpy
from mathutils import Vector

from . import build as kit
from . import scene, studio


def mm(v):
    return round(v * 1000, 1)


class Gun:
    """`measure` takes the Gun and returns its figures; `studio_views` maps a name to (target,
    camera offset, lens)."""

    def __init__(self, build, texture, measure, review, collections, options, studio_views,
                 blockout, master):
        self.build, self.texture, self.measure = build, texture, measure
        self.review, self.studio_views = review, studio_views
        self.collections, self.options = collections, options
        self.blockout, self.master = blockout, master

    def show_options(self, *names):
        for col in self.options:
            kit.show([col], col in names)

    def meshes(self):
        return [ob for col in self.collections if col not in (scene.CUTTERS, *self.options)
                for ob in bpy.data.collections[col].objects if ob.type == "MESH"]

    def bounds(self):
        dg = bpy.context.evaluated_depsgraph_get()
        corners = [ob.matrix_world @ Vector(c) for ob in self.meshes()
                   for c in ob.evaluated_get(dg).bound_box]
        return Vector(map(min, *corners)), Vector(map(max, *corners))

    def tris(self):
        tris = kit.all_tris(self.meshes())
        return {"tris": tris, "tris_total": sum(tris.values())}

    def run_studio(self, out):
        os.makedirs(out, exist_ok=True)
        sc = bpy.context.scene
        studio.setup(sc)
        for name, (target, offset, lens) in self.studio_views.items():
            studio.look(sc, os.path.join(out, name + ".png"), target, offset, lens=lens)
        studio.cleanup(sc)

    def run_review(self, out):
        os.makedirs(out, exist_ok=True)
        sc = bpy.context.scene
        side = os.path.join(out, self.review.side_name + ".png")
        self.review.side(sc, side)
        report = {"measured": self.measure(self),
                  "vs_reference": self.review.compare(
                      side, os.path.join(out, self.review.side_name + "_vs_reference.png"))}
        self.review.beside(sc, out)
        self.review.views(sc, out)
        self.review.joins(sc, out)
        with open(os.path.join(out, "measurements.json"), "w") as f:
            json.dump(report, f, indent=2)
        print(json.dumps(report, indent=2))

    def main(self):
        argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

        def arg(name, default=None):
            return argv[argv.index(name) + 1] if name in argv else default
        bake = "--bake" in argv
        out = arg("--out", self.master if bake else self.blockout)
        self.build()
        texel = self.texture() if bake else None
        if texel:
            print("TEXEL", json.dumps(texel))
        if "--measure" in argv:
            print(json.dumps(self.measure(self), indent=2))
        if "--review" in argv:
            self.run_review(arg("--review"))
        if "--studio" in argv:
            self.run_studio(arg("--studio"))
        self.review.cleanup()
        if "--options" in argv:
            self.show_options(*self.options)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
        print("wrote", out, os.path.getsize(out), "bytes")
