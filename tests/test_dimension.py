"""Tests for the Dimension class."""

import pytest

from sciunit.core.dimension import Dimension


class TestDimensionBasic:
    """Basic dimension creation and properties."""

    def test_dimensionless_default(self) -> None:
        """Default dimension is dimensionless."""
        d = Dimension()
        assert d.is_dimensionless()
        assert d == Dimension.DIMENSIONLESS

    def test_length_dimension(self) -> None:
        """Length dimension has L=1."""
        d = Dimension(L=1)
        assert d.L == 1
        assert d.M == 0
        assert not d.is_dimensionless()
        assert d == Dimension.LENGTH

    def test_mass_dimension(self) -> None:
        """Mass dimension has M=1."""
        d = Dimension(M=1)
        assert d.M == 1
        assert d == Dimension.MASS

    def test_from_dict(self) -> None:
        """Create dimension from dictionary."""
        d = Dimension.from_dict({"L": 1, "M": -1, "T": 2})
        assert d.L == 1
        assert d.M == -1
        assert d.T == 2

    def test_to_dict(self) -> None:
        """Convert dimension to dictionary (non-zero only)."""
        d = Dimension(L=2, T=-1)
        result = d.to_dict()
        assert result == {"L": 2, "T": -1}
        assert "M" not in result

    def test_immutable(self) -> None:
        """Dimensions are immutable."""
        d = Dimension(L=1)
        with pytest.raises(AttributeError):
            d.L = 2  # type: ignore[misc]


class TestDimensionArithmetic:
    """Dimension arithmetic operations."""

    def test_multiplication(self) -> None:
        """Multiplying dimensions adds exponents."""
        length = Dimension(L=1)
        time = Dimension(T=1)
        result = length * time
        assert result == Dimension(L=1, T=1)

    def test_division(self) -> None:
        """Dividing dimensions subtracts exponents."""
        length = Dimension(L=1)
        time = Dimension(T=1)
        velocity = length / time
        assert velocity == Dimension(L=1, T=-1)
        assert velocity == Dimension.VELOCITY

    def test_power(self) -> None:
        """Raising dimension to power multiplies exponents."""
        length = Dimension(L=1)
        area = length**2
        assert area == Dimension(L=2)

    def test_negative_power(self) -> None:
        """Negative powers work correctly."""
        time = Dimension(T=1)
        frequency = time**-1
        assert frequency == Dimension(T=-1)
        assert frequency == Dimension.FREQUENCY

    def test_inversion(self) -> None:
        """Inversion negates all exponents."""
        d = Dimension(L=1, T=-2)
        inv = ~d
        assert inv == Dimension(L=-1, T=2)

    def test_force_from_components(self) -> None:
        """Force = Mass * Length / Time^2."""
        mass = Dimension(M=1)
        length = Dimension(L=1)
        time = Dimension(T=1)
        force = mass * length / (time**2)
        assert force == Dimension(L=1, M=1, T=-2)
        assert force == Dimension.FORCE


class TestDimensionEquality:
    """Dimension equality and compatibility."""

    def test_equal_dimensions(self) -> None:
        """Equal dimensions are equal."""
        d1 = Dimension(L=1, T=-1)
        d2 = Dimension(L=1, T=-1)
        assert d1 == d2
        assert d1.is_compatible(d2)

    def test_different_dimensions(self) -> None:
        """Different dimensions are not equal."""
        length = Dimension(L=1)
        mass = Dimension(M=1)
        assert length != mass
        assert not length.is_compatible(mass)

    def test_hashable(self) -> None:
        """Dimensions can be used as dict keys."""
        dims = {Dimension(L=1): "length", Dimension(M=1): "mass"}
        assert dims[Dimension(L=1)] == "length"


class TestDimensionString:
    """Dimension string representations."""

    def test_dimensionless_string(self) -> None:
        """Dimensionless has special string."""
        d = Dimension()
        assert d.to_string() == "[dimensionless]"

    def test_simple_string(self) -> None:
        """Simple dimension string."""
        d = Dimension(L=1)
        assert d.to_string() == "[L]"

    def test_complex_string(self) -> None:
        """Complex dimension string."""
        d = Dimension(L=1, M=1, T=-2)
        s = d.to_string()
        assert "L" in s
        assert "M" in s
        assert "T^-2" in s


class TestCommonDimensions:
    """Test pre-defined dimension constants."""

    def test_velocity(self) -> None:
        """Velocity is L/T."""
        assert Dimension(L=1, T=-1) == Dimension.VELOCITY

    def test_acceleration(self) -> None:
        """Acceleration is L/T^2."""
        assert Dimension(L=1, T=-2) == Dimension.ACCELERATION

    def test_force(self) -> None:
        """Force is M*L/T^2."""
        assert Dimension(L=1, M=1, T=-2) == Dimension.FORCE

    def test_energy(self) -> None:
        """Energy is M*L^2/T^2."""
        assert Dimension(L=2, M=1, T=-2) == Dimension.ENERGY

    def test_power(self) -> None:
        """Power is M*L^2/T^3."""
        assert Dimension(L=2, M=1, T=-3) == Dimension.POWER

    def test_pressure(self) -> None:
        """Pressure is M/(L*T^2)."""
        assert Dimension(L=-1, M=1, T=-2) == Dimension.PRESSURE

    def test_density(self) -> None:
        """Density is M/L^3."""
        assert Dimension(L=-3, M=1) == Dimension.DENSITY
