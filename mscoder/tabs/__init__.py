"""Tabs package for MSCoder."""

from .about import AboutTab
from .checksum import ChecksumTab
from .converter import VinConverterTab
from .copier import IsnCopierTab
from .replacer import VinReplacerTab

__all__ = [
    "VinConverterTab",
    "VinReplacerTab",
    "IsnCopierTab",
    "ChecksumTab",
    "AboutTab",
]
