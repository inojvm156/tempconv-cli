'''Core temperature conversion logic.'''

from __future__ import annotations

import re
from dataclasses import dataclass

ABSOLUTE_ZERO_C = -273.15
_UNIT_ALIASES = {
    'c': 'C',
    'celsius': 'C',
    'f': 'F',
    'fahrenheit': 'F',
    'k': 'K',
    'kelvin': 'K',
}
_TEMPERATURE_RE = re.compile(
    r'^\s*(?P<value>[+-]?(?:\d+(?:\.\d*)?|\.\d+))\s*(?P<unit>[a-zA-Z]+)\s*$'
)


class ConversionError(ValueError):
    '''Raised when a temperature or unit cannot be converted.'''


@dataclass(frozen=True)
class Temperature:
    value: float
    unit: str

    def to(self, unit: str) -> 'Temperature':
        target = normalize_unit(unit)
        return Temperature(convert(self.value, self.unit, target), target)


def normalize_unit(unit: str) -> str:
    key = unit.strip().lower()
    try:
        return _UNIT_ALIASES[key]
    except KeyError as exc:
        raise ConversionError(f'unknown unit: {unit!r}') from exc


def parse_temperature(text: str) -> Temperature:
    match = _TEMPERATURE_RE.match(text)
    if not match:
        raise ConversionError('expected a value and unit, for example 21C or 300K')
    value = float(match.group('value'))
    unit = normalize_unit(match.group('unit'))
    validate_absolute_zero(value, unit)
    return Temperature(value, unit)


def validate_absolute_zero(value: float, unit: str) -> None:
    celsius = _to_celsius(value, normalize_unit(unit))
    if celsius < ABSOLUTE_ZERO_C - 1e-9:
        raise ConversionError('temperature is below absolute zero')


def convert(value: float, from_unit: str, to_unit: str) -> float:
    source = normalize_unit(from_unit)
    target = normalize_unit(to_unit)
    validate_absolute_zero(value, source)
    celsius = _to_celsius(value, source)
    return _from_celsius(celsius, target)


def _to_celsius(value: float, unit: str) -> float:
    if unit == 'C':
        return value
    if unit == 'F':
        return (value - 32.0) * 5.0 / 9.0
    return value - 273.15


def _from_celsius(value: float, unit: str) -> float:
    if unit == 'C':
        return value
    if unit == 'F':
        return value * 9.0 / 5.0 + 32.0
    return value + 273.15


def format_temperature(value: float, unit: str) -> str:
    normalized = normalize_unit(unit)
    rounded = round(value, 2)
    if rounded == 0:
        rounded = 0.0
    return f'{rounded:.2f} {normalized}'
