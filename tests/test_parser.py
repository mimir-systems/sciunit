"""Tests for the unit parser."""

import pytest

from sciunit import UnitRegistry
from sciunit.core.dimension import Dimension
from sciunit.core.unit import CompositeUnit, PrefixedUnit, Unit
from sciunit.parser.parser import ParseError
from sciunit.registry.registry import UnknownUnitError


class TestParserBasic:
    """Basic parsing tests."""

    def test_parse_simple_unit(self, ureg: UnitRegistry) -> None:
        """Parse simple unit symbol."""
        unit = ureg.parse("m")
        assert isinstance(unit, Unit)
        assert unit.symbol == "m"
        assert unit.dimension == Dimension.LENGTH

    def test_parse_kilogram(self, ureg: UnitRegistry) -> None:
        """Parse kg (special case - defined as base unit)."""
        unit = ureg.parse("kg")
        assert unit.dimension == Dimension.MASS

    def test_parse_prefixed_unit(self, ureg: UnitRegistry) -> None:
        """Parse prefixed unit like km."""
        unit = ureg.parse("km")
        assert isinstance(unit, PrefixedUnit)
        assert unit.symbol == "km"
        assert unit.dimension == Dimension.LENGTH

    def test_parse_milli_prefix(self, ureg: UnitRegistry) -> None:
        """Parse milli-prefixed unit."""
        unit = ureg.parse("mm")
        assert isinstance(unit, PrefixedUnit)
        assert unit.symbol == "mm"

    def test_parse_mega_prefix(self, ureg: UnitRegistry) -> None:
        """Parse mega-prefixed unit."""
        unit = ureg.parse("MPa")
        assert isinstance(unit, PrefixedUnit)
        assert "Pa" in unit.symbol or unit.symbol == "MPa"

    def test_parse_unknown_unit_fails(self, ureg: UnitRegistry) -> None:
        """Parsing unknown unit raises error."""
        with pytest.raises((ParseError, UnknownUnitError)):
            ureg.parse("unknown_unit")


class TestParserOperators:
    """Test parsing with operators."""

    def test_parse_division(self, ureg: UnitRegistry) -> None:
        """Parse unit with division."""
        unit = ureg.parse("m/s")
        assert isinstance(unit, CompositeUnit)
        assert unit.dimension == Dimension.VELOCITY

    def test_parse_multiplication_star(self, ureg: UnitRegistry) -> None:
        """Parse explicit multiplication with *."""
        unit = ureg.parse("kg*m")
        assert isinstance(unit, CompositeUnit)
        assert unit.dimension == Dimension(L=1, M=1)

    def test_parse_multiplication_space(self, ureg: UnitRegistry) -> None:
        """Parse implicit multiplication with space."""
        unit = ureg.parse("kg m")
        assert isinstance(unit, CompositeUnit)
        assert unit.dimension == Dimension(L=1, M=1)

    def test_parse_exponent(self, ureg: UnitRegistry) -> None:
        """Parse unit with exponent."""
        unit = ureg.parse("m^2")
        assert isinstance(unit, CompositeUnit)
        assert unit.dimension == Dimension(L=2)

    def test_parse_negative_exponent(self, ureg: UnitRegistry) -> None:
        """Parse unit with negative exponent."""
        unit = ureg.parse("s^-1")
        assert isinstance(unit, CompositeUnit)
        assert unit.dimension == Dimension.FREQUENCY

    def test_parse_complex_expression(self, ureg: UnitRegistry) -> None:
        """Parse complex unit expression (Newton)."""
        unit = ureg.parse("kg m / s^2")
        assert isinstance(unit, CompositeUnit)
        assert unit.dimension == Dimension.FORCE

    def test_parse_density(self, ureg: UnitRegistry) -> None:
        """Parse density unit."""
        unit = ureg.parse("kg/m^3")
        assert unit.dimension == Dimension.DENSITY

    def test_parse_g_per_cm3(self, ureg: UnitRegistry) -> None:
        """Parse g/cm^3 (common density unit)."""
        unit = ureg.parse("g/cm^3")
        assert unit.dimension == Dimension.DENSITY


