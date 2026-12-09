"""Study a third-party reference model so it can be rebuilt as code.

Run with Blender's Python (it has numpy; the system python has neither bpy nor numpy):

    blender -b --factory-startup --python-exit-code 1 --python tools/modelstudy.py -- COMMAND ...

Commands (each writes to --out, default out/armour/study/<stem>/):

    report FILE                     parts, bounds, materials, UVs, texel density, thickness
    sections FILE --axis z --count N  planar slices, outer profiles, SVG on a 10 mm grid
    views FILE                      orthographic silhouettes and textured renders with a mm grid
    compare FILE BUILT              slices and silhouettes of a build against the reference

The study frame, whatever the file's own axes: millimetres, X to the model's right,
Y forward (the game's -Z), Z up. It is Blender's Z up, so the Armoury's game(x, y, z) maps
straight on to it. Use --up and --forward when a file arrives differently; `views` shows
which way the model faces.

Every command prints one stdout line, MODELSTUDY_JSON {...}, and exits 1 when "ok" is false
(or, for compare, when --gate is given and a threshold fails).
"""
import argparse
import fnmatch
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))

from refmeasure import image as rm_image  # noqa: E402
from refmeasure import overlay as rm_overlay  # noqa: E402

PREFIX = "MODELSTUDY_JSON "
MM = 1000.0
VIEWS = ("front", "back", "left", "right", "top", "bottom", "quarter")
IOU_VIEWS = ("front", "back", "left", "right", "top", "bottom")
AXES = {"x": 0, "y": 1, "z": 2}
PLANE = {0: (1, 2), 1: (0, 2), 2: (0, 1)}  # axis sliced -> plane coordinates (u, v)
PLANE_NAMES = {0: "y,z", 1: "x,z", 2: "x,y"}
UNIT = {"+X": (1, 0, 0), "-X": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0),
        "+Z": (0, 0, 1), "-Z": (0, 0, -1)}


