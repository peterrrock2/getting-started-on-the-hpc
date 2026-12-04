import argparse
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Print two named command-line arguments.")
    parser.add_argument("--arg1", required=True)
    parser.add_argument("--arg2", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    print(f"Python Argument 1: {args.arg1}")
    print(f"Python Argument 2: {args.arg2}")

    print("ERROR: This is a simulated error.", file=sys.stderr)


if __name__ == "__main__":
    main()
