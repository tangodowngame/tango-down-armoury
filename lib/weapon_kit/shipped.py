import os

import numpy as np

LENGTH_TOLERANCE = 1e-6


def _lengths(ob):
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float64)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    edge = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("edge_index", edge)
    ends = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ends)
    ends = ends.reshape(-1, 2)[edge]
    return np.linalg.norm(co[ends[:, 0]] - co[ends[:, 1]], axis=1).astype(np.float32)


class ShippedSets:
    """Texture sets baked once by their own build and loaded by every gun that fits the part.

    `sets` maps a set to its objects' name suffixes; a gun places the part under its own
    prefix. The baked UVs are saved beside the images, with the edge lengths of the mesh
    they belong to, so a gun whose copy of the part differs is told to bake it again.
    """

    def __init__(self, prefix, folder, sets, kind, bake):
        self.prefix, self.folder, self.sets = prefix, folder, sets
        self.kind, self.bake = kind, bake

    def home(self):
        return (self.prefix, self.folder)

    def objects(self, name, prefix):
        return tuple(prefix + suffix for suffix in self.sets[name])

    def uv_path(self, name):
        return os.path.join(self.folder, f"{self.prefix.lower()}_{name.lower()}.uv")

    def save_uvs(self, name, obs):
        parts = []
        for ob in obs:
            uv = ob.data.uv_layers.active.data
            a = np.empty(len(uv) * 2, np.float32)
            uv.foreach_get("uv", a)
            parts.append(a)
        os.makedirs(self.folder, exist_ok=True)
        np.concatenate(parts + [_lengths(ob) for ob in obs]).tofile(self.uv_path(name))

    def load_uvs(self, name, obs):
        path = self.uv_path(name)
        what, again = "%s set %s" % (self.kind, name), "bake it with " + self.bake % name
        if not os.path.exists(path):
            raise FileNotFoundError("%s has no saved UVs (%s): %s" % (what, path, again))
        a = np.fromfile(path, np.float32)
        loops = sum(len(ob.data.loops) for ob in obs)
        if len(a) != loops * 3:
            raise RuntimeError("%s: %d loops here, %d baked: %s" % (what, loops, len(a) // 3,
                                                                    again))
        lengths = np.concatenate([_lengths(ob) for ob in obs])
        off = np.abs(lengths - a[loops * 2:]).max() if loops else 0.0
        if off > LENGTH_TOLERANCE:
            raise RuntimeError("%s: the loops are not the baked %s's (an edge differs by "
                               "%.3f mm): %s" % (what, self.kind, off * 1000, again))
        i = 0
        for ob in obs:
            uv = ob.data.uv_layers.active.data
            n = len(uv) * 2
            uv.foreach_set("uv", a[i:i + n])
            i += n

    def loader(self, name):
        def load(obs):
            for ob in obs:
                if not ob.data.uv_layers:
                    ob.data.uv_layers.new(name="UVMap")
            self.load_uvs(name, obs)
        return load
