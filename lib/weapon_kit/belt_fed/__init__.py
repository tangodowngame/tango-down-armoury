"""Shapes the belt-fed guns share, with every position and size an argument. Metres in the master
frame: muzzle -Y, up +Z, left +X. A belt's path is a line of (x, z) points across the gun, from the
round in the feedway outwards."""
from .belt import M13, M27, Link, build, stations  # noqa: F401
