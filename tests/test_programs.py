"""Local command-line checks; no AWS account or Ansible installation required."""

from pathlib import Path
import subprocess
import sys
import unittest

PROGRAMS = Path(__file__).resolve().parents[1] / "ansible" / "files"


class ProgramTests(unittest.TestCase):
    def run_program(self, filename, input_text, expected, return_code=0):
        result = subprocess.run(
            [sys.executable, str(PROGRAMS / filename)],
            input=input_text,
            text=True,
            capture_output=True,
            timeout=5,
            check=False,
        )
        self.assertEqual(result.returncode, return_code, result.stdout + result.stderr)
        self.assertIn(expected, result.stdout + result.stderr)

    def test_welcome(self):
        self.run_program("hello.py", "", "Hello from my automated workspace!")

    def test_arithmetic(self):
        for text, expected in [
            ("2\n3\n+\n", "Result: 5"),
            ("2\n3\n-\n", "Result: -1"),
            ("2.5\n4\n*\n", "Result: 10"),
            ("7\n2\n/\n", "Result: 3.5"),
        ]:
            with self.subTest(input=text):
                self.run_program("calculator.py", text, expected)

    def test_calculator_errors(self):
        for text, expected in [
            ("2\n0\n/\n", "Cannot divide by zero."),
            ("two\n3\n+\n", "Enter valid numbers."),
            ("2\n3\n%\n", "Choose +, -, *, or /."),
            ("nan\n3\n+\n", "Enter finite numbers only."),
            ("1e308\n1e308\n*\n", "Result is too large"),
            ("2\n", "Input ended"),
        ]:
            with self.subTest(input=text):
                self.run_program("calculator.py", text, expected, 1)

    def test_even_odd(self):
        for number, label in [(4, "even"), (7, "odd"), (0, "even"), (-3, "odd")]:
            with self.subTest(number=number):
                self.run_program("even_odd.py", f"{number}\n", f"{number} is {label}.")

    def test_invalid_integer(self):
        for text in ["hello\n", "2.5\n"]:
            with self.subTest(input=text):
                self.run_program("even_odd.py", text, "Enter a valid integer.", 1)
        self.run_program("even_odd.py", "", "No integer was provided.", 1)


if __name__ == "__main__":
    unittest.main()

