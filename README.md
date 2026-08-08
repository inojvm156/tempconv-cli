# tempconv-cli

A small command line converter for Celsius, Fahrenheit, and Kelvin. Inputs use a compact value and unit, and the optional history flag stores results in a SQLite database.

## Usage

```sh
python -m tempconv.cli 21C --to F
```

```text
69.80 F
```

Use `--history conversions.db` to append each conversion to the `conversions` table. Run the test suite with:

```sh
python -m unittest discover -s tests
```
