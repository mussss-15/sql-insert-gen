#!/usr/bin/env python3
"""Convert CSV rows into escaped SQL INSERT statements."""

import argparse
import csv
import sys
from pathlib import Path


def sql_literal(val: str | None) -> str:
    if val is None or val == "":
        return "NULL"
    try:
        int(val)
        return val
    except ValueError:
        pass
    try:
        float(val)
        return val
    except ValueError:
        pass
    escaped = val.replace("'", "''")
    return f"'{escaped}'"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate SQL INSERT statements from a CSV file."
    )
    parser.add_argument("table", help="Target SQL table name.")
    parser.add_argument("file", nargs="?", default="-", help="CSV file path (default: stdin).")
    parser.add_argument("-d", "--delimiter", default=",", help="CSV delimiter (default: ',').")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    stream = sys.stdin if args.file == "-" else Path(args.file).open(newline="", encoding="utf-8")
    try:
        reader = csv.DictReader(stream, delimiter=args.delimiter)
        if not reader.fieldnames:
            print("Error: CSV input has no header row.", file=sys.stderr)
            return 1
        cols = ", ".join(reader.fieldnames)
        for row in reader:
            vals = ", ".join(sql_literal(row.get(c)) for c in reader.fieldnames)
            print(f"INSERT INTO {args.table} ({cols}) VALUES ({vals});")
    finally:
        if stream is not sys.stdin:
            stream.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