def emit(payload):
    sys.stdout.write(PREFIX + json.dumps(payload, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def say(text):
    sys.stdout.write(text + "\n")


def write_json(path, payload):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(payload, f, indent=1)
    return path


def r2(v, n=2):
    return round(float(v), n)


# ---------------------------------------------------------------- loading

def frame_matrix(up, forward):
    """Matrix taking the file's axes to the study frame (Z up, forward +Y)."""
    m = Matrix.Identity(4)
    if up == "Y":
        m = Matrix.Rotation(math.radians(90), 4, "X")
    f = m.to_3x3() @ Vector(UNIT[forward])
    f.z = 0
    if f.length < 1e-6:
        raise SystemExit("--forward %s lies along the up axis" % forward)
    phi = math.atan2(-f.x, f.y)
    return Matrix.Rotation(-phi, 4, "Z") @ m


def import_file(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".blend":
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            dst.objects = list(src.objects)
        for o in dst.objects:
            if o is not None:
                bpy.context.scene.collection.objects.link(o)
    else:
        raise SystemExit("unsupported file type %s (FBX, GLB, GLTF, OBJ, BLEND)" % ext)
    return [o for o in bpy.data.objects if o not in before]


def relocate_images(path):
    """Importers keep the path the artist had; find the files near the model instead."""
    base = os.path.dirname(os.path.abspath(path))
    roots = [base, os.path.dirname(base)]
    index = {}
    for root in roots:
        for dirpath, _dirs, files in os.walk(root):
            if "/out/" in dirpath or "/.git" in dirpath:
                continue
            for f in files:
                index.setdefault(f.lower(), os.path.join(dirpath, f))
    moved = []
    for img in bpy.data.images:
        if img.source != "FILE" or not img.filepath:
            continue
        current = bpy.path.abspath(img.filepath)
        if os.path.isfile(current):
            continue
        found = index.get(os.path.basename(current).lower())
        if found:
            img.filepath = found
            img.reload()
            moved.append(os.path.basename(found))
    return moved


def weld_components(me):
    """Per-vertex component number, joining vertices that share a place (seam splits)."""
    n = len(me.vertices)
    co = np.empty(n * 3, np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(n, 3)
    keys = np.round(co * 1e5).astype(np.int64)
    rep = {}
    first = np.empty(n, np.int64)
    for i, k in enumerate(map(tuple, keys)):
        first[i] = rep.setdefault(k, i)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    ed = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ed)
    for a, b in ed.reshape(-1, 2):
        ra, rb = find(int(first[a])), find(int(first[b]))
        if ra != rb:
            parent[ra] = rb
    comp = np.array([find(int(first[i])) for i in range(n)])
    labels = {}
    for c in comp:
        labels.setdefault(int(c), len(labels))
    comp = np.array([labels[int(c)] for c in comp], np.int64)
    # order the parts by bounding-box diagonal, biggest first
    diag = []
    for c in range(len(labels)):
        p = co[comp == c]
        diag.append(float(np.linalg.norm(p.max(axis=0) - p.min(axis=0))))
    order = np.argsort(-np.array(diag), kind="stable")
    rank = np.empty(len(order), np.int64)
    rank[order] = np.arange(len(order))
    return rank[comp]


def parse_selection(specs):
    """['Sphere', 'Sphere.001:0,2'] -> [(pattern, None or {part indices})]"""
    out = []
    for s in specs or []:
        if ":" in s:
            name, idx = s.rsplit(":", 1)
            out.append((name, {int(i) for i in idx.split(",") if i != ""}))
        else:
            out.append((s, None))
    return out


class Model:
    """A reference or a build, baked to the study frame in metres, one mesh per object."""

    def __init__(self, path, up="Z", forward=None, objects=None, shift_mm=(0, 0, 0),
                 align_to=None, fresh=True):
        self.path = os.path.abspath(path)
        if not os.path.isfile(self.path):
            raise SystemExit("no such file: %s" % path)
        if fresh:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.preferences.filepaths.save_version = 0
        new = import_file(self.path)
        self.relocated = relocate_images(self.path)
        forward = forward or ("+Y" if up == "Z" else "-Z")
        self.up, self.forward = up, forward
        N = frame_matrix(up, forward)
        dg = bpy.context.evaluated_depsgraph_get()
        meshes = [o for o in new if o.type == "MESH"]
        baked = []
        for o in meshes:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            me.transform(N @ o.matrix_world)
            baked.append((o, me))
        for o in new:
            if o.type != "MESH":
                bpy.data.objects.remove(o)
        selection = parse_selection(objects)
        self.skipped = []
        self.objects = []
        for o, me in baked:
            pid = weld_components(me)
            attr = me.attributes.new("part_id", "INT", "POINT")
            attr.data.foreach_set("value", pid.astype(np.int32))
            o.parent = None
            o.modifiers.clear()
            o.matrix_world = Matrix.Identity(4)
            o.data = me
            keep = None
            if selection:
                hits = [idx for pat, idx in selection if fnmatch.fnmatch(o.name, pat)]
                if not hits:
                    self.skipped.append(o.name)
                    bpy.data.objects.remove(o)
                    continue
                if all(h is not None for h in hits):
                    keep = set().union(*hits)
            if keep is not None:
                bm = bmesh.new()
                bm.from_mesh(me)
                kill = [v for v in bm.verts if int(pid[v.index]) not in keep]
                bmesh.ops.delete(bm, geom=kill, context="VERTS")
                bm.to_mesh(me)
                bm.free()
            self.objects.append(o)
        if not self.objects:
            raise SystemExit("no mesh objects left (--objects %s)" % objects)
        self.shift = Vector((0, 0, 0))
        if align_to is not None:
            lo, hi = self.bounds()
            self.shift = Vector(align_to) - (lo + hi) / 2
        self.shift += Vector(shift_mm) / MM
        if self.shift.length:
            for o in self.objects:
                o.data.transform(Matrix.Translation(self.shift))
        self.soup = Soup(self.objects)

    def bounds(self):
        pts = []
        for o in self.objects:
            n = len(o.data.vertices)
            if not n:
                continue
            co = np.empty(n * 3)
            o.data.vertices.foreach_get("co", co)
            pts.append(co.reshape(n, 3))
        pts = np.concatenate(pts)
        return Vector(pts.min(axis=0)), Vector(pts.max(axis=0))

    def centre(self):
        lo, hi = self.bounds()
        return (lo + hi) / 2


class Soup:
    """All triangles of the selected objects as numpy arrays, tagged by part."""

    def __init__(self, objects):
        V, T, tp = [], [], []
        self.parts = []
        pkey = {}
        base = 0
        for o in objects:
            me = o.data
            me.calc_loop_triangles()
            n = len(me.vertices)
            co = np.empty(n * 3)
            me.vertices.foreach_get("co", co)
            tri = np.empty(len(me.loop_triangles) * 3, np.int32)
            me.loop_triangles.foreach_get("vertices", tri)
            tri = tri.reshape(-1, 3)
            pid = np.empty(n, np.int32)
            me.attributes["part_id"].data.foreach_get("value", pid)
            for p in np.unique(pid[tri[:, 0]]) if len(tri) else []:
                pkey[(o.name, int(p))] = len(self.parts)
                self.parts.append((o.name, int(p)))
            tp.append(np.array([pkey[(o.name, int(p))] for p in pid[tri[:, 0]]], np.int64))
            V.append(co.reshape(n, 3))
            T.append(tri + base)
            base += n
        self.V = np.concatenate(V) if V else np.zeros((0, 3))
        self.T = np.concatenate(T) if T else np.zeros((0, 3), np.int64)
        self.tp = np.concatenate(tp) if tp else np.zeros(0, np.int64)

    def label(self, i):
        return "%s:%d" % self.parts[i]

    def tri_normals_areas(self):
        a, b, c = (self.V[self.T[:, i]] for i in range(3))
        n = np.cross(b - a, c - a)
        ln = np.linalg.norm(n, axis=1)
        return n / np.maximum(ln, 1e-18)[:, None], ln / 2

    def bounds(self, mask=None):
        T = self.T if mask is None else self.T[mask]
        p = self.V[np.unique(T)]
        return p.min(axis=0), p.max(axis=0)


def bounds_mm(lo, hi):
    return {"min": [r2(v * MM) for v in lo], "max": [r2(v * MM) for v in hi],
            "size": [r2((h - l) * MM) for l, h in zip(lo, hi)]}


# ---------------------------------------------------------------- report

def material_images(mat):
    """[(role, image)] for the image nodes of a material."""
    out = []
    if not mat or not mat.node_tree:
        return out
    for node in mat.node_tree.nodes:
        if node.type != "TEX_IMAGE" or not node.image:
            continue
        role = "unlinked"
        todo = [node]
        seen = set()
        while todo and role == "unlinked":
            n = todo.pop()
            for out_sock in n.outputs:
                for link in out_sock.links:
                    if link.to_node in seen:
                        continue
                    seen.add(link.to_node)
                    if link.to_node.type == "BSDF_PRINCIPLED":
                        role = link.to_socket.name
                    elif link.to_node.type == "NORMAL_MAP":
                        role = "Normal"
                    else:
                        todo.append(link.to_node)
        out.append((role, node.image))
    return out


def base_image(mat):
    imgs = material_images(mat)
    for role, img in imgs:
        if role == "Base Color":
            return img
    return imgs[0][1] if imgs else None


def raster_coverage(uv, res=512):
    """uv: (n, 3, 2). Returns (covered fraction of 0-1, overlapped fraction of covered)."""
    count = np.zeros((res, res), np.int16)
    for t in uv:
        lo = np.floor(t.min(axis=0) * res).astype(int)
        hi = np.ceil(t.max(axis=0) * res).astype(int)
        lo = np.clip(lo, 0, res)
        hi = np.clip(hi, 0, res)
        if hi[0] <= lo[0] or hi[1] <= lo[1]:
            continue
        xs = (np.arange(lo[0], hi[0]) + 0.5) / res
        ys = (np.arange(lo[1], hi[1]) + 0.5) / res
        gx, gy = np.meshgrid(xs, ys)
        (x0, y0), (x1, y1), (x2, y2) = t
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        a = ((y1 - y2) * (gx - x2) + (x2 - x1) * (gy - y2)) / den
        b = ((y2 - y0) * (gx - x2) + (x0 - x2) * (gy - y2)) / den
        inside = (a >= 0) & (b >= 0) & (a + b <= 1)
        count[lo[1]:hi[1], lo[0]:hi[0]] += inside
    covered = int((count > 0).sum())
    return (covered / float(res * res),
            (int((count > 1).sum()) / float(covered)) if covered else 0.0)


def uv_stats(o):
    me = o.data
    me.calc_loop_triangles()
    mats = list(me.materials)
    nt = len(me.loop_triangles)
    out = []
    if not nt:
        return out
    loops = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("loops", loops)
    loops = loops.reshape(-1, 3)
    mi = np.empty(nt, np.int32)
    me.loop_triangles.foreach_get("material_index", mi)
    tri_v = np.empty(nt * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri_v)
    tri_v = tri_v.reshape(-1, 3)
    n = len(me.vertices)
    co = np.empty(n * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(n, 3) * MM
    area_mm2 = np.linalg.norm(np.cross(co[tri_v[:, 1]] - co[tri_v[:, 0]],
                                       co[tri_v[:, 2]] - co[tri_v[:, 0]]), axis=1) / 2
    for layer in me.uv_layers:
        uvs = np.empty(len(me.loops) * 2, np.float32)
        layer.uv.foreach_get("vector", uvs)
        uvs = uvs.reshape(-1, 2)[loops]  # (nt, 3, 2)
        cover, overlap = raster_coverage(uvs)
        uv_area = np.abs((uvs[:, 1, 0] - uvs[:, 0, 0]) * (uvs[:, 2, 1] - uvs[:, 0, 1])
                         - (uvs[:, 2, 0] - uvs[:, 0, 0]) * (uvs[:, 1, 1] - uvs[:, 0, 1])) / 2
        entry = {"name": layer.name, "active": layer.active_render,
                 "uv_min": [r2(v, 4) for v in uvs.reshape(-1, 2).min(axis=0)],
                 "uv_max": [r2(v, 4) for v in uvs.reshape(-1, 2).max(axis=0)],
                 "coverage_of_0_1": r2(cover, 4), "overlap_fraction": r2(overlap, 4),
                 "overlaps": bool(overlap > 0.01),
                 "outside_0_1": bool(uvs.min() < -1e-4 or uvs.max() > 1 + 1e-4),
                 "texel_density_px_per_mm": {}}
        dens_all = []
        for slot in sorted(set(int(m) for m in mi)):
            mat = mats[slot] if slot < len(mats) else None
            img = base_image(mat)
            if not img or img.size[0] == 0:
                continue
            sel = (mi == slot) & (area_mm2 > 1e-6) & (uv_area > 0)
            d = np.sqrt(uv_area[sel] * img.size[0] * img.size[1] / area_mm2[sel])
            if len(d):
                entry["texel_density_px_per_mm"][mat.name] = {
                    "median": r2(np.median(d), 3), "p10": r2(np.percentile(d, 10), 3),
                    "p90": r2(np.percentile(d, 90), 3), "image": img.name}
                dens_all.append(d)
        if dens_all:
            entry["texel_density_px_per_mm"]["_all"] = r2(np.median(np.concatenate(dens_all)), 3)
        out.append(entry)
    return out


def part_table(soup, bmin, bmax):
    area_n, area = soup.tri_normals_areas()
    rows = []
    centres = soup.V[soup.T].mean(axis=1)
    span = np.maximum(bmax - bmin, 1e-9)
    for i, (oname, idx) in enumerate(soup.parts):
        m = soup.tp == i
        lo, hi = soup.bounds(m)
        w = area[m]
        c = (centres[m] * w[:, None]).sum(axis=0) / max(w.sum(), 1e-18)
        rows.append({
            "part": "%s:%d" % (oname, idx), "object": oname, "index": idx,
            "verts": int(len(np.unique(soup.T[m]))), "tris": int(m.sum()),
            "area_mm2": r2(w.sum() * MM * MM, 1),
            "bounds_mm": bounds_mm(lo, hi),
            "diagonal_mm": r2(np.linalg.norm(hi - lo) * MM, 1),
            "centroid_mm": [r2(v * MM) for v in c],
            "centroid_in_model_0_1": [r2(v, 3) for v in (c - bmin) / span]})
    rows.sort(key=lambda r: -r["diagonal_mm"])
    return rows


def thickness(soup, part, max_mm=25.0):
    """Ray from each outward-facing triangle inwards to the far side of the same part."""
    m = soup.tp == part
    T = soup.T[m]
    if len(T) < 40:
        return None
    n, area = soup.tri_normals_areas()
    n, area = n[m], area[m]
    c = soup.V[T].mean(axis=1)
    lo, hi = soup.bounds(m)
    mid = (lo + hi) / 2
    flip = np.einsum("ij,ij->i", n, c - mid) < 0
    n = np.where(flip[:, None], -n, n)  # outward from the part's middle
    bvh = BVHTree.FromPolygons([tuple(v) for v in soup.V], [tuple(t) for t in T], epsilon=0.0)
    gaps = []
    for ci, ni, a in zip(c, n, area):
        if a <= 0:
            continue
        origin = Vector(ci - ni * 1e-4)  # just inside, so the face itself is not the hit
        hit = bvh.ray_cast(origin, Vector(-ni), max_mm / MM)
        if hit[0] is not None and abs(hit[1].dot(Vector(ni))) > 0.5:
            gaps.append(hit[3] * MM)
    if not gaps:
        return {"fraction_hit": 0.0, "shell_like": False}
    frac = len(gaps) / float(len(T))
    g = np.array(gaps)
    return {"fraction_hit": r2(frac, 3), "shell_like": bool(frac > 0.3),
            "median_mm": r2(np.median(g), 2), "p10_mm": r2(np.percentile(g, 10), 2),
            "p90_mm": r2(np.percentile(g, 90), 2), "samples": len(gaps)}


def standoff(soup, object_names):
    """Nearest distance from each object's vertices to each other object's surface."""
    trees = {}
    for name in object_names:
        idx = [i for i, p in enumerate(soup.parts) if p[0] == name]
        m = np.isin(soup.tp, idx)
        if m.any():
            trees[name] = (BVHTree.FromPolygons([tuple(v) for v in soup.V],
                                                [tuple(t) for t in soup.T[m]], epsilon=0.0), m)
    out = []
    for a, (_ta, ma) in trees.items():
        verts = soup.V[np.unique(soup.T[ma])]
        for b, (tb, _mb) in trees.items():
            if a == b:
                continue
            d = []
            for v in verts:
                hit = tb.find_nearest(Vector(v))
                if hit[0] is not None:
                    d.append(hit[3] * MM)
            if d:
                d = np.array(d)
                out.append({"from": a, "to": b, "median_mm": r2(np.median(d)),
                            "p10_mm": r2(np.percentile(d, 10)), "p90_mm": r2(np.percentile(d, 90)),
                            "max_mm": r2(d.max())})
    return out


def standoff_parts(soup, parts):
    """Nearest distance from each part (50 triangles or more) to the biggest part of the model
    and to the biggest part of its own object: a seam, band or strap against the shell."""
    def tree(i):
        m = soup.tp == i
        return BVHTree.FromPolygons([tuple(v) for v in soup.V], [tuple(t) for t in soup.T[m]], epsilon=0.0)

    index = {(p["object"], p["index"]): soup.parts.index((p["object"], p["index"])) for p in parts}
    biggest = {}
    for p in parts:
        biggest.setdefault(p["object"], p)
    targets = []
    for p in parts:
        t = [parts[0]["part"]]
        if biggest[p["object"]]["part"] not in t:
            t.append(biggest[p["object"]]["part"])
        targets.append(t)
    cache, out = {}, []
    for p, tl in zip(parts, targets):
        if p["tris"] < 50:
            continue
        verts = soup.V[np.unique(soup.T[soup.tp == index[(p["object"], p["index"])]])]
        for name in tl:
            if name == p["part"]:
                continue
            if name not in cache:
                o, i = name.rsplit(":", 1)
                cache[name] = tree(index[(o, int(i))])
            d = np.array([cache[name].find_nearest(Vector(v))[3] * MM for v in verts])
            out.append({"from": p["part"], "to": name, "median_mm": r2(np.median(d)),
                        "p10_mm": r2(np.percentile(d, 10)), "p90_mm": r2(np.percentile(d, 90)),
                        "min_mm": r2(d.min()), "max_mm": r2(d.max())})
    return out


def md_table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for r in rows:
        lines.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(lines)


def cmd_report(a):
    m = Model(a.file, a.up, a.forward, a.objects)
    soup = m.soup
    lo, hi = m.bounds()
    data = {"file": m.path, "frame": "mm; X right, Y forward, Z up",
            "up": m.up, "forward": m.forward, "bounds_mm": bounds_mm(lo, hi),
            "images_relocated": m.relocated, "objects": [], "skipped": m.skipped}
    for o in m.objects:
        me = o.data
        polys = len(me.polygons)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        ngons = sum(1 for p in me.polygons if len(p.vertices) > 4)
        n = len(me.vertices)
        co = np.empty(n * 3)
        me.vertices.foreach_get("co", co)
        co = co.reshape(n, 3)
        mats = []
        for mat in me.materials:
            mats.append({"name": mat.name if mat else None,
                         "images": [{"role": role, "name": img.name, "size": list(img.size),
                                     "file": bpy.path.abspath(img.filepath)}
                                    for role, img in material_images(mat)]})
        data["objects"].append({
            "name": o.name, "verts": n, "faces": polys, "tris": tris, "ngons": ngons,
            "bounds_mm": bounds_mm(co.min(axis=0), co.max(axis=0)),
            "materials": mats, "uv": uv_stats(o)})
    parts = part_table(soup, np.array(lo), np.array(hi))
    shell_like = []
    for p in parts:
        idx = soup.parts.index((p["object"], p["index"]))
        if p["tris"] >= 200:
            p["thickness"] = thickness(soup, idx)
        else:
            p["thickness"] = None
    data["parts"] = parts
    data["stand_off"] = standoff(soup, [o.name for o in m.objects]) if len(m.objects) > 1 else []
    data["part_stand_off"] = standoff_parts(soup, parts)
    data["thickness_note"] = ("ray from outward faces inwards to the same part, 25 mm limit; "
                              "shell_like when over 30% of faces find a far wall")
    out = a.out
    write_json(os.path.join(out, "report.json"), data)
    md = ["# Model study: %s" % os.path.basename(m.path), "",
          "Frame: millimetres, X right, Y forward, Z up (file up %s, forward %s)." % (m.up, m.forward),
          "Bounds (mm): min %s, max %s, size %s." % (data["bounds_mm"]["min"], data["bounds_mm"]["max"],
                                                    data["bounds_mm"]["size"]), ""]
    if m.relocated:
        md += ["Textures found beside the model: %s." % ", ".join(m.relocated), ""]
    md += ["## Objects", "", md_table(
        ["object", "verts", "faces", "tris", "ngons", "size mm (x,y,z)", "materials"],
        [[o["name"], o["verts"], o["faces"], o["tris"], o["ngons"], o["bounds_mm"]["size"],
          ", ".join(x["name"] or "-" for x in o["materials"])] for o in data["objects"]]), ""]
    md += ["## Materials and images", ""]
    for o in data["objects"]:
        for mat in o["materials"]:
            for im in mat["images"]:
                md.append("- %s / %s: %s `%s` %s px" % (o["name"], mat["name"], im["role"],
                                                       im["name"], "x".join(map(str, im["size"]))))
    md += ["", "## UVs", ""]
    rows = []
    for o in data["objects"]:
        for u in o["uv"]:
            rows.append([o["name"], u["name"], u["coverage_of_0_1"], "yes (%.1f%%)" % (u["overlap_fraction"] * 100)
                         if u["overlaps"] else "no", "yes" if u["outside_0_1"] else "no",
                         u["texel_density_px_per_mm"].get("_all", "-")])
    md += [md_table(["object", "layer", "0-1 covered", "overlap", "outside 0-1",
                     "median px/mm"], rows), ""]
    md += ["## Loose parts (biggest first)", "",
           "Welded by position, so a UV seam does not split a part. Name them with these, then",
           "restrict later commands with `--objects NAME:INDEX[,INDEX]`.", ""]
    rows = []
    for p in parts[:60]:
        t = p["thickness"]
        th = "-" if not t else ("%.1f (%.0f%%)" % (t["median_mm"], t["fraction_hit"] * 100)
                                 if "median_mm" in t else "none")
        rows.append([p["part"], p["tris"], p["bounds_mm"]["size"], p["bounds_mm"]["min"],
                     p["bounds_mm"]["max"], p["centroid_mm"], p["centroid_in_model_0_1"], th])
    md += [md_table(["part", "tris", "size mm", "min", "max", "centroid mm", "centroid 0-1",
                     "thickness mm"], rows)]
    if len(parts) > 60:
        md.append("\n%d more small parts in report.json." % (len(parts) - 60))
    if data["stand_off"]:
        md += ["", "## Stand-off between objects (nearest surface, from vertices)", "",
               md_table(["from", "to", "median", "p10", "p90", "max"],
                        [[s["from"], s["to"], s["median_mm"], s["p10_mm"], s["p90_mm"], s["max_mm"]]
                         for s in data["stand_off"]])]
    if data["part_stand_off"]:
        md += ["", "## Stand-off between parts (nearest surface, from the part's vertices)", "",
               "Each part against the biggest part of the model and of its own object: a seam, band or",
               "strap against the shell, a suspension against the inside.", "",
               md_table(["from", "to", "min", "median", "p10", "p90", "max"],
                        [[s["from"], s["to"], s["min_mm"], s["median_mm"], s["p10_mm"], s["p90_mm"], s["max_mm"]]
                         for s in data["part_stand_off"]])]
    path = os.path.join(out, "report.md")
    with open(path, "w") as f:
        f.write("\n".join(md) + "\n")
    emit({"ok": True, "files": [os.path.join(out, "report.json"), path],
          "objects": len(data["objects"]), "parts": len(parts)})
    say("\n".join(md))
    return 0


# ---------------------------------------------------------------- sections

def slice_soup(soup, axis, pos):
    """Loops where the plane axis=pos cuts the triangles, in mm plane coordinates."""
    V, T = soup.V, soup.T
    if not len(T):
        return []
    d = V[:, axis] - pos
    if np.abs(d).min() < 2e-6:  # a plane through vertices (a mirrored model's x=0): nudge 0.01 mm
        pos += 1e-5
        d = V[:, axis] - pos
    d = np.where(d == 0, 1e-12, d)
    pos_side = d > 0
    s = pos_side[T]
    cross = (s.sum(axis=1) % 3) != 0
    if not cross.any():
        return []
    Tc, sc, tpc = T[cross], s[cross], soup.tp[cross]
    u, v = PLANE[axis]
    segs = []
    pts = []
    for e0, e1 in ((0, 1), (1, 2), (2, 0)):
        hit = sc[:, e0] != sc[:, e1]
        a, b = Tc[:, e0], Tc[:, e1]
        with np.errstate(divide="ignore", invalid="ignore"):  # edges that do not cross
            t = d[a] / (d[a] - d[b])
        p = V[a] + (V[b] - V[a]) * np.where(hit, t, 0.0)[:, None]
        pts.append((hit, p[:, [u, v]] * MM))
    for i in range(len(Tc)):
        hs = [k for k in range(3) if pts[k][0][i]]
        if len(hs) == 2:
            segs.append((pts[hs[0]][1][i], pts[hs[1]][1][i], int(tpc[i])))
    return chain(segs, soup)


def chain(segs, soup):
    def key(part, p):
        return (part, int(round(p[0] * 1000)), int(round(p[1] * 1000)))  # micrometres

    nodes = {}
    for i, (p, q, part) in enumerate(segs):
        nodes.setdefault(key(part, p), []).append(i)
        nodes.setdefault(key(part, q), []).append(i)
    used = [False] * len(segs)
    loops = []

    def walk(i, forward):
        p, q, part = segs[i]
        path = [p, q] if forward else [q, p]
        used[i] = True
        while True:
            end = key(part, path[-1])
            nxt = None
            for j in nodes.get(end, ()):
                if not used[j]:
                    nxt = j
                    break
            if nxt is None:
                return path, False
            used[nxt] = True
            p2, q2, _ = segs[nxt]
            path.append(q2 if key(part, p2) == end else p2)
            if key(part, path[-1]) == key(part, path[0]):
                return path, True

    for i in range(len(segs)):
        if used[i]:
            continue
        path, closed = walk(i, True)
        if not closed:
            back, _ = walk_back(segs, nodes, used, key, path[0], segs[i][2])
            path = back[::-1][:-1] + path if back else path
        part = segs[i][2]
        pts = np.array(path)
        if np.ptp(pts, axis=0).max() < 0.05:  # a point where the plane just touches
            continue
        a = pts[:-1] if (closed and len(pts) > 1) else pts
        area = 0.5 * (np.dot(a[:, 0], np.roll(a[:, 1], -1)) - np.dot(a[:, 1], np.roll(a[:, 0], -1))) \
            if closed else 0.0
        loops.append({"part": soup.label(part), "closed": bool(closed), "points": pts,
                      "area_mm2": float(area)})
    loops.sort(key=lambda l: -abs(l["area_mm2"]) if l["closed"] else -len(l["points"]))
    return loops


def walk_back(segs, nodes, used, key, start, part):
    path = [start]
    while True:
        nxt = None
        for j in nodes.get(key(part, path[-1]), ()):
            if not used[j]:
                nxt = j
                break
        if nxt is None:
            return path, False
        used[nxt] = True
        p2, q2, _ = segs[nxt]
        path.append(q2 if key(part, p2) == key(part, path[-1]) else p2)


def wall_estimate(loops):
    """Mean wall thickness of a ring-like slice: 2 x net area / total perimeter (mm).

    Outer and inner loops have opposite signs, so a hollow shell leaves its wall area. Along
    the plane, so a wall on a slope reads thicker than the wall itself."""
    closed = [l for l in loops if l["closed"] and len(l["points"]) > 2]
    if not closed:
        return None
    area = abs(sum(l["area_mm2"] for l in closed))
    perim = sum(float(np.linalg.norm(np.diff(l["points"], axis=0), axis=1).sum()) for l in closed)
    return r2(2 * area / perim) if perim else None


def loop_extents(loops):
    if not loops:
        return None
    pts = np.concatenate([l["points"] for l in loops])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    return [r2(lo[0]), r2(lo[1]), r2(hi[0]), r2(hi[1])]


def loops_json(loops, keep_points=True):
    out = []
    for l in loops:
        p = l["points"]
        e = {"part": l["part"], "closed": l["closed"], "area_mm2": r2(l["area_mm2"], 1),
             "bbox": [r2(p[:, 0].min()), r2(p[:, 1].min()), r2(p[:, 0].max()), r2(p[:, 1].max())],
             "n": int(len(p))}
        if keep_points:
            e["points"] = [[r2(x), r2(y)] for x, y in p]
        out.append(e)
    return out


def outer_profile(loops, side_names, centre=None, step=2.0):
    """Outermost radius at each height on either side of a vertical axis (lathe input).

    Plane coordinates are (h, v): h across, v up. Returns r = distance from `centre` (default
    the middle of the slice) against v, from the apex down, for h above and below the centre.
    """
    if not loops:
        return None
    segs = []
    for l in loops:
        p = l["points"]
        segs.append(np.concatenate([p[:-1], p[1:]], axis=1))
    S = np.concatenate(segs)  # h0, v0, h1, v1
    vmin, vmax = S[:, [1, 3]].min(), S[:, [1, 3]].max()
    hmin, hmax = S[:, [0, 2]].min(), S[:, [0, 2]].max()
    c = (hmin + hmax) / 2 if centre is None else centre
    bands = np.arange(vmax - step * 0.5, vmin - 1e-9, -step)
    top_h = S[:, [0, 2]][np.isclose(S[:, [1, 3]], vmax, atol=0.05)]
    result = {"centre_mm": r2(c), "step_mm": step,
              "apex_mm": [r2(top_h.mean() - c) if len(top_h) else 0.0, r2(vmax)],
              "sides": {}}
    prof = {side_names[0]: [], side_names[1]: []}
    for v in bands:
        a = (S[:, 1] - v) * (S[:, 3] - v) <= 0
        a &= S[:, 1] != S[:, 3]
        if not a.any():
            continue
        s = S[a]
        t = (v - s[:, 1]) / (s[:, 3] - s[:, 1])
        h = s[:, 0] + (s[:, 2] - s[:, 0]) * t
        up = h[h > c] - c
        dn = c - h[h < c]
        if len(up):
            prof[side_names[0]].append([r2(up.max()), r2(v)])
        if len(dn):
            prof[side_names[1]].append([r2(dn.max()), r2(v)])
    for side, pts in prof.items():
        if not pts:
            continue
        arr = np.array(pts)
        i_max = int(arr[:, 0].argmax())
        result["sides"][side] = {
            "profile_r_z": [[r2(r), r2(z)] for r, z in pts],
            "summary": {"top_z_mm": r2(arr[0, 1]), "lowest_z_mm": r2(arr[-1, 1]),
                        "r_at_lowest_mm": r2(arr[-1, 0]),
                        "r_max_mm": r2(arr[i_max, 0]), "z_at_r_max_mm": r2(arr[i_max, 1])}}
    return result


def positions(lo, hi, count, at):
    if at:
        return [float(x) for x in at]
    return [lo + (hi - lo) * (i + 0.5) / count for i in range(count)]


def sections_of(soup, axes, count, at, mid_at):
    lo, hi = soup.bounds()
    out = {"axes": {}, "mid": {}}
    for ax in axes:
        i = AXES[ax]
        rows = []
        for pos in positions(lo[i] * MM, hi[i] * MM, count, at):
            loops = slice_soup(soup, i, pos / MM)
            rows.append({"pos_mm": r2(pos), "extents": loop_extents(loops), "loops": loops})
        out["axes"][ax] = rows
    centre = (lo + hi) / 2 if mid_at == "centre" else np.zeros(3)
    for name, ax, sides in (("sagittal", 0, ("front", "back")), ("coronal", 1, ("right", "left"))):
        loops = slice_soup(soup, ax, float(centre[ax]))
        out["mid"][name] = {"axis": "xyz"[ax], "pos_mm": r2(centre[ax] * MM), "loops": loops,
                            "extents": loop_extents(loops), "sides": sides}
    return out


def svg_plot(path, series, title, grid=10.0, px_per_mm=4.0, label_every=None):
    """series: [(colour, [loops], label)]; loops have .points in mm."""
    allp = [l["points"] for _c, loops, _lab in series for l in loops if len(l["points"])]
    if not allp:
        return None
    P = np.concatenate(allp)
    lo, hi = P.min(axis=0) - 10, P.max(axis=0) + 10
    lo = np.floor(lo / grid) * grid
    hi = np.ceil(hi / grid) * grid
    s = px_per_mm
    while (hi - lo).max() * s > 2400:
        s *= 0.8
    W, H = (hi[0] - lo[0]) * s, (hi[1] - lo[1]) * s + 28

    def X(x):
        return (x - lo[0]) * s

    def Y(y):
        return (hi[1] - y) * s + 28

    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
         'font-family="sans-serif" font-size="10">' % (W, H, W, H),
         '<rect width="100%" height="100%" fill="white"/>',
         '<text x="6" y="16" font-size="13">%s (grid %g mm, 50 mm lines numbered)</text>' % (title, grid)]
    g = lo[0]
    while g <= hi[0] + 1e-6:
        major = abs(g / 50 - round(g / 50)) < 1e-6
        o.append('<line x1="%.1f" y1="28" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>'
                 % (X(g), X(g), H, "#999" if major else "#ddd", 1 if major else 0.5))
        if major:
            o.append('<text x="%.1f" y="%.1f" fill="#555">%g</text>' % (X(g) + 2, H - 3, g))
        g += grid
    g = lo[1]
    while g <= hi[1] + 1e-6:
        major = abs(g / 50 - round(g / 50)) < 1e-6
        o.append('<line x1="0" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"/>'
                 % (Y(g), W, Y(g), "#999" if major else "#ddd", 1 if major else 0.5))
        if major:
            o.append('<text x="2" y="%.1f" fill="#555">%g</text>' % (Y(g) - 2, g))
        g += grid
    for colour, loops, label in series:
        for l in loops:
            p = l["points"]
            if len(p) < 2:
                continue
            pts = " ".join("%.1f,%.1f" % (X(x), Y(y)) for x, y in p)
            o.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1.1"/>' % (pts, colour))
        if label and loops:
            p = loops[0]["points"]
            o.append('<text x="%.1f" y="%.1f" fill="%s">%s</text>'
                     % (X(p[0][0]) + 3, Y(p[0][1]) - 3, colour, label))
    o.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(o))
    return path


def hsl(i, n):
    h = (i / max(n, 1)) * 0.75
    import colorsys
    r, g, b = colorsys.hls_to_rgb(h, 0.38, 0.8)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def cmd_sections(a):
    m = Model(a.file, a.up, a.forward, a.objects)
    axes = list("xyz") if a.axis == "all" else [a.axis]
    sec = sections_of(m.soup, axes, a.count, a.at, a.mid)
    out = a.out
    files = []
    data = {"file": m.path, "frame": "mm; X right, Y forward, Z up",
            "plane_coordinates": {"x": "(y, z)", "y": "(x, z)", "z": "(x, y)"},
            "objects": a.objects or "all", "axes": {}, "mid": {}}
    for ax, rows in sec["axes"].items():
        data["axes"][ax] = [{"pos_mm": r["pos_mm"], "extents_min_a_min_b_max_a_max_b": r["extents"],
                             "wall_estimate_mm": wall_estimate(r["loops"]),
                             "loops": loops_json(r["loops"])} for r in rows]
        series = [(hsl(i, len(rows)), r["loops"], "%s=%g" % (ax, r["pos_mm"]))
                  for i, r in enumerate(rows)]
        files.append(svg_plot(os.path.join(out, "sections_%s.svg" % ax), series,
                              "%s slices of %s, plane (%s)" % (ax, os.path.basename(m.path),
                                                              PLANE_NAMES[AXES[ax]])))
        say("%s slices (plane %s): pos, extents [min_a, min_b, max_a, max_b] mm" % (ax, PLANE_NAMES[AXES[ax]]))
        for r in rows:
            say("  %8.2f  %s  loops %d  wall~%s" % (r["pos_mm"], r["extents"], len(r["loops"]),
                                                    wall_estimate(r["loops"])))
    for name, info in sec["mid"].items():
        prof = outer_profile(info["loops"], info["sides"], a.centre)
        data["mid"][name] = {"axis": info["axis"], "pos_mm": info["pos_mm"],
                             "plane_coordinates": "(y, z)" if info["axis"] == "x" else "(x, z)",
                             "extents": info["extents"], "wall_estimate_mm": wall_estimate(info["loops"]),
                             "loops": loops_json(info["loops"]),
                             "outer_profile": prof}
        series = [("#222", info["loops"], None)]
        if prof:
            pl = []
            for side, sd in prof["sides"].items():
                sign = 1 if side in ("front", "right") else -1
                pl.append({"points": np.array([[prof["centre_mm"] + sign * r, z]
                                               for r, z in sd["profile_r_z"]])})
            series.append(("#d22", pl, None))
        files.append(svg_plot(os.path.join(out, "sections_%s.svg" % name), series,
                              "%s mid-plane %s=%g, outer profile in red" % (name, info["axis"], info["pos_mm"])))
        if prof:
            say("%s outer profile about h=%.1f (sides %s):" % (name, prof["centre_mm"], info["sides"]))
            for side, sd in prof["sides"].items():
                say("  %s %s" % (side, sd["summary"]))
    path = write_json(os.path.join(out, "sections.json"), data)
    emit({"ok": True, "files": [path] + [f for f in files if f]})
    return 0


# ---------------------------------------------------------------- rendering and drawing

FONT = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
    "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001001001001",
    "8": "111101111101111", "9": "111101111001111", "-": "000000111000000",
    "+": "000010111010000", ">": "100010001010100", "^": "010101000000000",
    "X": "101101010101101", "Y": "101101010010010", "Z": "111001010100111"}


def put_text(img, x, y, text, scale=2, colour=(0.05, 0.05, 0.05)):
    h, w = img.shape[:2]
    cx = int(x)
    for ch in text:
        bits = FONT.get(ch)
        if bits is None:
            cx += 2 * scale
            continue
        for k, b in enumerate(bits):
            if b == "1":
                r, c = int(y) + (k // 3) * scale, cx + (k % 3) * scale
                if 0 <= r < h - scale and 0 <= c < w - scale:
                    img[r:r + scale, c:c + scale, :3] = colour
        cx += 4 * scale


def draw_line(img, p0, p1, colour, alpha=1.0):
    h, w = img.shape[:2]
    n = int(max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1]))) + 1
    cs = np.linspace(p0[0], p1[0], n)
    rs = np.linspace(p0[1], p1[1], n)
    ok = (cs >= 0) & (cs < w) & (rs >= 0) & (rs < h)
    cs, rs = cs[ok].astype(int), rs[ok].astype(int)
    img[rs, cs, :3] = img[rs, cs, :3] * (1 - alpha) + np.array(colour) * alpha


