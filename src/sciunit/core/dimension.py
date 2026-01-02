"""
Physical dimensions based on SI base quantities.

Dimensions represent the fundamental nature of physical quantities,
independent of the specific unit used. For example, meters, feet,
and inches all have the dimension of Length [L].

The seven SI base dimensions are:
- L: Length
- M: Mass
- T: Time
- I: Electric current
- Theta: Thermodynamic temperature
- N: Amount of substance
- J: Luminous intensity
"""

from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class Dimension:
    """
    Immutable representation of physical dimensions.

    Uses exponents for the 7 SI base dimensions. Dimensionless quantities
    have all exponents equal to zero.

    Attributes:
        L: Length exponent
        M: Mass exponent
        T: Time exponent
        I: Electric current exponent
        Theta: Thermodynamic temperature exponent
        N: Amount of substance exponent
        J: Luminous intensity exponent

    Examples:
        >>> velocity = Dimension(L=1, T=-1)  # m/s
        >>> acceleration = Dimension(L=1, T=-2)  # m/s^2
        >>> force = Dimension(L=1, M=1, T=-2)  # kg*m/s^2 = Newton
    """

    L: int = 0  # Length
    M: int = 0  # Mass
    T: int = 0  # Time
    I: int = 0  # Electric current  # noqa: E741
    Theta: int = 0  # Thermodynamic temperature
    N: int = 0  # Amount of substance
    J: int = 0  # Luminous intensity

    ## Common dimensions as class constants (initialized after class definition)
    DIMENSIONLESS: ClassVar["Dimension"]
    LENGTH: ClassVar["Dimension"]
    MASS: ClassVar["Dimension"]
    TIME: ClassVar["Dimension"]
    CURRENT: ClassVar["Dimension"]
    TEMPERATURE: ClassVar["Dimension"]
    AMOUNT: ClassVar["Dimension"]
    LUMINOSITY: ClassVar["Dimension"]

    ## Common derived dimensions
    VELOCITY: ClassVar["Dimension"]
    ACCELERATION: ClassVar["Dimension"]
    DENSITY: ClassVar["Dimension"]

    # Derived dimensions with SI units
    FORCE: ClassVar["Dimension"]  # N
    ENERGY: ClassVar["Dimension"]  # J
    POWER: ClassVar["Dimension"]  # W
    PRESSURE: ClassVar["Dimension"]  # Pa
    FREQUENCY: ClassVar["Dimension"]  # Hz
    VOLTAGE: ClassVar["Dimension"]  # V
    CHARGE: ClassVar["Dimension"]  # C
    ELECTRICAL_RESISTANCE: ClassVar["Dimension"]  # Ω
    ELECTRICAL_CONDUCTANCE: ClassVar["Dimension"]  # S
    CAPACITANCE: ClassVar["Dimension"]  # F
    INDUCTANCE: ClassVar["Dimension"]  # H
    MAGNETIC_FLUX_DENSITY: ClassVar["Dimension"]  # T
    MAGNETIC_FLUX: ClassVar["Dimension"]  # Wb

    def __mul__(self, other: "Dimension") -> "Dimension":
        """
        Multiply dimensions (add exponents).

        When units are multiplied, their dimensions are multiplied.
        For example: [M] * [L] * [T^-2] = [M L T^-2] (Force)
        """
        return Dimension(
            L=self.L + other.L,
            M=self.M + other.M,
            T=self.T + other.T,
            I=self.I + other.I,
            Theta=self.Theta + other.Theta,
            N=self.N + other.N,
            J=self.J + other.J,
        )

    def __truediv__(self, other: "Dimension") -> "Dimension":
        """
        Divide dimensions (subtract exponents).

        When units are divided, their dimensions are divided.
        For example: [L] / [T] = [L T^-1] (Velocity)
        """
        return Dimension(
            L=self.L - other.L,
            M=self.M - other.M,
            T=self.T - other.T,
            I=self.I - other.I,
            Theta=self.Theta - other.Theta,
            N=self.N - other.N,
            J=self.J - other.J,
        )

    def __pow__(self, exp: int) -> "Dimension":
        """
        Raise dimension to a power.

        For example: [L]^2 = [L^2] (Area)
        """
        return Dimension(
            L=self.L * exp,
            M=self.M * exp,
            T=self.T * exp,
            I=self.I * exp,
            Theta=self.Theta * exp,
            N=self.N * exp,
            J=self.J * exp,
        )

    def __invert__(self) -> "Dimension":
        """
        Invert dimension (negate all exponents).

        Equivalent to raising to power -1.
        """
        return self**-1

    def is_dimensionless(self) -> bool:
        """Check if this dimension is dimensionless (all exponents are zero)."""
        return (
            self.L == 0
            and self.M == 0
            and self.T == 0
            and self.I == 0
            and self.Theta == 0
            and self.N == 0
            and self.J == 0
        )

    def is_compatible(self, other: "Dimension") -> bool:
        """
        Check if dimensions are compatible for conversion.

        Compatible dimensions are equal dimensions - values can be converted
        between units of the same dimension.
        """
        return self == other

    def to_string(self) -> str:
        """
        Generate human-readable dimension string.

        Returns a string like "[L M T^-2]" for force dimensions.
        """
        parts: list[str] = []
        dim_names = [
            ("L", self.L),
            ("M", self.M),
            ("T", self.T),
            ("I", self.I),
            ("Theta", self.Theta),
            ("N", self.N),
            ("J", self.J),
        ]

        for name, exp in dim_names:
            if exp == 1:
                parts.append(name)
            elif exp != 0:
                parts.append(f"{name}^{exp}")

        return f"[{' '.join(parts)}]" if parts else "[dimensionless]"

    def __str__(self) -> str:
        """String representation."""
        return self.to_string()

    def __repr__(self) -> str:
        """Detailed representation."""
        non_zero = []
        for name in ("L", "M", "T", "I", "Theta", "N", "J"):
            val = getattr(self, name)
            if val != 0:
                non_zero.append(f"{name}={val}")
        if non_zero:
            return f"Dimension({', '.join(non_zero)})"
        return "Dimension()"

    @classmethod
    def from_dict(cls, d: dict[str, int]) -> "Dimension":
        """
        Create a Dimension from a dictionary.

        Args:
            d: Dictionary mapping dimension names to exponents.
               Valid keys: L, M, T, I, Theta, N, J

        Returns:
            Dimension instance
        """
        return cls(
            L=d.get("L", 0),
            M=d.get("M", 0),
            T=d.get("T", 0),
            I=d.get("I", 0),
            Theta=d.get("Theta", 0),
            N=d.get("N", 0),
            J=d.get("J", 0),
        )

    def to_dict(self) -> dict[str, int]:
        """
        Convert to dictionary with non-zero exponents only.

        Returns:
            Dictionary mapping dimension names to non-zero exponents.
        """
        result: dict[str, int] = {}
        for name in ("L", "M", "T", "I", "Theta", "N", "J"):
            val = getattr(self, name)
            if val != 0:
                result[name] = val
        return result


