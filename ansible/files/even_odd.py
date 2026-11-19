"""Classify an integer as even or odd."""

import sys


def main():
    try:
        number = int(input("Enter an integer: "))
    except ValueError:
        print("Error: Enter a valid integer.", file=sys.stderr)
        return 1
    except EOFError:
        print("Error: No integer was provided.", file=sys.stderr)
        return 1
    label = "even" if number % 2 == 0 else "odd"
    print(f"{number} is {label}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