class ViewSpec:
    def __init__(self, name, look, up, grid=True):
        self.name, self.look, self.up, self.grid = name, Vector(look).normalized(), Vector(up).normalized(), grid
        self.right = self.look.cross(self.up).normalized()
        self.up = self.right.cross(self.look).normalized()


def view_specs():
    d = Vector((1.0, 1.1, 0.8)).normalized()  # camera up in front, to the model's right
    return {
        "front": ViewSpec("front", (0, -1, 0), (0, 0, 1)),
        "back": ViewSpec("back", (0, 1, 0), (0, 0, 1)),
        "left": ViewSpec("left", (1, 0, 0), (0, 0, 1)),
        "right": ViewSpec("right", (-1, 0, 0), (0, 0, 1)),
        "top": ViewSpec("top", (0, 0, -1), (0, 1, 0)),
        "bottom": ViewSpec("bottom", (0, 0, 1), (0, 1, 0)),
        "quarter": ViewSpec("quarter", -d, (0, 0, 1), grid=False)}


def axis_name(v):
    for k, u in UNIT.items():
        if (Vector(u) - v).length < 1e-6:
            return k
    return "(%.2f, %.2f, %.2f)" % tuple(v)


def framing(lo, hi):
    """One scale for every view: nice number of mm across, and the model's centre."""
    size = np.array(hi - lo) * MM
    diag = float(np.linalg.norm(size))
    ortho = math.ceil(max(float(size.max()) * 1.18, 10) / 10) * 10
    return {"centre_mm": [r2(v) for v in ((lo + hi) / 2 * MM)], "ortho_mm": float(ortho),
            "quarter_ortho_mm": float(math.ceil(diag * 1.1 / 10) * 10)}


