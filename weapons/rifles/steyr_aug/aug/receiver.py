from . import fitted
from .shading import material


def build():
    fitted.build(material("Anodised"), material("Lens"))
