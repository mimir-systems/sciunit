"""Tests for Unit, PrefixedUnit, and CompositeUnit classes."""

from decimal import Decimal

import pytest

from sciunit.core.dimension import Dimension
from sciunit.core.prefix import KILO, MILLI
from sciunit.core.unit import CompositeUnit, PrefixedUnit, Unit


class TestUnit:
    """Tests for the Unit class."""

    def test_basic_unit(self) -> None:
        """Create a basic unit."""
        meter = Unit(
            name="meter",
            symbol="m",
            dimension=Dimension(L=1),
        )
        assert meter.name == "meter"
        assert meter.symbol == "m"
        assert meter.dimension == Dimension.LENGTH
        assert meter.factor == Decimal("1")
        assert meter.is_si is True

    def test_unit_with_factor(self) -> None:
        """Unit with non-unity factor."""
        foot = Unit(
            name="foot",
            symbol="ft",
            dimension=Dimension(L=1),
            factor=Decimal("0.3048"),
            is_si=False,
        )
        assert foot.factor == Decimal("0.3048")
        assert foot.is_si is False

    def test_unit_with_offset(self) -> None:
        """Unit with offset (like Celsius)."""
        celsius = Unit(
            name="celsius",
            symbol="degC",
            dimension=Dimension(Theta=1),
            factor=Decimal("1"),
            offset=Decimal("273.15"),
            is_si=False,
        )
        assert celsius.offset == Decimal("273.15")

    def test_unit_immutable(self) -> None:
        """Units are immutable."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        with pytest.raises(AttributeError):
            m.name = "foo"  # type: ignore[misc]

    def test_unit_with_prefix(self) -> None:
        """Apply SI prefix to unit."""
        meter = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        km = meter.with_prefix(KILO)
        assert isinstance(km, PrefixedUnit)
        assert km.symbol == "km"
        assert km.factor == Decimal("1000")

    def test_non_si_unit_rejects_prefix(self) -> None:
        """Non-SI units reject prefixes."""
        foot = Unit(
            name="foot",
            symbol="ft",
            dimension=Dimension(L=1),
            factor=Decimal("0.3048"),
            is_si=False,
        )
        with pytest.raises(ValueError, match="non-SI"):
            foot.with_prefix(KILO)

    def test_unit_multiplication(self) -> None:
        """Multiply two units."""
        kg = Unit(name="kilogram", symbol="kg", dimension=Dimension(M=1))
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        result = kg * m
        assert isinstance(result, CompositeUnit)
        assert result.dimension == Dimension(L=1, M=1)

    def test_unit_division(self) -> None:
        """Divide two units."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))
        velocity = m / s
        assert isinstance(velocity, CompositeUnit)
        assert velocity.dimension == Dimension.VELOCITY

    def test_unit_power(self) -> None:
        """Raise unit to power."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        area = m**2
        assert isinstance(area, CompositeUnit)
        assert area.dimension == Dimension(L=2)


class TestPrefixedUnit:
    """Tests for the PrefixedUnit class."""

    def test_prefixed_unit_properties(self) -> None:
        """PrefixedUnit has correct properties."""
        meter = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        km = PrefixedUnit(base_unit=meter, prefix=KILO)

        assert km.symbol == "km"
        assert km.name == "kilometer"
        assert km.dimension == Dimension.LENGTH
        assert km.factor == Decimal("1000")

    def test_milli_prefix(self) -> None:
        """Milli prefix works correctly."""
        gram = Unit(
            name="gram",
            symbol="g",
            dimension=Dimension(M=1),
            factor=Decimal("0.001"),
        )
        mg = PrefixedUnit(base_unit=gram, prefix=MILLI)

        assert mg.symbol == "mg"
        assert mg.factor == Decimal("0.000001")  # 0.001 * 0.001

    def test_prefixed_unit_multiplication(self) -> None:
        """Prefixed units can be multiplied."""
        meter = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        km = meter.with_prefix(KILO)
        second = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        result = km / second
        assert isinstance(result, CompositeUnit)
        assert result.dimension == Dimension.VELOCITY


class TestCompositeUnit:
    """Tests for the CompositeUnit class."""

    def test_simple_composite(self) -> None:
        """Create simple composite from list."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        velocity = CompositeUnit(((m, 1), (s, -1)))
        assert velocity.dimension == Dimension.VELOCITY

    def test_composite_normalization(self) -> None:
        """Composite units are normalized."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))

        # m * m should become m^2
        area = CompositeUnit(((m, 1), (m, 1)))
        assert len(area.components) == 1
        assert area.components[0] == (m, 2)

    def test_composite_zero_removal(self) -> None:
        """Zero exponents are removed."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        # m * s / s should just be m
        result = CompositeUnit(((m, 1), (s, 1), (s, -1)))
        assert len(result.components) == 1
        assert result.dimension == Dimension.LENGTH

    def test_composite_symbol_simple(self) -> None:
        """Symbol for simple composite."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        velocity = CompositeUnit(((m, 1), (s, -1)))
        assert velocity.symbol == "m / s"

    def test_composite_symbol_with_exponents(self) -> None:
        """Symbol includes exponents."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        accel = CompositeUnit(((m, 1), (s, -2)))
        assert "s^2" in accel.symbol or "s^-2" in accel.symbol

    def test_composite_factor(self) -> None:
        """Factor is product of component factors."""
        km = Unit(
            name="kilometer",
            symbol="km",
            dimension=Dimension(L=1),
            factor=Decimal("1000"),
        )
        hr = Unit(
            name="hour",
            symbol="h",
            dimension=Dimension(T=1),
            factor=Decimal("3600"),
        )

        # km/h should have factor 1000/3600
        speed = CompositeUnit(((km, 1), (hr, -1)))
        expected = Decimal("1000") / Decimal("3600")
        assert speed.factor == expected

    def test_composite_multiplication(self) -> None:
        """Multiply composite units."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))
        kg = Unit(name="kilogram", symbol="kg", dimension=Dimension(M=1))

        velocity = CompositeUnit(((m, 1), (s, -1)))
        momentum = velocity * kg

        assert isinstance(momentum, CompositeUnit)
        # M * L / T
        assert momentum.dimension == Dimension(L=1, M=1, T=-1)

    def test_composite_division(self) -> None:
        """Divide composite units."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        velocity = CompositeUnit(((m, 1), (s, -1)))
        accel = velocity / s

        assert accel.dimension == Dimension.ACCELERATION

    def test_composite_power(self) -> None:
        """Raise composite to power."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))

        velocity = CompositeUnit(((m, 1), (s, -1)))
        squared = velocity**2

        assert squared.dimension == Dimension(L=2, T=-2)

    def test_composite_is_equivalent(self) -> None:
        """Check equivalence between composites."""
        m = Unit(name="meter", symbol="m", dimension=Dimension(L=1))
        s = Unit(name="second", symbol="s", dimension=Dimension(T=1))
        ft = Unit(
            name="foot",
            symbol="ft",
            dimension=Dimension(L=1),
            factor=Decimal("0.3048"),
            is_si=False,
        )

        mps = CompositeUnit(((m, 1), (s, -1)))
        fps = CompositeUnit(((ft, 1), (s, -1)))

        # Same dimension, different factors
        assert mps.is_equivalent(fps)
