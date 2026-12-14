import io
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from tempconv.cli import main


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            code = main(list(args))
        return code, stdout.getvalue(), stderr.getvalue()

    def test_convert_to_fahrenheit(self):
        code, stdout, stderr = self.run_cli('21C', '--to', 'F')
        self.assertEqual(code, 0)
        self.assertEqual(stdout, '69.80 F\n')
        self.assertEqual(stderr, '')

    def test_convert_alias_target(self):
        code, stdout, _ = self.run_cli('300K', '--to', 'celsius')
        self.assertEqual(code, 0)
        self.assertEqual(stdout, '26.85 C\n')

    def test_invalid_input_returns_two(self):
        code, stdout, stderr = self.run_cli('21', '--to', 'F')
        self.assertEqual(code, 2)
        self.assertEqual(stdout, '')
        self.assertIn('expected a value and unit', stderr)

    def test_history_records_rows(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'history.db'
            code, _, _ = self.run_cli('0C', '--to', 'F', '--history', str(database))
            self.assertEqual(code, 0)
            with sqlite3.connect(database) as connection:
                rows = connection.execute(
                    'SELECT source, target FROM conversions'
                ).fetchall()
        self.assertEqual(rows, [('0.00 C', '32.00 F')])

    def test_history_schema_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / 'history.db'
            code, _, _ = self.run_cli('0C', '--to', 'F', '--history', str(database))
            self.assertEqual(code, 0)
            with sqlite3.connect(database) as connection:
                columns = [row[1] for row in connection.execute('PRAGMA table_info(conversions)')]
        self.assertEqual(columns, ['id', 'created_at', 'source', 'target'])

    def test_history_failure_returns_one(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory)
            code, _, stderr = self.run_cli('0C', '--to', 'F', '--history', str(database))
        self.assertEqual(code, 1)
        self.assertIn('could not write history', stderr)


if __name__ == '__main__':
    unittest.main()
