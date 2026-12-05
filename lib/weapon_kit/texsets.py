import os

MAPS = ("bc", "orm", "n")


class TextureSets:

    def __init__(self, prefix, folder, sets, variant_sets=(), alternates=None, homes=None,
                 shipped=None):
        self.prefix = prefix
        self.folder = folder
        self.sets = sets
        self.variant_sets = tuple(variant_sets)
        self.alternates = dict(alternates or {})
        self.homes = dict(homes or {})
        self.shipped = dict(shipped or {})

    def _home(self, name):
        return self.homes.get(name, (self.prefix, self.folder))

    def material(self, name):
        return self._home(name)[0] + "_" + name

    def image(self, name, kind):
        prefix, folder = self._home(name)
        return os.path.join(folder, f"{prefix.lower()}_{name.lower()}_{kind}.png")

    def images_present(self):
        return all(os.path.exists(self.image(s, k)) for s in self.sets if s not in self.shipped
                   for k in MAPS) and \
            all(os.path.exists(self.image(a, "bc")) for a in self.alternates)

    def missing_shipped(self):
        return [self.image(s, k) for s in self.shipped for k in MAPS
                if not os.path.exists(self.image(s, k))]

    def alternates_of(self, name):
        return [a for a, s in self.alternates.items() if s == name]
