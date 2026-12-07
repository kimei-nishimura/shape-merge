import argparse
from pathlib import Path

from .core import combine


def main():
    parser = argparse.ArgumentParser(
        description="Combine head parameters into a body appearance XML file."
    )
    parser.add_argument("head", type=Path)
    parser.add_argument("body", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("Combined.xml"))
    args = parser.parse_args()

    combine(args.head, args.body, args.output)
    print(f"Created {args.output}")


if __name__ == "__main__":
    main()