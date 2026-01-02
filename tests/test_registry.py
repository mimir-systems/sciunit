"""Tests for the UnitRegistry."""

from decimal import Decimal

import pytest

from sciunit import UnitRegistry
from sciunit.core.dimension import Dimension
from sciunit.core.unit import Unit
from sciunit.registry.registry import UnknownUnitError


class TestRegistryBasic:
    """Basic registry functionality."""

    def test_create_registry(self) -> None:
        """Create a new registry."""
        ureg = UnitRegistry()
        assert ureg is not None

    def test_registry_loads_units(self, ureg: UnitRegistry) -> None:
        """Registry loads default units."""
        # Should have basic SI units
        assert "m" in ureg
        assert "kg" in ureg
        assert "s" in ureg
        assert "K" in ureg

    def test_registry_loads_prefixed(self, ureg: UnitRegistry) -> None:
        """Registry can resolve prefixed units."""
        assert "km" in ureg
        assert "mm" in ureg
        assert "MPa" in ureg

    def test_registry_loads_imperial(self, ureg: UnitRegistry) -> None:
        """Registry loads imperial units."""
        assert "ft" in ureg
        assert "lb" in ureg
        assert "psi" in ureg

    def test_registry_loads_derived(self, ureg: UnitRegistry) -> None:
        """Registry loads derived units."""
        assert "N" in ureg
        assert "Pa" in ureg
        assert "J" in ureg
        assert "W" in ureg


class TestRegistryResolve:
    """Test unit resolution."""

    def test_resolve_simple(self, ureg: UnitRegistry) -> None:
        """Resolve simple unit."""
        unit = ureg.resolve_unit("m")
        assert unit.symbol == "m"

    def test_resolve_prefixed(self, ureg: UnitRegistry) -> None:
        """Resolve prefixed unit."""
        km = ureg.resolve_unit("km")
        assert km.symbol == "km"
        assert km.factor == Decimal("1000")

    def test_resolve_unknown_raises(self, ureg: UnitRegistry) -> None:
        """Unknown unit raises error."""
        with pytest.raises(UnknownUnitError):
            ureg.resolve_unit("not_a_unit")

    def test_resolve_imperial_without_prefix(self, ureg: UnitRegistry) -> None:
        """Imperial units don't get prefixes."""
        # "klb" should fail - no kilo-pounds
        with pytest.raises(UnknownUnitError):
            ureg.resolve_unit("klb")


class TestRegistryEquivalence:
    """Test equivalence checking."""

    def test_same_unit_equivalent(self, ureg: UnitRegistry) -> None:
        """Same unit is equivalent to itself."""
        assert ureg.is_equivalent("m", "m")

    def test_same_dimension_equivalent(self, ureg: UnitRegistry) -> None:
        """Same dimension units are equivalent."""
        assert ureg.is_equivalent("m", "ft")
        assert ureg.is_equivalent("kg", "lb")

    def test_different_dimension_not_equivalent(self, ureg: UnitRegistry) -> None:
        """Different dimension units not equivalent."""
        assert not ureg.is_equivalent("m", "s")
        assert not ureg.is_equivalent("kg", "m")

    def test_newton_equivalent_base(self, ureg: UnitRegistry) -> None:
        """Newton is equivalent to kg m / s^2."""
        assert ureg.is_equivalent("N", "kg m / s^2")

    def test_pascal_equivalent_base(self, ureg: UnitRegistry) -> None:
        """Pascal is equivalent to N / m^2."""
        assert ureg.is_equivalent("Pa", "N/m^2")
        assert ureg.is_equivalent("Pa", "kg/m/s^2")

    def test_joule_equivalent_base(self, ureg: UnitRegistry) -> None:
        """Joule is equivalent to N m."""
        assert ureg.is_equivalent("J", "N m")
        assert ureg.is_equivalent("J", "kg m^2 / s^2")

    def test_watt_equivalent_base(self, ureg: UnitRegistry) -> None:
        """Watt is equivalent to J / s."""
        assert ureg.is_equivalent("W", "J/s")
        assert ureg.is_equivalent("W", "kg m^2 / s^3")

    def test_joule_per_second_equivalent_watt(self, ureg: UnitRegistry) -> None:
        """J/s is equivalent to W."""
        assert ureg.is_equivalent("J/s", "W")

    def test_density_equivalence(self, ureg: UnitRegistry) -> None:
        """Different density units are equivalent."""
        assert ureg.is_equivalent("kg/m^3", "g/cm^3")
        assert ureg.is_equivalent("kg/m^3", "lb/ft^3")


class TestRegistryIdentical:
    """Test identical checking (same dimension AND factor)."""

    def test_same_unit_identical(self, ureg: UnitRegistry) -> None:
        """Same unit is identical to itself."""
        assert ureg.is_identical("m", "m")

    def test_different_scale_not_identical(self, ureg: UnitRegistry) -> None:
        """Same dimension, different scale not identical."""
        assert not ureg.is_identical("m", "km")
        assert not ureg.is_identical("kPa", "Pa")

    def test_meter_foot_not_identical(self, ureg: UnitRegistry) -> None:
        """m and ft are equivalent but not identical."""
        assert ureg.is_equivalent("m", "ft")
        assert not ureg.is_identical("m", "ft")


class TestRegistryGetDimension:
    """Test getting dimension of units."""

    def test_get_dimension_simple(self, ureg: UnitRegistry) -> None:
        """Get dimension of simple unit."""
        dim = ureg.get_dimension("m")
        assert dim == Dimension.LENGTH

    def test_get_dimension_string(self, ureg: UnitRegistry) -> None:
        """Get dimension from string expression."""
        dim = ureg.get_dimension("kg m / s^2")
        assert dim == Dimension.FORCE

    def test_get_dimension_complex(self, ureg: UnitRegistry) -> None:
        """Get dimension of complex expression."""
        # W / m / K = thermal conductivity = [L M T^-3 Theta^-1]
        dim = ureg.get_dimension("W / m / K")
        assert dim == Dimension(L=1, M=1, T=-3, Theta=-1)


class TestRegistryCustomUnits:
    """Test registering custom units."""

    def test_register_custom_unit(self, ureg: UnitRegistry) -> None:
        """Register a custom unit."""
        custom = Unit(
            name="custom",
            symbol="cst",
            dimension=Dimension(L=1),
            factor=Decimal("12.345"),
        )
        ureg.register_unit(custom)

        assert "cst" in ureg
        resolved = ureg.resolve_unit("cst")
        assert resolved.factor == Decimal("12.345")

    def test_custom_unit_in_expressions(self, ureg: UnitRegistry) -> None:
        """Custom units work in expressions."""
        custom = Unit(
            name="custom",
            symbol="cst",
            dimension=Dimension(L=1),
            factor=Decimal("1"),
        )
        ureg.register_unit(custom)

        result = ureg.parse("cst/s")
        assert result.dimension == Dimension.VELOCITY


class TestRegistryListing:
    """Test listing units and prefixes."""

    def test_list_units(self, ureg: UnitRegistry) -> None:
        """List all units."""
        units = ureg.list_units()
        assert len(units) > 0
        symbols = [u.symbol for u in units]
        assert "m" in symbols
        assert "g" in symbols  # gram is the base; kg is kilo+gram (prefixed)

    def test_list_prefixes(self, ureg: UnitRegistry) -> None:
        """List all prefixes."""
        prefixes = ureg.list_prefixes()
        assert len(prefixes) > 0
        symbols = [p.symbol for p in prefixes]
        assert "k" in symbols
        assert "M" in symbols
        assert "m" in symbols  # milli
