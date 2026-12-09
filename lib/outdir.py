"""Where the Armoury writes what it builds.

One place decides, so a build can land in a game's asset repository without
editing any script. Precedence, highest first:

1. ``--out-dir DIR`` after the ``--`` of a Blender command line, or the
   environment variable ``ARMOURY_OUT`` (``--layout`` and ``ARMOURY_LAYOUT``
   likewise).
2. ``armoury.local.toml`` in the repository root (git-ignored; see
   ``armoury.example.toml``).
3. The repository's own ``out/`` in the ``armoury`` layout.

Layouts:

``armoury``
    masters in ``<root>/masters``, equipment in ``<root>/equipment``, armour in
    ``<root>/armour``, baked textures beside each weapon's source (the
    repository's tracked folders).

``tango-down-assets``
    masters in ``<root>/weapons``, equipment in ``<root>/equipment/kit``, armour
    in ``<root>/equipment/armour``, baked
    textures in ``<root>/weapons/textures/<key>``, which is where the masters
    there resolve their images (``//textures/<key>/...``).

No bpy import: ``tools/build_all.sh`` runs this file as a command
(``python3 lib/outdir.py masters``).
"""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
CONFIG_NAME = "armoury.local.toml"
LAYOUTS = ("armoury", "tango-down-assets")


def _flag(argv, name):
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    return argv[argv.index(name) + 1] if name in argv[:-1] else None


def _config(root):
    path = os.path.join(root, CONFIG_NAME)
    if not os.path.isfile(path):
        return {}
    import tomllib
    with open(path, "rb") as handle:
        return tomllib.load(handle)


def _absolute(path, base):
    return os.path.normpath(os.path.join(base, os.path.expanduser(path)))


def settings(env=None, argv=None, root=ROOT):
    """The (output root, layout) in force."""
    env = os.environ if env is None else env
    argv = sys.argv if argv is None else argv
    config = _config(root)
    given = _flag(argv, "--out-dir") or env.get("ARMOURY_OUT")
    if given:
        base = _absolute(given, os.getcwd())
    elif config.get("out"):
        base = _absolute(config["out"], root)
    else:
        base = os.path.join(root, "out")
    layout = _flag(argv, "--layout") or env.get("ARMOURY_LAYOUT") or config.get("layout") \
        or "armoury"
    if layout not in LAYOUTS:
        raise SystemExit("outdir: layout %r is not one of %s" % (layout, ", ".join(LAYOUTS)))
    return base, layout


def masters_dir(**kw):
    base, layout = settings(**kw)
    return os.path.join(base, "weapons" if layout == "tango-down-assets" else "masters")


def equipment_dir(**kw):
    base, layout = settings(**kw)
    return os.path.join(base, "equipment", "kit") if layout == "tango-down-assets" \
        else os.path.join(base, "equipment")


def armour_dir(**kw):
    """Helmets, vests and plates: worn kit, kept apart from the hand-held equipment."""
    base, layout = settings(**kw)
    return os.path.join(base, "equipment", "armour") if layout == "tango-down-assets" \
        else os.path.join(base, "armour")


def master(filename, **kw):
    return os.path.join(masters_dir(**kw), filename)


def textures(default, key, **kw):
    """Where a weapon's baked sets live: ``default`` (its own folder) unless the
    layout is the asset repository's, which keeps one folder per weapon."""
    base, layout = settings(**kw)
    if layout == "tango-down-assets":
        return os.path.join(base, "weapons", "textures", key)
    return default


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "root"
    print({"root": lambda: settings()[0], "layout": lambda: settings()[1],
           "masters": masters_dir, "equipment": equipment_dir,
           "armour": armour_dir}[what]())
