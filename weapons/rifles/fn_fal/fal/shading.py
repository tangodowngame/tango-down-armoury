from weapon_kit import shading as kit

PREFIX = "FAL"
FINISHES = {name: kit.FINISHES[name] for name in ("Steel", "Blued", "Furniture")}


def sources():
    return kit.sources(PREFIX, FINISHES)


def names():
    return kit.names(PREFIX, FINISHES)


def material(finish):
    return PREFIX + "_" + finish
