from weapon_kit.scene import part, world


def fitted(name, collection, build, material, at, parent=None):
    """An object built about its own origin, then moved to `at` in the master frame.

    The mesh is the same to the bit on every gun, so the shared set's UVs fit it.
    """
    ob = part(name, collection, build, material, parent=parent)
    here = world(ob)
    ob.location = tuple(ob.location[i] + at[i] - here[i] for i in range(3))
    return ob
