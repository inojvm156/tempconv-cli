import unittest

from tempconv.core import (
    ConversionError,
    Temperature,
    convert,
    format_temperature,
    parse_temperature,
)


class ParseTemperatureTest(unittest.TestCase):
    def test_compact_celsius(self):
        temperature = parse_temperature('21C')
        self.assertEqual(temperature, Temperature(21.0, 'C'))

    def test_spaced_alias(self):
        temperature = parse_temperature('300 kelvin')
        self.assertEqual(temperature.unit, 'K')
        self.assertEqual(temperature.value, 300.0)

    def test_unknown_unit(self):
        with self.assertRaises(ConversionError):
            parse_temperature('12X')

    def test_missing_unit(self):
        with self.assertRaises(ConversionError):
            parse_temperature('21')

    def test_below_absolute_zero(self):
        with self.assertRaises(ConversionError):
            parse_temperature('-300C')


class ConvertTest(unittest.TestCase):
    def test_freezing_point(self):
        self.assertAlmostEqual(convert(0, 'C', 'F'), 32.0)
        self.assertAlmostEqual(convert(32, 'F', 'C'), 0.0)

    def test_boiling_point(self):
        self.assertAlmostEqual(convert(100, 'C', 'F'), 212.0)

    def test_kelvin_round_trip(self):
        self.assertAlmostEqual(convert(273.15, 'K', 'C'), 0.0)
        self.assertAlmostEqual(convert(0, 'C', 'K'), 273.15)

    def test_temperature_to_method(self):
        self.assertEqual(Temperature(0, 'C').to('K'), Temperature(273.15, 'K'))

    def test_below_absolute_zero_rejected(self):
        with self.assertRaises(ConversionError):
            convert(-1, 'K', 'C')

    def test_format_temperature(self):
        self.assertEqual(format_temperature(21, 'c'), '21.00 C')
        self.assertEqual(format_temperature(-0.001, 'F'), '0.00 F')


if __name__ == '__main__':
    unittest.main()
