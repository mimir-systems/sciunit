"""
Unit representations for sciunit.

This module provides three levels of unit abstraction:
- Unit: Base unit with a symbol, dimension, and conversion factor
- PrefixedUnit: A base unit with an SI prefix applied (e.g., km, MPa)
- CompositeUnit: A combination of units with exponents (e.g., kg*m/s^2)
"""

from dataclasses import dataclass, field
from decimal import Decimal

from sciunit.core.dimension import Dimension
from sciunit.core.prefix import Prefix


def mul_units(
    unit1: "Unit | PrefixedUnit | CompositeUnit",
    unit2: "Unit | PrefixedUnit | CompositeUnit",
) -> "CompositeUnit":
    """Multiply two units together."""
    if isinstance(unit1, CompositeUnit):
        if isinstance(unit2, CompositeUnit):
            return CompositeUnit(unit1.components + unit2.components)
        return CompositeUnit(unit1.components + ((unit2, 1),))
    else:
        if isinstance(unit2, CompositeUnit):
            return mul_units(unit2, unit1)  # commutative, reuse logic
        return CompositeUnit(((unit1, 1), (unit2, 1)))


def div_units(
    unit1: "Unit | PrefixedUnit | CompositeUnit",
    unit2: "Unit | PrefixedUnit | CompositeUnit",
) -> "CompositeUnit":
    """Divide two units."""
    if isinstance(unit1, CompositeUnit):
        if isinstance(unit2, CompositeUnit):
            inverted = tuple((u, -e) for u, e in unit2.components)
            return CompositeUnit(unit1.components + inverted)
        return CompositeUnit(unit1.components + ((unit2, -1),))
    else:
        if isinstance(unit2, CompositeUnit):  # not commutative, cannot reuse logic
            inverted = tuple((u, -e) for u, e in unit2.components)
            return CompositeUnit(((unit1, 1),) + inverted)
        return CompositeUnit(((unit1, 1), (unit2, -1)))


