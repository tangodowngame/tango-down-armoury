import os
import shutil

import bpy

_HERE = os.path.dirname(os.path.abspath(__file__))
_WORKTREES = os.sep + ".claude" + os.sep + "worktrees" + os.sep


def main_tree():
    return os.path.normpath(os.path.join(_HERE, "..", ".."))


def out(*parts):
    return os.path.join(main_tree(), "out", *parts)


def _out_of_worktrees(folder):
    undo = []
    for img in bpy.data.images:
        if img.source != "FILE" or img.packed_file is not None or not img.filepath:
            continue
        src = os.path.normpath(bpy.path.abspath(img.filepath, library=img.library))
        if _WORKTREES not in src or not os.path.exists(src):
            continue
        os.makedirs(folder, exist_ok=True)
        dst = os.path.join(folder, os.path.basename(src))
        shutil.copyfile(src, dst)
        undo.append((img, img.filepath))
        img.filepath = dst
    return undo


def save(path, absolute=False):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = os.path.join(os.path.dirname(path), "." + os.path.basename(path) + ".tmp.blend")
    undo = _out_of_worktrees(os.path.join(os.path.dirname(path), "textures")) if absolute \
        else []
    try:
        bpy.ops.wm.save_as_mainfile(filepath=tmp, compress=True, copy=True,
                                    relative_remap=not absolute)
    finally:
        for img, filepath in undo:
            img.filepath = filepath
    os.replace(tmp, path)
    return path


def publish(weapon, iteration, shots=None, cleanup=None):
    if shots is not None:
        folder = out(weapon, "iter-" + iteration)
        os.makedirs(folder, exist_ok=True)
        shots(folder)
    if cleanup is not None:
        cleanup()
    return save(out(weapon, "live", "master_preview.blend"), absolute=True)
