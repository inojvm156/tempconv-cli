'''Command line interface for temperature conversion.'''

from __future__ import annotations

import argparse
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from .core import (
    ConversionError,
    convert,
    format_temperature,
    normalize_unit,
    parse_temperature,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='tempconv',
        description='Convert temperatures between Celsius, Fahrenheit, and Kelvin.',
    )
    parser.add_argument('value', help='temperature with unit, for example 21C or 300K')
    parser.add_argument('--to', required=True, help='target unit: C, F, or K')
    parser.add_argument('--history', type=Path, help='optional SQLite database for conversion history')
    return parser


def record_history(path: Path, source: str, target: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    created = datetime.now(timezone.utc).isoformat(timespec='seconds')
    with sqlite3.connect(path) as connection:
        connection.execute(
            '''
            CREATE TABLE IF NOT EXISTS conversions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                source TEXT NOT NULL,
                target TEXT NOT NULL
            )
            '''
        )
        connection.execute(
            'INSERT INTO conversions (created_at, source, target) VALUES (?, ?, ?)',
            (created, source, target),
        )


def run(args: argparse.Namespace) -> int:
    try:
        temperature = parse_temperature(args.value)
        target_unit = normalize_unit(args.to)
        converted = convert(temperature.value, temperature.unit, target_unit)
        result = format_temperature(converted, target_unit)
    except ConversionError as exc:
        print(f'tempconv: {exc}', file=sys.stderr)
        return 2

    print(result)
    if args.history is not None:
        source = format_temperature(temperature.value, temperature.unit)
        try:
            record_history(args.history, source, result)
        except (OSError, sqlite3.Error) as exc:
            print(f'tempconv: could not write history: {exc}', file=sys.stderr)
            return 1
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return run(args)


if __name__ == '__main__':
    raise SystemExit(main())