def setup_scene(res):
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.image_settings.color_depth = "8"
    scene.view_settings.view_transform = "Standard"
    scene.display.render_aa = "8"
    cam_data = bpy.data.cameras.new("study")
    cam_data.type = "ORTHO"
    cam_data.clip_start = 0.01
    cam_data.clip_end = 20.0
    cam = bpy.data.objects.new("study", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def place_camera(cam, spec, centre_m, ortho_mm):
    R, U, L = spec.right, spec.up, spec.look
    m = Matrix(((R.x, U.x, -L.x, 0), (R.y, U.y, -L.y, 0), (R.z, U.z, -L.z, 0), (0, 0, 0, 1)))
    m.translation = Vector(centre_m) - L * 2.0
    cam.matrix_world = m
    cam.data.ortho_scale = ortho_mm / MM


def render_to(scene, path, shaded):
    sh = scene.display.shading
    if shaded:
        sh.light = "STUDIO"
        sh.color_type = "TEXTURE"
        sh.show_object_outline = False
    else:
        sh.light = "FLAT"
        sh.color_type = "SINGLE"
        sh.single_color = (0.0, 0.0, 0.0)
        sh.show_object_outline = False
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def project(p_mm, spec, centre_mm, px_per_mm, res):
    d = Vector(p_mm) - Vector(centre_mm)
    return (res / 2 + d.dot(spec.right) * px_per_mm, res / 2 - d.dot(spec.up) * px_per_mm)


def burn_grid(img, spec, frame, bounds_lo_hi, res, grid_mm=10.0):
    centre, ortho = frame["centre_mm"], frame["ortho_mm"]
    if spec.name == "quarter":
        ortho = frame["quarter_ortho_mm"]
    s = res / ortho
    lo, hi = bounds_lo_hi
    if spec.grid:
        # horizontal image axis and vertical image axis are world axes
        for vec, vertical in ((spec.right, False), (spec.up, True)):
            axis = int(np.argmax(np.abs(np.array(vec))))
            sign = 1 if vec[axis] > 0 else -1
            c0 = centre[axis]
            lo_v, hi_v = c0 - ortho / 2, c0 + ortho / 2
            g = math.ceil(lo_v / grid_mm) * grid_mm
            while g <= hi_v:
                px = res / 2 + sign * (g - c0) * s
                major = abs(g / 50 - round(g / 50)) < 1e-6
                a = 0.55 if major else 0.2
                if vertical:
                    row = res / 2 - sign * (g - c0) * s
                    draw_line(img, (0, row), (res - 1, row), (0.1, 0.1, 0.5) if major else (0.3, 0.3, 0.3), a)
                    if major:
                        put_text(img, 3, row - 12, "%g" % g)
                else:
                    draw_line(img, (px, 0), (px, res - 1), (0.1, 0.1, 0.5) if major else (0.3, 0.3, 0.3), a)
                    if major:
                        put_text(img, px + 3, 3, "%g" % g)
                g += grid_mm
        put_text(img, res - 70, res - 18, "> " + axis_name(spec.right), 2)
        put_text(img, res - 70, res - 34, "^ " + axis_name(spec.up), 2)
    corners = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    cp = [project([c * MM for c in p], spec, centre, s, res) for p in corners]
    for i in range(8):
        for j in range(i + 1, 8):
            if bin(i ^ j).count("1") == 1:
                draw_line(img, cp[i], cp[j], (0.85, 0.1, 0.1), 0.8)


def read_rgba(path):
    return rm_image.load(path)


def composite_over(rgba, bg=(0.86, 0.88, 0.9)):
    a = rgba[..., 3:4]
    return np.concatenate([rgba[..., :3] * a + np.array(bg) * (1 - a), np.ones_like(a)], axis=2)


def render_views(out, names, frame, res, prefix_masks=False, tag="", shaded=True, lo_hi=None):
    """Render silhouettes (and shaded passes) of the current scene. Returns {view: mask}."""
    scene, cam = setup_scene(res)
    specs = view_specs()
    masks = {}
    info = {}
    centre_m = [c / MM for c in frame["centre_mm"]]
    os.makedirs(out, exist_ok=True)
    for name in names:
        spec = specs[name]
        ortho = frame["quarter_ortho_mm"] if name == "quarter" else frame["ortho_mm"]
        place_camera(cam, spec, centre_m, ortho)
        sil = os.path.join(out, "%ssil_%s.png" % (tag, name))
        render_to(scene, sil, False)
        rgba = read_rgba(sil)
        masks[name] = rgba[..., 3] > 0.5
        info[name] = {
            "silhouette": os.path.basename(sil),
            "looks_along": axis_name(spec.look), "camera_at": axis_name(-spec.look),
            "image_right_is": axis_name(spec.right), "image_up_is": axis_name(spec.up),
            "px_per_mm": r2(res / ortho, 4), "ortho_mm": ortho, "resolution": res,
            "centre_mm": frame["centre_mm"],
            "pixel_of_world_origin": [r2(v, 1) for v in project((0, 0, 0), spec, frame["centre_mm"], res / ortho, res)]
            if name != "quarter" else None}
        if shaded:
            sh = os.path.join(out, "%sshaded_%s.png" % (tag, name))
            render_to(scene, sh, True)
            img = composite_over(read_rgba(sh))
            rm_image.save(sh, img)
            info[name]["shaded"] = os.path.basename(sh)
            if lo_hi is not None:
                gridded = img.copy()
                burn_grid(gridded, spec, frame, lo_hi, res)
                gp = os.path.join(out, "%sgrid_%s.png" % (tag, name))
                rm_image.save(gp, gridded)
                info[name]["grid"] = os.path.basename(gp)
    return masks, info


def cmd_views(a):
    m = Model(a.file, a.up, a.forward, a.objects)
    lo, hi = m.bounds()
    frame = framing(lo, hi)
    names = a.views.split(",") if a.views else VIEWS
    masks, info = render_views(a.out, names, frame, a.res, lo_hi=(lo, hi))
    data = {"file": m.path, "frame": "mm; X right, Y forward, Z up (up %s, forward %s)" % (m.up, m.forward),
            "bounds_mm": bounds_mm(lo, hi), "framing": frame,
            "burned_in": "grid_*.png: lines every 10 mm (50 mm darker, numbered in world mm), red box = "
                         "model bounds; sil_*.png: black on transparent, exact for overlays; "
                         "to place a world point (mm) in a view: col = res/2 + dot(p - centre, image_right) * px_per_mm, "
                         "row = res/2 - dot(p - centre, image_up) * px_per_mm",
            "views": info}
    path = write_json(os.path.join(a.out, "views.json"), data)
    emit({"ok": True, "files": [path] + [os.path.join(a.out, v["grid"]) for v in info.values() if "grid" in v]})
    return 0


# ---------------------------------------------------------------- compare

def resample(pts, spacing=1.0, closed=True):
    P = np.asarray(pts, float)
    if closed and len(P) > 1 and np.allclose(P[0], P[-1]):
        pass
    elif closed:
        P = np.vstack([P, P[:1]])
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    total = seg.sum()
    if total < 1e-9:
        return P[:1]
    n = max(2, int(total / spacing))
    t = np.concatenate([[0], np.cumsum(seg)])
    s = np.linspace(0, total, n)
    return np.stack([np.interp(s, t, P[:, 0]), np.interp(s, t, P[:, 1])], axis=1)


def outline_points(loops):
    pts = [resample(l["points"], 1.0, l["closed"]) for l in loops if len(l["points"]) > 1]
    return np.concatenate(pts) if pts else np.zeros((0, 2))


def chamfer(a, b):
    if not len(a) or not len(b):
        return None
    d_ab = np.empty(len(a))
    for i in range(0, len(a), 256):
        q = a[i:i + 256]
        d_ab[i:i + 256] = np.sqrt(((q[:, None, :] - b[None, :, :]) ** 2).sum(axis=2).min(axis=1))
    d_ba = np.empty(len(b))
    for i in range(0, len(b), 256):
        q = b[i:i + 256]
        d_ba[i:i + 256] = np.sqrt(((q[:, None, :] - a[None, :, :]) ** 2).sum(axis=2).min(axis=1))
    both = np.concatenate([d_ab, d_ba])
    return {"mean_mm": r2(both.mean()), "p95_mm": r2(np.percentile(both, 95)), "max_mm": r2(both.max())}


def capture(path, a, align_to, planes, frame, tag):
    """Load a model, slice it at `planes` [(name, axis, pos_mm)] and render silhouettes."""
    up = a.built_up if tag == "built" else a.up
    fwd = a.built_forward if tag == "built" else a.forward
    objs = a.built_objects if tag == "built" else a.objects
    shift = a.built_shift if tag == "built" else (0, 0, 0)
    m = Model(path, up, fwd, objs, shift_mm=shift,
              align_to=align_to if (tag == "built" and a.align == "bounds") else None)
    lo, hi = m.bounds()
    if planes is None:
        planes = []
        for ax in list(a.axis if a.axis != "all" else "xyz"):
            for pos in positions(lo[AXES[ax]] * MM, hi[AXES[ax]] * MM, a.count, a.at):
                planes.append(("%s=%g" % (ax, r2(pos)), AXES[ax], pos))
        for name, ax in (("sagittal", 0), ("coronal", 1)):
            c = ((lo + hi) / 2)[ax] * MM if a.mid == "centre" else 0.0
            planes.append((name, ax, c))
    if frame is None:
        frame = framing(lo, hi)
    secs = {}
    for name, ax, pos in planes:
        loops = slice_soup(m.soup, ax, pos / MM)
        secs[name] = {"axis": ax, "pos_mm": pos, "loops": loops, "extents": loop_extents(loops)}
    masks, info = render_views(a.out, IOU_VIEWS, frame, a.res, tag=tag + "_", shaded=False)
    return {"model": m, "bounds": (lo, hi), "planes": planes, "frame": frame, "sections": secs,
            "masks": masks, "views": info}


def cmd_compare(a):
    ref = capture(a.file, a, None, None, None, "ref")
    rlo, rhi = ref["bounds"]
    built = capture(a.built, a, (rlo + rhi) / 2, ref["planes"], ref["frame"], "built")
    blo, bhi = built["bounds"]
    out = a.out
    res = {"ref": ref["model"].path, "built": built["model"].path, "align": a.align,
           "applied_shift_mm": [r2(v * MM) for v in built["model"].shift],
           "frame": "mm; X right, Y forward, Z up",
           "ref_bounds_mm": bounds_mm(rlo, rhi), "built_bounds_mm": bounds_mm(blo, bhi),
           "size_delta_mm": [r2((bhi[i] - blo[i] - (rhi[i] - rlo[i])) * MM) for i in range(3)],
           "thresholds": {"iou_min": a.iou_min, "extent_tol_mm": a.extent_tol,
                          "chamfer_mean_tol_mm": a.chamfer_tol},
           "slices": [], "silhouettes": {}}
    fails = []
    say("slice          extent delta built-ref [min_a,min_b,max_a,max_b] mm     chamfer mean/p95/max mm")
    for name, ax, pos in ref["planes"]:
        rs, bs = ref["sections"][name], built["sections"][name]
        row = {"slice": name, "axis": "xyz"[ax], "pos_mm": r2(pos),
               "ref_extents": rs["extents"], "built_extents": bs["extents"]}
        if rs["extents"] and bs["extents"]:
            row["delta_mm"] = [r2(b - r) for b, r in zip(bs["extents"], rs["extents"])]
            row["max_abs_delta_mm"] = max(abs(d) for d in row["delta_mm"])
            row["chamfer"] = chamfer(outline_points(rs["loops"]), outline_points(bs["loops"]))
            if row["max_abs_delta_mm"] > a.extent_tol:
                fails.append("slice %s extent off by %.1f mm" % (name, row["max_abs_delta_mm"]))
            if row["chamfer"] and row["chamfer"]["mean_mm"] > a.chamfer_tol:
                fails.append("slice %s outline mean %.1f mm" % (name, row["chamfer"]["mean_mm"]))
        elif rs["extents"] or bs["extents"]:
            row["missing"] = "built" if rs["extents"] else "reference"
            fails.append("slice %s empty in the %s" % (name, row["missing"]))
        res["slices"].append(row)
        say("%-14s %-48s %s" % (name, row.get("delta_mm", row.get("missing", "both empty")),
                                row.get("chamfer", "")))
    mm_px = 1.0 / ref["views"]["front"]["px_per_mm"]
    for v in IOU_VIEWS:
        rm, bm = ref["masks"][v], built["masks"][v]
        rep = rm_overlay.report(rm, bm, mm_per_px=mm_px, step=10)
        edge_touch = bool(bm[0].any() or bm[-1].any() or bm[:, 0].any() or bm[:, -1].any())
        entry = {"iou": rep["iou"], "ref_only_px": rep["picture_only"], "built_only_px": rep["render_only"],
                 "ends_mm_built_minus_ref": rep["ends"], "worst": rep["worst"][:5],
                 "built_touches_frame_edge": edge_touch}
        h, w = rm.shape
        over = np.ones((h, w, 3), np.float32)
        over[rm & bm] = rm_overlay.GREY
        over[rm & ~bm] = rm_overlay.BLUE
        over[~rm & bm] = rm_overlay.RED
        p = os.path.join(out, "overlay_%s.png" % v)
        rm_image.save(p, over)
        entry["overlay"] = os.path.basename(p)
        res["silhouettes"][v] = entry
        if rep["iou"] < a.iou_min:
            fails.append("%s silhouette IoU %.3f" % (v, rep["iou"]))
        say("silhouette %-7s IoU %.4f  ref-only %d px, built-only %d px (blue = reference only, red = built only)"
            % (v, rep["iou"], rep["picture_only"], rep["render_only"]))
    files = []
    for ax in ("x", "y", "z"):
        names = [p[0] for p in ref["planes"] if p[0].startswith(ax + "=")]
        if not names:
            continue
        series = []
        for n in names:
            series.append(("#1f5fd0", ref["sections"][n]["loops"], n))
            series.append(("#d02020", built["sections"][n]["loops"], None))
        files.append(svg_plot(os.path.join(out, "compare_%s.svg" % ax), series,
                              "%s slices: reference blue, built red (plane %s)" % (ax, PLANE_NAMES[AXES[ax]])))
    for n in ("sagittal", "coronal"):
        files.append(svg_plot(os.path.join(out, "compare_%s.svg" % n),
                              [("#1f5fd0", ref["sections"][n]["loops"], None),
                               ("#d02020", built["sections"][n]["loops"], None)],
                              "%s: reference blue, built red" % n))
    res["gate"] = {"pass": not fails, "failures": fails}
    path = write_json(os.path.join(out, "compare.json"), res)
    say("GATE %s%s" % ("PASS" if not fails else "FAIL", "" if not fails else ": " + "; ".join(fails[:12])))
    emit({"ok": True, "gate_pass": not fails, "failures": len(fails),
          "files": [path] + [f for f in files if f]})
    return 1 if (fails and a.gate) else 0


# ---------------------------------------------------------------- command line

def build_parser():
    p = argparse.ArgumentParser(
        description="Study a reference model. Run with Blender's Python: blender -b --factory-startup "
                    "--python tools/modelstudy.py -- COMMAND ... See the module docstring.")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, built=False):
        sp.add_argument("file", help="FBX, GLB, GLTF, OBJ or BLEND")
        if built:
            sp.add_argument("built", help="the build: GLB or BLEND (or any importable file)")
        sp.add_argument("--out", help="output folder (default out/armour/study/<stem>/)")
        sp.add_argument("--up", choices=("Z", "Y"), default="Z",
                        help="the file's up axis after import (default Z; Blender's importers already convert)")
        sp.add_argument("--forward", choices=sorted(UNIT), default=None,
                        help="the way the model faces, in the file's axes (default +Y for Z up, -Z for Y up)")
        sp.add_argument("--objects", nargs="+", metavar="NAME[:PART,...]",
                        help="keep these objects (glob) or parts of them (report lists part indices)")
        sp.add_argument("--res", type=int, default=1024, help="render size in pixels")

    def slicing(sp):
        sp.add_argument("--axis", choices=("x", "y", "z", "all"), default="z")
        sp.add_argument("--count", type=int, default=12, help="slices, evenly spaced inside the bounds")
        sp.add_argument("--at", nargs="+", type=float, metavar="MM", help="explicit positions instead of --count")
        sp.add_argument("--mid", choices=("origin", "centre"), default="origin",
                        help="sagittal x and coronal y at the file's origin or the bounds centre")

    s = sub.add_parser("report", help="parts, materials, UVs, texel density, thickness")
    common(s)
    s.set_defaults(fn=cmd_report)
    s = sub.add_parser("sections", help="planar slices and outer profiles")
    common(s)
    slicing(s)
    s.add_argument("--centre", type=float, default=None, metavar="MM",
                   help="lathe axis for the mid-plane profiles, across the plane (default the middle of the slice)")
    s.set_defaults(fn=cmd_sections)
    s = sub.add_parser("views", help="orthographic renders with a mm grid")
    common(s)
    s.add_argument("--views", help="comma list of %s" % ",".join(VIEWS))
    s.set_defaults(fn=cmd_views)
    s = sub.add_parser("compare", help="gate a build against the reference")
    common(s, built=True)
    slicing(s)
    s.add_argument("--align", choices=("bounds", "origin"), default="bounds",
                   help="move the build so its bounds centre meets the reference's, or leave it")
    s.add_argument("--built-up", choices=("Z", "Y"), default=None)
    s.add_argument("--built-forward", choices=sorted(UNIT), default=None)
    s.add_argument("--built-objects", nargs="+", metavar="NAME[:PART,...]")
    s.add_argument("--built-shift", nargs=3, type=float, default=(0, 0, 0), metavar=("X", "Y", "Z"),
                   help="extra move of the build in mm, after --align")
    s.add_argument("--iou-min", type=float, default=0.95)
    s.add_argument("--extent-tol", type=float, default=3.0, help="mm, per slice extent")
    s.add_argument("--chamfer-tol", type=float, default=2.0, help="mm, per slice mean outline distance")
    s.add_argument("--gate", action="store_true", help="exit 1 when a threshold fails")
    s.set_defaults(fn=cmd_compare)
    return p


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    a = build_parser().parse_args(argv)
    if a.cmd == "compare":
        a.built_up = a.built_up or a.up
        a.built_forward = a.built_forward or a.forward
    stem = os.path.splitext(os.path.basename(a.file))[0]
    if a.cmd == "compare":
        stem += "_vs_" + os.path.splitext(os.path.basename(a.built))[0]
    a.out = os.path.abspath(a.out or os.path.join(ROOT, "out", "armour", "study", stem))
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    try:
        code = a.fn(a)
    except SystemExit as e:
        if e.code not in (0, None):
            emit({"ok": False, "error": str(e.code)})
            raise SystemExit(1)
        raise
    sys.stderr.write("modelstudy %s: %.1fs\n" % (a.cmd, time.time() - t0))
    if code:
        raise SystemExit(code)


if __name__ == "__main__":
    main()
