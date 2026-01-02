"""
Parse tree transformer for unit expressions.

Converts Lark parse trees into Unit/CompositeUnit objects.
"""

from typing import TYPE_CHECKING

from lark import Transformer, v_args

from sciunit.core.unit import AnyUnit, CompositeUnit

if TYPE_CHECKING:
    from sciunit.registry.registry import UnitRegistry


class UnitTransformer(Transformer[object, AnyUnit]):
    """
    Transform Lark parse trees into Unit objects.

    This transformer walks the parse tree produced by Lark and
    constructs the appropriate Unit, PrefixedUnit, or CompositeUnit
    objects.
    """

    def __init__(self, registry: "UnitRegistry") -> None:
        """
        Initialize the transformer.

        Args:
            registry: UnitRegistry for looking up unit symbols
        """
        super().__init__()
        self.registry = registry

    @v_args(inline=True)
    def start(self, expr: AnyUnit) -> AnyUnit:
        """Handle the start rule."""
        return expr

    @v_args(inline=True)
    def expr(self, *terms: AnyUnit) -> AnyUnit:
        """
        Handle expression with division.

        expr: term (DIV term)*

        The first term is the numerator, subsequent terms are denominators.
        """
        if len(terms) == 1:
            return terms[0]

        # First term is numerator
        result = self._ensure_composite(terms[0])

        # Subsequent terms are denominators
        for term in terms[1:]:
            result = result / term

        return result

    @v_args(inline=True)
    def term(self, *factors: AnyUnit) -> AnyUnit:
        """
        Handle term with multiplication.

        term: factor (MUL factor)*
        """
        if len(factors) == 1:
            return factors[0]

        # Multiply all factors together
        result = self._ensure_composite(factors[0])
        for factor in factors[1:]:
            result = result * factor

        return result

    @v_args(inline=True)
    def power(self, base: AnyUnit, exp_token: object) -> AnyUnit:
        """
        Handle exponentiation.

        factor: base POWER SIGNED_INT
        """
        exp = int(str(exp_token))
        return base**exp

    @v_args(inline=True)
    def factor(self, value: AnyUnit) -> AnyUnit:
        """Handle factor (pass-through)."""
        return value

    @v_args(inline=True)
    def base(self, value: AnyUnit) -> AnyUnit:
        """Handle base (pass-through)."""
        return value

    @v_args(inline=True)
    def paren(self, expr: AnyUnit) -> AnyUnit:
        """Handle parenthesized expression."""
        return expr

    @v_args(inline=True)
    def unit(self, name_token: object) -> AnyUnit:
        """
        Handle unit name lookup.

        Resolves the unit symbol using the registry.
        Handles both plain units and prefixed units.
        """
        name = str(name_token)
        return self.registry.resolve_unit(name)

    def _ensure_composite(self, unit: AnyUnit) -> CompositeUnit:
        """Ensure we have a CompositeUnit for arithmetic."""
        if isinstance(unit, CompositeUnit):
            return unit
        return CompositeUnit(((unit, 1),))
