"""The colours the smoke grenade is made in. Red, green, yellow and violet are the M18's; the white one stands for the
AN-M8 HC, a different grenade of the same shape in a light green can with black lettering. `words` run down the can."""
DEFAULT = "violet"
OLIVE = "#4a5230"
COLOURS = {
    "violet": dict(can=OLIVE, lid="#7a3fa6", ink="#8744b8", words=("SMOKE", "VIOLET")),
    "red": dict(can=OLIVE, lid="#b8301f", ink="#cc3f2a", words=("SMOKE", "RED")),
    "green": dict(can=OLIVE, lid="#8dbb97", ink="#98c4a1", words=("SMOKE", "GREEN")),
    "yellow": dict(can=OLIVE, lid="#cdbb3a", ink="#d6c545", words=("SMOKE", "YELLOW")),
    "white": dict(can="#93a87e", lid="#c6c5be", ink="#141413", words=("SMOKE", "WHITE", "HC")),
}


def asset_name(colour):
    return "smoke_nato" if colour == DEFAULT else "smoke_nato_" + colour
