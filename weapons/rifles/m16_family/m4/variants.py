MUZZLE_ROOT = "M4_KACHider"

VARIANTS = {
    "M4A1": {
        "collections": ("Stock_Slide",),
        "replaces": {},
        "muzzle_shift": 0.0,
        "without": (),
    },
    "M16A4": {
        "collections": ("Base_M16A4", "Stock_A2"),
        "replaces": {
            "M4_Lower": "M16_Lower", "M4_Barrel": "M16_Barrel",
            "M4_FlashHider": "M16_FlashHider", "M4_BarrelNut": "M16_BarrelNut",
            "M4_FrontSightBase": "M16_FrontSightBase",
            "M4_HandguardCap": "M16_HandguardCap",
            "M4_HandguardTop": "M16_HandguardTop",
            "M4_HandguardBottom": "M16_HandguardBottom",
            "M4_ReceiverExtension": None,
        },
        "muzzle_shift": -0.1397,
        # the clamp's band is cut to the carbine handguard, 5 mm fatter than the rifle's
        "without": ("Torch_Clamp",),
    },
    "M16A2": {
        "collections": ("Base_M16A4", "Stock_A2", "Base_M16A2"),
        "replaces": {
            "M4_Lower": "M16A2_Lower", "M4_Upper": "M16A2_Upper", "M4_Rail": None,
            "M4_Trigger": "M16A2_Trigger", "M4_CarryHandle": "M16A2_RearSight",
            "M4_CarryHandleKnobs": None,
            "M4_Barrel": "M16_Barrel", "M4_FlashHider": "M16_FlashHider",
            "M4_BarrelNut": "M16A2_BarrelNut", "M4_FrontSightBase": "M16_FrontSightBase",
            "M4_HandguardCap": "M16A2_HandguardCap", "M4_HandguardTop": "M16_HandguardTop",
            "M4_HandguardBottom": "M16_HandguardBottom",
            "M4_PortCover": "M16A2_PortCover", "M4_ChargingHandle": "M16A2_ChargingHandle",
            "M4_ReceiverExtension": None, "M16_Lower": None, "M16_BarrelNut": None,
            "M16_HandguardCap": None,
        },
        "muzzle_shift": -0.1397,
        # the handle is part of the receiver, so there is no rail for a sight or a handle
        "without": ("Sight_CarryHandle", "Sight_M68", "Torch_Clamp"),
    },
    "M733": {
        "collections": ("Base_M16A2", "Base_M733", "Stock_M733"),
        "replaces": {
            "M4_Lower": "M733_Lower", "M4_Upper": "M733_Upper", "M4_Rail": None,
            "M4_Trigger": "M16A2_Trigger", "M4_CarryHandle": "M733_RearSight",
            "M4_CarryHandleKnobs": None,
            "M4_Barrel": "M733_Barrel", "M4_FlashHider": "M733_FlashHider",
            "M4_BarrelNut": "M16A2_BarrelNut", "M4_HandguardCap": "M733_HandguardCap",
            "M4_HandguardTop": "M733_HandguardTop",
            "M4_HandguardBottom": "M733_HandguardBottom",
            "M4_PortCover": "M733_PortCover", "M4_ChargingHandle": "M16A2_ChargingHandle",
            "M4_ReceiverExtension": "M733_Tube", "M16A2_Upper": None, "M16A2_Lower": None,
            "M16A2_RearSight": None, "M16A2_PortCover": None, "M16A2_HandguardCap": None,
        },
        "muzzle_shift": 0.0762,
        # no rail on top, and the clamp's band is cut to the M4A1's fatter handguard; the launcher's
        # clamp would close on the flash hider, as the barrel ends too soon ahead of the front sight
        "without": ("Sight_CarryHandle", "Sight_M68", "Torch_Clamp", "Launcher_M203"),
    },
}
DEFAULT = "M4A1"
COLLECTIONS = tuple(dict.fromkeys(c for v in VARIANTS.values() for c in v["collections"]))
SHARED = ("Base", "Mag_STANAG")


def dropped(variant):
    return tuple(VARIANTS[variant]["replaces"])


def collections(variant):
    return SHARED + VARIANTS[variant]["collections"]


def swap(names, variant):
    replaces = VARIANTS[variant]["replaces"]
    return tuple(n for n in (replaces.get(n, n) for n in names) if n is not None)


def offered(options, variant):
    return tuple(o for o in options if o not in VARIANTS[variant]["without"])


def brought(options, shown, variant):
    """The collections an option adds on one rifle only."""
    return tuple(c for n in shown for c in options[n].get("brings", {}).get(variant, ()))


def hidden(options, shown, variant):
    """The objects an option hides, as the variant fits them, plus what the variant drops."""
    stood_in = {o for n in shown for o in swap(options[n]["hides"], variant)}
    stood_in |= {o for n in shown for o in swap(options[n].get("hides_on", {}).get(variant, ()), variant)}
    return stood_in | set(dropped(variant))


def switched(options):
    """Every object whose visibility depends on the options or the variant."""
    out = set()
    for variant in VARIANTS:
        out |= hidden(options, offered(options, variant), variant)
    return out
