"""
sciunit - Scientific unit parsing and manipulation library.

A Python library for parsing, validating, and converting scientific units.
Supports SI and imperial units, compound units, and dimensional analysis.

Basic usage:
    from sciunit import UnitRegistry

    ureg = UnitRegistry()

    # Parse a unit string
    unit = ureg.parse("kg m / s^2")

    # Check equivalence
    ureg.is_equivalent("J/s", "W")  # True
    ureg.is_equivalent("N", "kg m / s^2")  # True
"""

from sciunit.core.dimension import Dimension
from sciunit.core.unit import CompositeUnit, PrefixedUnit, Unit
from sciunit.registry.registry import UnitRegistry

__version__ = "0.1.0"

__all__ = [
    "Dimension",
    "Unit",
    "PrefixedUnit",
    "CompositeUnit",
    "UnitRegistry",
    "__version__",
]
