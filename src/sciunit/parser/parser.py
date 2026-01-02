"""
Unit string parser using Lark.

Provides grammar-based parsing of unit expressions with proper
operator precedence and good error messages.
"""

from pathlib import Path
from typing import TYPE_CHECKING

from lark import Lark
from lark.exceptions import LarkError

from sciunit.core.unit import AnyUnit
from sciunit.parser.transformer import UnitTransformer

if TYPE_CHECKING:
    from sciunit.registry.registry import UnitRegistry


class ParseError(Exception):
    """Error during unit string parsing."""

    def __init__(self, message: str, input_string: str) -> None:
        self.input_string = input_string
        super().__init__(f"Failed to parse '{input_string}': {message}")


class UnitParser:
    """
    Grammar-based unit string parser using Lark.

    Handles:
    - Simple units: m, kg, s
    - Prefixed units: km, mm, kPa
    - Multiplication: kg*m, kg m (space)
    - Division: m/s, kg/m^3
    - Exponents: m^2, s^-2
    - Complex expressions: kg m / s^2, kPa*m/K

    Precedence (lowest to highest):
    1. Division (/)
    2. Multiplication (*, space)
    3. Exponentiation (^)
    4. Parentheses
    """

    # Inline grammar as fallback if file not found
    GRAMMAR = r"""
    start: expr

    // Main expression - division has lowest precedence
    // _DIV has underscore so the token is not passed to transformer
    expr: term (_DIV term)*

    // Terms are factors multiplied together
    // Explicit (*) or implicit (space/adjacency) multiplication
    term: factor (_MUL? factor)*

    // Factors can have exponents
    factor: base _POWER SIGNED_INT  -> power
          | base

    // Base can be a unit or parenthesized expression
    base: "(" expr ")"             -> paren
        | UNIT_NAME                -> unit

    // Terminals
    UNIT_NAME: /[a-zA-Z\u00B0\u00B5\u03BC\u03A9°µΩ][a-zA-Z0-9_]*/
    SIGNED_INT: /-?[0-9]+/

    // Underscore prefix makes these invisible to transformer
    _MUL: "*" | "\u00B7" | "\u22C5"
    _DIV: "/" | "per"
    _POWER: "^" | "**"

    %import common.WS
    %ignore WS
    """

    def __init__(self, registry: "UnitRegistry") -> None:
        """
        Initialize the parser.

        Args:
            registry: UnitRegistry for resolving unit symbols
        """
        self.registry = registry
        self.transformer = UnitTransformer(registry)

        # Try to load grammar from file, fall back to inline
        grammar_path = Path(__file__).parent / "grammar.lark"
        if grammar_path.exists():
            self.lark = Lark.open(
                str(grammar_path),
                parser="lalr",
                transformer=self.transformer,
            )
        else:
            self.lark = Lark(
                self.GRAMMAR,
                parser="lalr",
                transformer=self.transformer,
            )

    def parse(self, unit_string: str) -> AnyUnit:
        """
        Parse a unit string into a Unit object.

        Args:
            unit_string: The unit expression to parse (e.g., "kg m / s^2")

        Returns:
            Parsed unit (Unit, PrefixedUnit, or CompositeUnit)

        Raises:
            ParseError: If the string cannot be parsed
        """
        # Normalize input
        normalized = self._normalize(unit_string)

        if not normalized:
            raise ParseError("Empty unit string", unit_string)

        try:
            result = self.lark.parse(normalized)
            # With transformer, result is already the unit object
            return result  # type: ignore[return-value]
        except LarkError as e:
            raise ParseError(str(e), unit_string) from e

    def _normalize(self, s: str) -> str:
        """
        Normalize unit string before parsing.

        Handles:
        - Unicode superscripts (², ³)
        - Unicode operators (·, ÷)
        - Whitespace normalization
        """
        # Replace unicode superscripts with ^N
        superscripts = {
            "\u00b2": "^2",  # ²
            "\u00b3": "^3",  # ³
            "\u00b9": "^1",  # ¹
            "\u2070": "^0",  # ⁰
            "\u2074": "^4",  # ⁴
            "\u2075": "^5",  # ⁵
            "\u2076": "^6",  # ⁶
            "\u2077": "^7",  # ⁷
            "\u2078": "^8",  # ⁸
            "\u2079": "^9",  # ⁹
            "\u207b": "-",  # ⁻ (superscript minus, combine with following digit)
        }
        for old, new in superscripts.items():
            s = s.replace(old, new)

        # Replace unicode operators
        s = s.replace("\u00d7", "*")  # ×
        s = s.replace("\u2215", "/")  # ∕ (division slash)
        s = s.replace("\u00f7", "/")  # ÷

        # Normalize whitespace
        s = " ".join(s.split())

        return s

    def validate(self, unit_string: str) -> bool:
        """
        Check if a unit string is valid.

        Args:
            unit_string: The unit expression to validate

        Returns:
            True if the string is a valid unit expression
        """
        try:
            self.parse(unit_string)
            return True
        except Exception:
            # Catches ParseError, UnknownUnitError, and any other errors
            return False
