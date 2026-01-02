"""
SI prefix definitions and handling.

SI prefixes are applied to base units to create multiples and submultiples.
For example: km = kilo + meter, ns = nano + second.

Prefixes should only be applied to SI units (not imperial units like pounds).
"""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Prefix:
    """
    SI prefix representation.

    Attributes:
        name: Full name (e.g., "kilo", "mega")
        symbol: Short symbol (e.g., "k", "M")
        factor: Multiplication factor as Decimal (e.g., Decimal("1000") for kilo)
    """

    name: str
    symbol: str
    factor: Decimal

    def __str__(self) -> str:
        return self.symbol

    def __repr__(self) -> str:
        return f"Prefix({self.name!r}, {self.symbol!r}, {self.factor})"


# Standard SI prefixes (large)
YOTTA = Prefix("yotta", "Y", Decimal("1e24"))
ZETTA = Prefix("zetta", "Z", Decimal("1e21"))
EXA = Prefix("exa", "E", Decimal("1e18"))
PETA = Prefix("peta", "P", Decimal("1e15"))
TERA = Prefix("tera", "T", Decimal("1e12"))
GIGA = Prefix("giga", "G", Decimal("1e9"))
MEGA = Prefix("mega", "M", Decimal("1e6"))
KILO = Prefix("kilo", "k", Decimal("1e3"))
HECTO = Prefix("hecto", "h", Decimal("1e2"))
DECA = Prefix("deca", "da", Decimal("1e1"))

# Standard SI prefixes (small)
DECI = Prefix("deci", "d", Decimal("1e-1"))
CENTI = Prefix("centi", "c", Decimal("1e-2"))
MILLI = Prefix("milli", "m", Decimal("1e-3"))
MICRO = Prefix("micro", "\u00b5", Decimal("1e-6"))  # Greek mu: µ
NANO = Prefix("nano", "n", Decimal("1e-9"))
PICO = Prefix("pico", "p", Decimal("1e-12"))
FEMTO = Prefix("femto", "f", Decimal("1e-15"))
ATTO = Prefix("atto", "a", Decimal("1e-18"))
ZEPTO = Prefix("zepto", "z", Decimal("1e-21"))
YOCTO = Prefix("yocto", "y", Decimal("1e-24"))

# All prefixes ordered by factor (largest to smallest)
# This ordering is important for prefix detection in parsing
ALL_PREFIXES: tuple[Prefix, ...] = (
    YOTTA,
    ZETTA,
    EXA,
    PETA,
    TERA,
    GIGA,
    MEGA,
    KILO,
    HECTO,
    DECA,
    DECI,
    CENTI,
    MILLI,
    MICRO,
    NANO,
    PICO,
    FEMTO,
    ATTO,
    ZEPTO,
    YOCTO,
)

# Mapping from symbol to prefix (includes common alternatives)
PREFIX_BY_SYMBOL: dict[str, Prefix] = {prefix.symbol: prefix for prefix in ALL_PREFIXES}
PREFIX_BY_SYMBOL["u"] = MICRO  # ASCII alternative for micro

# Mapping from name to prefix
PREFIX_BY_NAME: dict[str, Prefix] = {p.name: p for p in ALL_PREFIXES}


def get_prefix_by_symbol(symbol: str) -> Prefix | None:
    """
    Look up a prefix by its symbol.

    Args:
        symbol: Prefix symbol (e.g., "k", "M", "u")

    Returns:
        Prefix if found, None otherwise
    """
    return PREFIX_BY_SYMBOL.get(symbol)


def get_prefix_by_name(name: str) -> Prefix | None:
    """
    Look up a prefix by its full name.

    Args:
        name: Prefix name (e.g., "kilo", "mega")

    Returns:
        Prefix if found, None otherwise
    """
    return PREFIX_BY_NAME.get(name.lower())


def try_split_prefix(symbol: str, known_unit_symbols: set[str]) -> tuple[Prefix | None, str]:
    """
    Try to split a symbol into a prefix and base unit symbol.

    Attempts to find the longest prefix such that the remainder
    is a known unit symbol.

    Args:
        symbol: Full symbol (e.g., "km", "MPa")
        known_unit_symbols: Set of known unit symbols (e.g., {"m", "Pa"})

    Returns:
        Tuple of (prefix, base_symbol) if a valid split is found,
        or (None, symbol) if no prefix applies
    """
    # Try two-character prefixes first (like "da" for deca)
    if len(symbol) > 2:
        prefix_candidate = symbol[:2]
        base_candidate = symbol[2:]
        if prefix_candidate in PREFIX_BY_SYMBOL and base_candidate in known_unit_symbols:
            return PREFIX_BY_SYMBOL[prefix_candidate], base_candidate

    # Try single-character prefixes
    if len(symbol) > 1:
        prefix_candidate = symbol[0]
        base_candidate = symbol[1:]
        if prefix_candidate in PREFIX_BY_SYMBOL and base_candidate in known_unit_symbols:
            return PREFIX_BY_SYMBOL[prefix_candidate], base_candidate

    return None, symbol