class TestParserEquivalence:
    """Test that equivalent expressions parse to equivalent units."""

    def test_space_equals_star(self, ureg: UnitRegistry) -> None:
        """'kg m' and 'kg*m' are equivalent."""
        u1 = ureg.parse("kg m")
        u2 = ureg.parse("kg*m")
        assert u1.dimension == u2.dimension
        assert u1.factor == u2.factor

    def test_different_orderings(self, ureg: UnitRegistry) -> None:
        """Different orderings give same dimension."""
        u1 = ureg.parse("kg m / s^2")
        u2 = ureg.parse("m kg / s^2")
        assert u1.dimension == u2.dimension

    def test_multiple_divisions(self, ureg: UnitRegistry) -> None:
        """Handle multiple divisions."""
        # W / m / K = thermal conductivity = [L M T^-3 Theta^-1]
        unit = ureg.parse("W / m / K")
        expected = Dimension(L=1, M=1, T=-3, Theta=-1)
        assert unit.dimension == expected


class TestParserRealWorldUnits:
    """Test parsing real-world unit expressions."""

    def test_parse_newton(self, ureg: UnitRegistry) -> None:
        """Parse Newton (named unit)."""
        unit = ureg.parse("N")
        assert unit.dimension == Dimension.FORCE

    def test_parse_pascal(self, ureg: UnitRegistry) -> None:
        """Parse Pascal (named unit)."""
        unit = ureg.parse("Pa")
        assert unit.dimension == Dimension.PRESSURE

    def test_parse_joule(self, ureg: UnitRegistry) -> None:
        """Parse Joule (named unit)."""
        unit = ureg.parse("J")
        assert unit.dimension == Dimension.ENERGY

    def test_parse_watt(self, ureg: UnitRegistry) -> None:
        """Parse Watt (named unit)."""
        unit = ureg.parse("W")
        assert unit.dimension == Dimension.POWER

    def test_parse_imperial_length(self, ureg: UnitRegistry) -> None:
        """Parse imperial length unit."""
        unit = ureg.parse("ft")
        assert unit.dimension == Dimension.LENGTH

    def test_parse_imperial_mass(self, ureg: UnitRegistry) -> None:
        """Parse imperial mass unit."""
        unit = ureg.parse("lb")
        assert unit.dimension == Dimension.MASS

    def test_parse_psi(self, ureg: UnitRegistry) -> None:
        """Parse psi (pressure)."""
        unit = ureg.parse("psi")
        assert unit.dimension == Dimension.PRESSURE


class TestParserNormalization:
    """Test input normalization."""

    def test_normalize_whitespace(self, ureg: UnitRegistry) -> None:
        """Extra whitespace is ignored."""
        u1 = ureg.parse("kg  m  /  s^2")
        u2 = ureg.parse("kg m / s^2")
        assert u1.dimension == u2.dimension

    def test_empty_string_fails(self, ureg: UnitRegistry) -> None:
        """Empty string raises error."""
        with pytest.raises(ParseError):
            ureg.parse("")

    def test_whitespace_only_fails(self, ureg: UnitRegistry) -> None:
        """Whitespace-only string raises error."""
        with pytest.raises(ParseError):
            ureg.parse("   ")


class TestParserValidation:
    """Test the validate method."""

    def test_validate_valid(self, ureg: UnitRegistry) -> None:
        """Valid unit string returns True."""
        assert ureg.validate("m/s")
        assert ureg.validate("kg m / s^2")
        assert ureg.validate("Pa")

    def test_validate_invalid(self, ureg: UnitRegistry) -> None:
        """Invalid unit string returns False."""
        assert not ureg.validate("not_a_unit")
        assert not ureg.validate("")
