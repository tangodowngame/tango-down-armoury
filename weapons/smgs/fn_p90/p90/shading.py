from weapon_kit import shading as kit

PREFIX = "P90"

FINISHES = {
    "Shell": kit.FINISHES["Furniture"],
    "Receiver": kit.FINISHES["Polymer"],
    "Steel": kit.FINISHES["Blued"],
    "Rubber": kit.FINISHES["Rubber"],
}


def name(finish):
    return PREFIX + "_" + finish


def sources():
    return kit.sources(PREFIX, FINISHES)


def names():
    return kit.names(PREFIX, FINISHES)


def set_properties():
    pass