@dataclass(frozen=True, slots=True)
class Unit:
    """
    Base unit representation.

    A Unit represents a fundamental or named unit of measurement with:
    - A name (e.g., "meter", "kilogram")
    - A symbol (e.g., "m", "kg")
    - A dimension (e.g., Length, Mass)
    - A conversion factor to SI base units
    - Optional offset for non-ratio scales (e.g., Celsius)

    Attributes:
        name: Full name of the unit (e.g., "meter")
        symbol: Short symbol (e.g., "m")
        dimension: Physical dimension
        factor: Conversion factor to SI base units
        offset: Offset for non-ratio scales (default 0)
        is_si: Whether SI prefixes can be applied
        aliases: Alternative names/symbols for the unit
    """

    name: str
    symbol: str
    dimension: Dimension
    factor: Decimal = field(default_factory=lambda: Decimal("1"))
    offset: Decimal = field(default_factory=lambda: Decimal("0"))
    is_si: bool = True
    aliases: tuple[str, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        # Ensure factor and offset are Decimal
        if not isinstance(self.factor, Decimal):
            object.__setattr__(self, "factor", Decimal(self.factor))
        if not isinstance(self.offset, Decimal):
            object.__setattr__(self, "offset", Decimal(self.offset))

    def with_prefix(self, prefix: "Prefix") -> "PrefixedUnit":
        """
        Apply an SI prefix to this unit.

        Args:
            prefix: The SI prefix to apply

        Returns:
            A PrefixedUnit combining this unit with the prefix

        Raises:
            ValueError: If this unit doesn't support SI prefixes
        """
        if not self.is_si:
            raise ValueError(f"Cannot apply SI prefix to non-SI unit: {self.name}")
        return PrefixedUnit(base_unit=self, prefix=prefix)

    def __mul__(self, other: "Unit | PrefixedUnit | CompositeUnit") -> "CompositeUnit":
        """Create composite unit from multiplication."""
        return mul_units(self, other)

    def __truediv__(self, other: "Unit | PrefixedUnit | CompositeUnit") -> "CompositeUnit":
        """Create composite unit from division."""
        return div_units(self, other)

    def __pow__(self, exp: int) -> "CompositeUnit":
        """Raise unit to a power."""
        return CompositeUnit(((self, exp),))

    def __str__(self) -> str:
        return self.symbol

    def __repr__(self) -> str:
        return f"Unit({self.name!r}, {self.symbol!r})"


@dataclass(frozen=True, slots=True)
class PrefixedUnit:
    """
    A unit with an SI prefix applied.

    For example: km (kilometer), MPa (megapascal), ns (nanosecond).

    Attributes:
        base_unit: The underlying unit without prefix
        prefix: The SI prefix applied
    """

    base_unit: Unit
    prefix: "Prefix"

    @property
    def symbol(self) -> str:
        """Combined symbol (e.g., 'km')."""
        return f"{self.prefix.symbol}{self.base_unit.symbol}"

    @property
    def name(self) -> str:
        """Combined name (e.g., 'kilometer')."""
        return f"{self.prefix.name}{self.base_unit.name}"

    @property
    def dimension(self) -> Dimension:
        """Dimension (same as base unit)."""
        return self.base_unit.dimension

    @property
    def factor(self) -> Decimal:
        """Combined conversion factor."""
        return self.base_unit.factor * self.prefix.factor

    @property
    def offset(self) -> Decimal:
        """Offset (same as base unit)."""
        return self.base_unit.offset

    @property
    def is_si(self) -> bool:
        """Always True for prefixed units."""
        return True

    def __mul__(self, other: "Unit | PrefixedUnit | CompositeUnit") -> "CompositeUnit":
        """Create composite unit from multiplication."""
        return mul_units(self, other)

    def __truediv__(self, other: "Unit | PrefixedUnit | CompositeUnit") -> "CompositeUnit":
        """Create composite unit from division."""
        return div_units(self, other)

    def __pow__(self, exp: int) -> "CompositeUnit":
        """Raise unit to a power."""
        return CompositeUnit(((self, exp),))

    def __str__(self) -> str:
        return self.symbol

    def __repr__(self) -> str:
        return f"PrefixedUnit({self.prefix.symbol}{self.base_unit.symbol})"


# Type alias for any single unit type
SingleUnit = Unit | PrefixedUnit


@dataclass(frozen=True)
class CompositeUnit:
    """
    A unit composed of multiple base/prefixed units with exponents.

    Examples:
    - m/s^2 has components ((m, 1), (s, -2))
    - kg*m/s^2 has components ((kg, 1), (m, 1), (s, -2))

    Components are normalized:
    - Like terms are combined
    - Zero exponents are removed
    - Sorted consistently (positive exponents first, then alphabetically)

    Attributes:
        components: Tuple of (unit, exponent) pairs
    """

    components: tuple[tuple[SingleUnit, int], ...]

    def __init__(
        self, components: tuple[tuple[SingleUnit, int], ...] | list[tuple[SingleUnit, int]]
    ) -> None:
        # Normalize: combine like terms, remove zeros, sort
        normalized = self._normalize(list(components))
        object.__setattr__(self, "components", tuple(normalized))

    @staticmethod
    def _normalize(
        components: list[tuple[SingleUnit, int]],
    ) -> list[tuple[SingleUnit, int]]:
        """Combine like terms and sort consistently."""
        # Group by symbol
        by_symbol: dict[str, tuple[SingleUnit, int]] = {}
        for unit, exp in components:
            key = unit.symbol
            if key in by_symbol:
                existing_unit, existing_exp = by_symbol[key]
                by_symbol[key] = (existing_unit, existing_exp + exp)
            else:
                by_symbol[key] = (unit, exp)

        # Remove zero exponents and sort
        result = [(u, e) for u, e in by_symbol.values() if e != 0]
        # Sort: positive exponents first (descending), then alphabetically
        result.sort(key=lambda x: (-x[1], x[0].symbol))
        return result

    @property
    def dimension(self) -> Dimension:
        """Calculate combined dimension from all components."""
        result = Dimension()
        for unit, exp in self.components:
            result = result * (unit.dimension**exp)
        return result

    @property
    def factor(self) -> Decimal:
        """Calculate combined conversion factor."""
        result = Decimal("1")
        for unit, exp in self.components:
            result *= unit.factor**exp
        return result

    @property
    def symbol(self) -> str:
        """
        Generate canonical symbol string.

        Format: "numerator / denominator"
        Examples: "kg m / s^2", "N / m^2", "W / m / K"
        """
        numerator: list[str] = []
        denominator: list[str] = []

        for unit, exp in self.components:
            sym = unit.symbol
            if exp > 0:
                if exp == 1:
                    numerator.append(sym)
                else:
                    numerator.append(f"{sym}^{exp}")
            else:
                abs_exp = abs(exp)
                if abs_exp == 1:
                    denominator.append(sym)
                else:
                    denominator.append(f"{sym}^{abs_exp}")

        num_str = " ".join(numerator) if numerator else "1"
        if denominator:
            return f"{num_str} / {' / '.join(denominator)}"
        return num_str

    def is_equivalent(self, other: "CompositeUnit | Unit | PrefixedUnit") -> bool:
        """
        Check if units are dimensionally equivalent.

        Two units are equivalent if they have the same dimension,
        meaning values can be converted between them.
        """
        return self.dimension == other.dimension

    def __mul__(self, other: "Unit | PrefixedUnit | CompositeUnit") -> "CompositeUnit":
        """Multiply composite units."""
        return mul_units(self, other)

    def __truediv__(self, other: "Unit | PrefixedUnit | CompositeUnit") -> "CompositeUnit":
        """Divide composite units."""
        return div_units(self, other)

    def __pow__(self, exp: int) -> "CompositeUnit":
        """Raise composite unit to a power."""
        new_components = tuple((u, e * exp) for u, e in self.components)
        return CompositeUnit(new_components)

    def __str__(self) -> str:
        return self.symbol

    def __repr__(self) -> str:
        return f"CompositeUnit({self.symbol!r})"

    def __eq__(self, other: object) -> bool:
        """Check equality based on normalized components."""
        if isinstance(other, CompositeUnit):
            return self.components == other.components
        if isinstance(other, (Unit, PrefixedUnit)) and len(self.components) == 1:
            # A composite with single component exp=1 equals that unit
            unit, exp = self.components[0]
            return exp == 1 and unit == other
        return False

    def __hash__(self) -> int:
        return hash(self.components)


# Type alias for any unit type
AnyUnit = Unit | PrefixedUnit | CompositeUnit


def get_dimension(unit: AnyUnit) -> Dimension:
    """Get the dimension of any unit type."""
    return unit.dimension


def get_factor(unit: AnyUnit) -> Decimal:
    """Get the conversion factor of any unit type."""
    return unit.factor


def get_symbol(unit: AnyUnit) -> str:
    """Get the symbol of any unit type."""
    return unit.symbol


def units_are_equivalent(unit1: AnyUnit, unit2: AnyUnit) -> bool:
    """
    Check if two units are dimensionally equivalent.

    Dimensionally equivalent units have the same physical dimension,
    meaning values can be converted between them (possibly with a
    different scale factor).
    """
    return get_dimension(unit1) == get_dimension(unit2)


def units_are_identical(unit1: AnyUnit, unit2: AnyUnit) -> bool:
    """
    Check if two units are identical (same dimension AND factor).

    Identical units represent the same scale, so 1 of unit1 equals
    1 of unit2.
    """
    return get_dimension(unit1) == get_dimension(unit2) and get_factor(unit1) == get_factor(unit2)
