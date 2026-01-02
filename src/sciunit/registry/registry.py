"""
Central unit registry and management.

The UnitRegistry is the main entry point for the sciunit library.
It manages all known units and provides parsing and equivalence checking.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from sciunit.core.dimension import Dimension
from sciunit.core.prefix import Prefix
from sciunit.core.unit import AnyUnit, PrefixedUnit, Unit

if TYPE_CHECKING:
    from sciunit.parser.parser import UnitParser


class UnknownUnitError(KeyError):
    """Raised when a unit symbol cannot be resolved."""

    def __init__(self, symbol: str) -> None:
        self.symbol = symbol
        super().__init__(f"Unknown unit: {symbol}")


class UnitRegistry:
    """
    Central registry for units, prefixes, and parsing.

    The UnitRegistry is the main interface for working with units:
    - Parse unit strings into Unit objects
    - Check dimensional equivalence between units
    - Look up units by symbol or name
    - Register custom units

    Usage:
        ureg = UnitRegistry()
        unit = ureg.parse("kg m / s^2")
        ureg.is_equivalent("J/s", "W")  # True
    """

    def __init__(self, definitions_path: Path | None = None) -> None:
        """
        Initialize the registry and load default unit definitions.

        Args:
            definitions_path: Optional path to custom unit definitions.
                If not provided, uses the built-in definitions.
        """
        self._units: dict[str, Unit] = {}
        self._prefixes: dict[str, Prefix] = {}
        self._parser: UnitParser | None = None

        # Load definitions
        if definitions_path is None:
            definitions_path = Path(__file__).parent.parent / "data"
        self._load_definitions(definitions_path)

    def _load_definitions(self, path: Path) -> None:
        """Load unit definitions from YAML files."""
        from sciunit.registry.loader import load_derived_units, load_prefixes, load_units

        # Load prefixes
        prefixes_path = path / "prefixes.yaml"
        if prefixes_path.exists():
            self._prefixes = load_prefixes(prefixes_path)

        # Load base units
        base_path = path / "base_units.yaml"
        if base_path.exists():
            self._units.update(load_units(base_path))

        # Load imperial units
        imperial_path = path / "imperial_units.yaml"
        if imperial_path.exists():
            self._units.update(load_units(imperial_path))

        # Load derived units (needs base units and prefixes for definitions)
        derived_path = path / "derived_units.yaml"
        if derived_path.exists():
            derived = load_derived_units(derived_path, self._units, self._prefixes)
            self._units.update(derived)

    @property
    def parser(self) -> "UnitParser":
        """Get the parser (lazy initialization)."""
        if self._parser is None:
            from sciunit.parser.parser import UnitParser

            self._parser = UnitParser(self)
        return self._parser

    def parse(self, unit_string: str) -> AnyUnit:
        """
        Parse a unit string into a Unit object.

        Args:
            unit_string: The unit expression to parse (e.g., "kg m / s^2")

        Returns:
            Parsed unit (Unit, PrefixedUnit, or CompositeUnit)

        Raises:
            ParseError: If the string cannot be parsed
            UnknownUnitError: If a unit symbol is not found

        Examples:
            >>> ureg = UnitRegistry()
            >>> ureg.parse("m/s")
            CompositeUnit('m / s')
            >>> ureg.parse("kg m / s^2")
            CompositeUnit('kg m / s^2')
        """
        return self.parser.parse(unit_string)

    def is_equivalent(self, unit1: str | AnyUnit, unit2: str | AnyUnit) -> bool:
        """
        Check if two units are dimensionally equivalent.

        Dimensionally equivalent units have the same physical dimension,
        meaning values can be converted between them.

        Args:
            unit1: First unit (string or Unit object)
            unit2: Second unit (string or Unit object)

        Returns:
            True if units are dimensionally equivalent

        Examples:
            >>> ureg = UnitRegistry()
            >>> ureg.is_equivalent("J/s", "W")
            True
            >>> ureg.is_equivalent("N", "kg m / s^2")
            True
            >>> ureg.is_equivalent("m", "s")
            False
        """
        u1 = self._ensure_unit(unit1)
        u2 = self._ensure_unit(unit2)
        return u1.dimension == u2.dimension

    def is_identical(self, unit1: str | AnyUnit, unit2: str | AnyUnit) -> bool:
        """
        Check if two units are identical (same dimension AND factor).

        Identical units represent the same scale, so 1 of unit1 equals
        1 of unit2 exactly.

        Args:
            unit1: First unit (string or Unit object)
            unit2: Second unit (string or Unit object)

        Returns:
            True if units are identical
        """
        u1 = self._ensure_unit(unit1)
        u2 = self._ensure_unit(unit2)
        return u1.dimension == u2.dimension and u1.factor == u2.factor

    def get_dimension(self, unit: str | AnyUnit) -> Dimension:
        """
        Get the dimension of a unit.

        Args:
            unit: Unit string or object

        Returns:
            Dimension of the unit
        """
        u = self._ensure_unit(unit)
        return u.dimension

    def resolve_unit(self, symbol: str) -> AnyUnit:
        """
        Resolve a unit symbol to a Unit object.

        Handles:
        - Direct unit lookup (e.g., "m", "kg", "N")
        - Prefixed units (e.g., "km", "MPa", "ns")

        Args:
            symbol: Unit symbol to resolve

        Returns:
            The resolved unit

        Raises:
            UnknownUnitError: If the symbol cannot be resolved
        """
        # Try direct lookup first
        if symbol in self._units:
            return self._units[symbol]

        # Try to split prefix from unit
        # Try longer prefixes first (e.g., "da" before "d")
        for prefix_symbol in sorted(self._prefixes.keys(), key=len, reverse=True):
            if symbol.startswith(prefix_symbol) and len(symbol) > len(prefix_symbol):
                base_symbol = symbol[len(prefix_symbol) :]
                if base_symbol in self._units:
                    base_unit = self._units[base_symbol]
                    if base_unit.is_si:
                        prefix = self._prefixes[prefix_symbol]
                        return PrefixedUnit(base_unit=base_unit, prefix=prefix)

        raise UnknownUnitError(symbol)

    def get_unit(self, name: str) -> Unit:
        """
        Get a base unit by name or symbol.

        Args:
            name: Unit name or symbol

        Returns:
            The Unit object

        Raises:
            UnknownUnitError: If not found
        """
        if name in self._units:
            return self._units[name]
        raise UnknownUnitError(name)

    def get_prefix(self, symbol: str) -> Prefix:
        """
        Get a prefix by symbol.

        Args:
            symbol: Prefix symbol (e.g., "k", "M", "m")

        Returns:
            The Prefix object

        Raises:
            KeyError: If not found
        """
        if symbol in self._prefixes:
            return self._prefixes[symbol]
        raise KeyError(f"Unknown prefix: {symbol}")

    def register_unit(self, unit: Unit) -> None:
        """
        Register a custom unit.

        Args:
            unit: The Unit to register
        """
        self._units[unit.symbol] = unit
        self._units[unit.name] = unit
        for alias in unit.aliases:
            self._units[alias] = unit

    def validate(self, unit_string: str) -> bool:
        """
        Check if a unit string is valid.

        Args:
            unit_string: The unit expression to validate

        Returns:
            True if the string is a valid unit expression
        """
        return self.parser.validate(unit_string)

    def list_units(self) -> list[Unit]:
        """
        List all registered units.

        Returns:
            List of all unique Unit objects (not aliases)
        """
        seen: set[str] = set()
        units: list[Unit] = []
        for unit in self._units.values():
            if unit.symbol not in seen:
                seen.add(unit.symbol)
                units.append(unit)
        return sorted(units, key=lambda u: u.symbol)

    def list_prefixes(self) -> list[Prefix]:
        """
        List all registered prefixes.

        Returns:
            List of all unique Prefix objects
        """
        seen: set[str] = set()
        prefixes: list[Prefix] = []
        for prefix in self._prefixes.values():
            if prefix.symbol not in seen:
                seen.add(prefix.symbol)
                prefixes.append(prefix)
        return sorted(prefixes, key=lambda p: float(p.factor), reverse=True)

    def _ensure_unit(self, unit: str | AnyUnit) -> AnyUnit:
        """Ensure we have a Unit object (parse if string)."""
        if isinstance(unit, str):
            return self.parse(unit)
        return unit

    def __contains__(self, symbol: str) -> bool:
        """Check if a unit symbol is known."""
        try:
            self.resolve_unit(symbol)
            return True
        except UnknownUnitError:
            return False