# Initialize class constants after class definition
Dimension.DIMENSIONLESS = Dimension()
Dimension.LENGTH = Dimension(L=1)
Dimension.MASS = Dimension(M=1)
Dimension.TIME = Dimension(T=1)
Dimension.CURRENT = Dimension(I=1)
Dimension.TEMPERATURE = Dimension(Theta=1)
Dimension.AMOUNT = Dimension(N=1)
Dimension.LUMINOSITY = Dimension(J=1)

# Derived dimensions
Dimension.VELOCITY = Dimension(L=1, T=-1)
Dimension.ACCELERATION = Dimension(L=1, T=-2)
Dimension.FORCE = Dimension(L=1, M=1, T=-2)
Dimension.ENERGY = Dimension(L=2, M=1, T=-2)
Dimension.POWER = Dimension(L=2, M=1, T=-3)
Dimension.PRESSURE = Dimension(L=-1, M=1, T=-2)
Dimension.DENSITY = Dimension(L=-3, M=1)
Dimension.FREQUENCY = Dimension(T=-1)
Dimension.VOLTAGE = Dimension(L=2, M=1, T=-3, I=-1)
Dimension.CHARGE = Dimension(T=1, I=1)
Dimension.ELECTRICAL_RESISTANCE = Dimension(L=2, M=1, T=-3, I=-2)
Dimension.ELECTRICAL_CONDUCTANCE = Dimension(L=-2, M=-1, T=3, I=2)
Dimension.CAPACITANCE = Dimension(L=-2, M=-1, T=4, I=2)
Dimension.INDUCTANCE = Dimension(L=2, M=1, T=-2, I=-2)
Dimension.MAGNETIC_FLUX_DENSITY = Dimension(M=1, T=-2, I=-1)
Dimension.MAGNETIC_FLUX = Dimension(L=2, M=1, T=-2, I=-1)
