import os

import numpy as np
import outdir

from . import ak_options

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = outdir.textures(os.path.normpath(os.path.join(HERE, "..", "textures")), "magazines")
PREFIX = "MAG"

SETS = {
    "STANAG30": ("_Mag30", "_Follower", "_Rounds"),
    "STANAG30Window": ("_Mag30", "_Follower", "_Rounds"),
    "CMag100": ("_Mag100", "_Rounds"),
    "AK762Mag30": ("_Mag30", "_Rounds"),
    "AK545Mag30": ("_Mag30", "_Rounds"),
    "G3Mag20": ("_Mag20", "_Rounds"),
    "P90Mag50": ("_Mag50", "_Rounds"),
    "FAL20": ("_Mag20", "_Follower", "_Rounds"),
    "AUG30": ("_Body", "_Plate", "_Rounds"),
}
SETS.update({o.set_name: ("_Mag30", "_Rounds") for o in ak_options.OPTIONS})


def home():
    return (PREFIX, FOLDER)


def objects(name, prefix):
    return tuple(prefix + suffix for suffix in SETS[name])


BAKE = "blender -b --factory-startup --python weapons/magazines/build.py -- %s"
LENGTH_TOLERANCE = 1e-6


def uv_path(name):
    return os.path.join(FOLDER, f"{PREFIX.lower()}_{name.lower()}.uv")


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


def save_uvs(name, obs):
    parts = []
    for ob in obs:
        uv = ob.data.uv_layers.active.data
        a = np.empty(len(uv) * 2, np.float32)
        uv.foreach_get("uv", a)
        parts.append(a)
    os.makedirs(FOLDER, exist_ok=True)
    np.concatenate(parts + [_lengths(ob) for ob in obs]).tofile(uv_path(name))


def load_uvs(name, obs):
    path = uv_path(name)
    again = "bake it with " + BAKE % name
    if not os.path.exists(path):
        raise FileNotFoundError("magazine set %s has no saved UVs (%s): %s" % (name, path, again))
    a = np.fromfile(path, np.float32)
    loops = sum(len(ob.data.loops) for ob in obs)
    if len(a) != loops * 3:
        raise RuntimeError("magazine set %s: %d loops here, %d baked: %s"
                           % (name, loops, len(a) // 3, again))
    lengths = np.concatenate([_lengths(ob) for ob in obs])
    off = np.abs(lengths - a[loops * 2:]).max() if loops else 0.0
    if off > LENGTH_TOLERANCE:
        raise RuntimeError("magazine set %s: the loops are not the baked magazine's (an edge "
                           "differs by %.3f mm): %s" % (name, off * 1000, again))
    i = 0
    for ob in obs:
        uv = ob.data.uv_layers.active.data
        n = len(uv) * 2
        uv.foreach_set("uv", a[i:i + n])
        i += n


def loader(name):
    def load(obs):
        for ob in obs:
            if not ob.data.uv_layers:
                ob.data.uv_layers.new(name="UVMap")
        load_uvs(name, obs)
    return load
