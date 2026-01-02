"""
YAML loading utilities for unit definitions.

This module handles loading unit, prefix, and derived unit definitions
from YAML files.
"""

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

from sciunit.core.dimension import Dimension
from sciunit.core.prefix import Prefix
from sciunit.core.unit import Unit


def load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML file and return its contents."""
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)  # type: ignore[no-any-return]


def load_prefixes(path: Path) -> dict[str, Prefix]:
    """
    Load SI prefix definitions from a YAML file.

    Args:
        path: Path to the prefixes YAML file

    Returns:
        Dictionary mapping prefix symbols to Prefix objects
    """
    data = load_yaml(path)
    prefixes: dict[str, Prefix] = {}

    for prefix_data in data.get("prefixes", []):
        prefix = Prefix(
            name=prefix_data["name"],
            symbol=prefix_data["symbol"],
            factor=Decimal(str(prefix_data["factor"])),
        )
        prefixes[prefix.symbol] = prefix

        # Add aliases if present
        for alias in prefix_data.get("aliases", []):
            prefixes[alias] = prefix

    return prefixes


def load_units(path: Path) -> dict[str, Unit]:
    """
    Load unit definitions from a YAML file.

    Args:
        path: Path to the units YAML file

    Returns:
        Dictionary mapping unit symbols to Unit objects
    """
    data = load_yaml(path)
    units: dict[str, Unit] = {}

    for unit_data in data.get("units", []):
        dimension = Dimension.from_dict(unit_data.get("dimension", {}))

        # Parse factor (can be string for scientific notation)
        factor = Decimal(str(unit_data.get("factor", "1")))

        # Parse offset (for temperature scales)
        offset = Decimal(str(unit_data.get("offset", "0")))

        # Parse aliases
        aliases = tuple(unit_data.get("aliases", []))

        unit = Unit(
            name=unit_data["name"],
            symbol=unit_data["symbol"],
            dimension=dimension,
            factor=factor,
            offset=offset,
            is_si=unit_data.get("is_si", True),
            aliases=aliases,
        )

        units[unit.symbol] = unit

        # Also register by name
        units[unit.name] = unit

        # Register aliases
        for alias in aliases:
            units[alias] = unit

    return units


def load_derived_units(
    path: Path,
    base_units: dict[str, Unit],
    prefixes: dict[str, Prefix],
) -> dict[str, Unit]:
    """
    Load derived unit definitions from a YAML file.

    Derived units can be defined in two ways:
    1. By definition string (e.g., "kg m / s^2")
    2. By explicit dimension and factor

    Args:
        path: Path to the derived units YAML file
        base_units: Already loaded base units for resolving definitions
        prefixes: Loaded prefixes for resolving prefixed units in definitions

    Returns:
        Dictionary mapping unit symbols to Unit objects
    """
    data = load_yaml(path)
    units: dict[str, Unit] = {}

    # Create a combined lookup that includes base_units and grows as we load derived units
    # This allows derived units to reference previously loaded derived units (e.g., Pa = N/m^2)
    all_units: dict[str, Unit] = dict(base_units)

    for unit_data in data.get("derived_units", []):
        name = unit_data["name"]
        symbol = unit_data["symbol"]
        aliases = tuple(unit_data.get("aliases", []))

        if "definition" in unit_data:
            # Parse the definition string to get dimension and factor
            # Use all_units (which includes previously loaded derived units)
            dimension, factor = _compute_from_definition(
                unit_data["definition"],
                all_units,
                prefixes,
            )
        else:
            # Explicit dimension and factor
            dimension = Dimension.from_dict(unit_data.get("dimension", {}))
            factor = Decimal(str(unit_data.get("factor", "1")))

        offset = Decimal(str(unit_data.get("offset", "0")))
        is_si = unit_data.get("is_si", True)

        unit = Unit(
            name=name,
            symbol=symbol,
            dimension=dimension,
            factor=factor,
            offset=offset,
            is_si=is_si,
            aliases=aliases,
        )

        # Add to result dict
        units[unit.symbol] = unit
        units[unit.name] = unit
        for alias in aliases:
            units[alias] = unit

        # Also add to all_units so subsequent derived units can reference this one
        all_units[unit.symbol] = unit
        all_units[unit.name] = unit
        for alias in aliases:
            all_units[alias] = unit

    return units


def _compute_from_definition(
    definition: str,
    base_units: dict[str, Unit],
    prefixes: dict[str, Prefix],
) -> tuple[Dimension, Decimal]:
    """
    Compute dimension and factor from a unit definition string.

    This is a simplified parser for definition strings like:
    - "kg m / s^2" (Newton)
    - "N / m^2" (Pascal)
    - "J / s" (Watt)

    Args:
        definition: Unit definition string
        base_units: Base units for resolving symbols
        prefixes: Prefixes for resolving prefixed units

    Returns:
        Tuple of (dimension, factor)
    """
    dimension = Dimension()
    factor = Decimal("1")

    # Split by division
    if "/" in definition:
        parts = definition.split("/")
        # Numerator
        num_dim, num_factor = _parse_term_sequence(parts[0].strip(), base_units, prefixes)
        dimension = num_dim
        factor = num_factor

        # Denominators (each subsequent part)
        for denom_part in parts[1:]:
            denom_dim, denom_factor = _parse_term_sequence(denom_part.strip(), base_units, prefixes)
            dimension = dimension / denom_dim
            factor = factor / denom_factor
    else:
        dimension, factor = _parse_term_sequence(definition.strip(), base_units, prefixes)

    return dimension, factor


def _parse_term_sequence(
    sequence: str,
    base_units: dict[str, Unit],
    prefixes: dict[str, Prefix],
) -> tuple[Dimension, Decimal]:
    """
    Parse a sequence of unit terms (multiplied together).

    Handles: "kg m", "s^2", "N m", etc.

    Args:
        sequence: Space-separated unit terms
        base_units: Base units for resolving symbols
        prefixes: Prefixes for resolving prefixed units

    Returns:
        Tuple of (dimension, factor)
    """
    dimension = Dimension()
    factor = Decimal("1")

    # Split by spaces (implicit multiplication) or explicit *
    terms = sequence.replace("*", " ").split()

    for term in terms:
        term = term.strip()
        if not term:
            continue

        # Check for exponent
        if "^" in term:
            unit_part, exp_str = term.split("^")
            exponent = int(exp_str)
        else:
            unit_part = term
            exponent = 1

        # Look up the unit
        unit_dim, unit_factor = _resolve_unit(unit_part, base_units, prefixes)

        # Apply exponent
        dimension = dimension * (unit_dim**exponent)
        factor = factor * (unit_factor**exponent)

    return dimension, factor


def _resolve_unit(
    symbol: str,
    base_units: dict[str, Unit],
    prefixes: dict[str, Prefix],
) -> tuple[Dimension, Decimal]:
    """
    Resolve a unit symbol to its dimension and factor.

    Handles prefixed units like "km", "MPa".

    Args:
        symbol: Unit symbol (possibly prefixed)
        base_units: Base units for resolving symbols
        prefixes: Prefixes for resolving prefixed units

    Returns:
        Tuple of (dimension, factor)
    """
    # Try direct lookup first
    if symbol in base_units:
        unit = base_units[symbol]
        return unit.dimension, unit.factor

    # Try to split prefix
    for prefix_symbol in sorted(prefixes.keys(), key=len, reverse=True):
        if symbol.startswith(prefix_symbol) and len(symbol) > len(prefix_symbol):
            base_symbol = symbol[len(prefix_symbol) :]
            if base_symbol in base_units:
                unit = base_units[base_symbol]
                if unit.is_si:
                    prefix = prefixes[prefix_symbol]
                    return unit.dimension, unit.factor * prefix.factor

    raise ValueError(f"Unknown unit: {symbol}")
