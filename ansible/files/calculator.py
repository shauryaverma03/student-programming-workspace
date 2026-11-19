"""Read two numbers and perform one basic arithmetic operation."""

import math
import sys


def calculate(first, second, operation):
    if not math.isfinite(first) or not math.isfinite(second):
        raise ValueError("Enter finite numbers only.")
    if operation == "+":
        result = first + second
    elif operation == "-":
        result = first - second
    elif operation == "*":
        result = first * second
    elif operation == "/":
        if second == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        result = first / second
    else:
        raise ValueError("Choose +, -, *, or /.")
    if not math.isfinite(result):
        raise ValueError("Result is too large; try smaller numbers.")
    return result


def main():
    try:
        try:
            first = float(input("First number: "))
            second = float(input("Second number: "))
        except ValueError:
            raise ValueError("Enter valid numbers.") from None
        operation = input("Operation (+, -, *, /): ").strip()
        print(f"Result: {calculate(first, second, operation):g}")
    except EOFError:
        print("Error: Input ended before all values were provided.", file=sys.stderr)
        return 1
    except (ValueError, ZeroDivisionError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

