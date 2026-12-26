"""Parts a swing-out revolver is made from, with every size and position an argument: the cylinder with
its chambers, flutes and stop notches, the ejector, the crane and its hinge, and where each round sits.
Metres in the master frame: muzzle -Y, up +Z, left +X. A gun animates a reload in the order the parts
hang from one another: crane, then cylinder, then ejector and rounds."""
from .crane import Hinge
from .cylinder import Cylinder, outward, polish

__all__ = ["Cylinder", "Hinge", "outward", "polish"]
