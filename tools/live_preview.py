"""Show a build in the Blender you have open, beside whatever is already there.

Needs the Blender MCP add-on running in that Blender (it listens on localhost:9876).
Run with the system Python, not Blender's:

    python3 tools/live_preview.py out/armour/pasgt_helmet.blend            # its meshes
    python3 tools/live_preview.py out/armour/pasgt_helmet.glb --offset 0.35 0 0 --turn 180
    python3 tools/live_preview.py --code "print(len(bpy.data.objects))"

Each load replaces the collection it made last time (LIVE_<file stem>, or --collection),
so iterating leaves one copy, and frames the view on it unless --no-frame.
"""
import argparse
import json
import os
import socket
import sys

LOAD = r'''
import bpy
import math
path, name, offset, frame, turn = {path!r}, {name!r}, {offset!r}, {frame!r}, {turn!r}
col = bpy.data.collections.get(name)
if col is None:
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
for ob in list(col.objects):
    bpy.data.objects.remove(ob)
before = set(bpy.data.objects)
if path.endswith('.blend'):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    new = [o for o in dst.objects if o is not None and o.type in {{'MESH', 'EMPTY'}}]
    for o in dst.objects:
        if o is not None and o not in new:
            bpy.data.objects.remove(o)
else:
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
for o in new:
    for c in list(o.users_collection):
        c.objects.unlink(o)
    col.objects.link(o)
    if o.parent is None:
        if turn:
            o.rotation_euler[2] += math.radians(turn)
            x, y = o.location[0], o.location[1]
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            o.location[0], o.location[1] = c * x - s * y, s * x + c * y
        o.location = (o.location[0] + offset[0], o.location[1] + offset[1], o.location[2] + offset[2])
if frame:
    for o in bpy.context.view_layer.objects:
        o.select_set(o in new and o.type == 'MESH')
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == 'VIEW_3D':
                region = [r for r in area.regions if r.type == 'WINDOW'][0]
                area.spaces.active.shading.type = 'MATERIAL'
                with bpy.context.temp_override(window=win, area=area, region=region):
                    bpy.ops.view3d.view_selected()
print('live: %d objects in %s' % (len(new), name))
'''


def send(code, host="localhost", port=9876, timeout=600):
    """Run code in the open Blender; returns its printed output or raises."""
    with socket.create_connection((host, port), timeout=timeout) as conn:
        conn.sendall(json.dumps({"type": "execute_code", "params": {"code": code}}).encode())
        buf = b""
        while True:
            chunk = conn.recv(65536)
            if not chunk:
                break
            buf += chunk
            try:
                reply = json.loads(buf)
                break
            except ValueError:
                continue
        else:
            reply = json.loads(buf)
    if reply.get("status") != "success":
        raise RuntimeError(reply.get("message", reply))
    return reply["result"].get("result", "")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", nargs="?", help="a .blend or .glb to show")
    ap.add_argument("--code", help="Python to run in the open Blender instead")
    ap.add_argument("--collection", help="collection to load into (default LIVE_<stem>)")
    ap.add_argument("--offset", nargs=3, type=float, default=(0.0, 0.0, 0.0),
                    help="move the loaded roots by this much (Blender metres, Z up)")
    ap.add_argument("--turn", type=float, default=0.0,
                    help="turn the loaded roots about Blender Z by this many degrees first")
    ap.add_argument("--no-frame", action="store_true", help="leave the view alone")
    ap.add_argument("--port", type=int, default=9876)
    args = ap.parse_args(argv)
    if args.code:
        code = open(args.code).read() if os.path.isfile(args.code) else args.code
    elif args.file:
        path = os.path.abspath(args.file)
        if not os.path.isfile(path):
            ap.error("no such file: %s" % path)
        stem = os.path.splitext(os.path.basename(path))[0]
        code = LOAD.format(path=path, name=args.collection or "LIVE_" + stem,
                           offset=tuple(args.offset), frame=not args.no_frame,
                           turn=args.turn)
    else:
        ap.error("give a file or --code")
    try:
        print(send(code, port=args.port), end="")
    except ConnectionRefusedError:
        sys.exit("live_preview: nothing on localhost:%d; start the MCP add-on in Blender" % args.port)


if __name__ == "__main__":
    main()
