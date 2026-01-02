# sciunit

A Python library for scientific unit parsing, validation, and conversion.

## Features

- **Unit Parsing**: Parse strings like `"g/cm^3"`, `"kg m / s^2"`, `"kPa*m/K"`
- **Operator Support**: `*`, `/`, `^`, spaces (implicit multiplication), negative exponents
- **SI Prefixes**: Automatic handling of kilo, mega, milli, etc. (SI units only)
- **Compound Units**: Support for Newton, Pascal, Joule, Watt, etc.
- **Dimensional Analysis**: Track dimensions for unit equivalence checking
- **Extensible**: Add custom units via YAML configuration

## Installation

```bash
pip install sciunit
```

## Quick Start

```python
from sciunit import UnitRegistry

# Create a registry (loads default units)
ureg = UnitRegistry()

# Parse a unit string
unit = ureg.parse("kg m / s^2")
print(unit.symbol)      # "kg m / s^2"
print(unit.dimension)   # [L M T^-2]

# Check dimensional equivalence
ureg.is_equivalent("J/s", "W")           # True - both are power
ureg.is_equivalent("N", "kg m / s^2")    # True - Newton definition
ureg.is_equivalent("Pa", "N/m^2")        # True - Pascal definition

# SI prefixes work automatically
ureg.parse("km")    # kilometer
ureg.parse("MPa")   # megapascal
ureg.parse("ns")    # nanosecond

# But not for imperial units
ureg.parse("klb")   # Error - no "kilopound"
```

## Supported Units

### SI Base Units
- Length: meter (m)
- Mass: kilogram (kg), gram (g)
- Time: second (s)
- Temperature: kelvin (K), celsius (degC)
- Electric current: ampere (A)
- Amount of substance: mole (mol)
- Luminous intensity: candela (cd)

### Derived Units
- Force: newton (N) = kg m / s^2
- Pressure: pascal (Pa) = N / m^2
- Energy: joule (J) = N m
- Power: watt (W) = J / s
- Voltage: volt (V) = W / A
- And more...

### Imperial Units
- Length: inch (in), foot (ft), yard (yd), mile (mi)
- Mass: pound (lb), ounce (oz), slug
- Force: pound-force (lbf)
- Pressure: psi
- Temperature: fahrenheit (degF), rankine (degR)

## Requirements

- Python 3.12+

## License

MIT
