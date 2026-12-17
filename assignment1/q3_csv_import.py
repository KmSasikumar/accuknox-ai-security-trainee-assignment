"""Assignment 1, Q3 — CSV data import to a database.

I read a CSV file of user information (name, email) and insert it into a
SQLite database, with the checks I would want in production:
  - header validation (name and email columns must exist),
  - per-row validation (non-empty name, plausible email shape),
  - de-duplication on email (re-running the import is idempotent),
  - a clear report of inserted / skipped / invalid rows with reasons.

Usage:
    python q3_csv_import.py [users.csv] [--db users.db]
"""

from __future__ import annotations

import argparse
import csv
import re
import sqlite3
import sys
from pathlib import Path

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def read_users(csv_path: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Return (valid (name, email) rows, human-readable problems)."""
    valid: list[tuple[str, str]] = []
    problems: list[str] = []
    with open(csv_path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = {f.strip().lower() for f in (reader.fieldnames or [])}
        if not {"name", "email"} <= fields:
            raise ValueError(f"CSV must have name and email columns; found {sorted(fields)}")
        for line_no, row in enumerate(reader, start=2):
            name = (row.get("name") or "").strip()
            email = (row.get("email") or "").strip().lower()
            if not name:
                problems.append(f"line {line_no}: empty name — skipped")
            elif not EMAIL_RE.match(email):
                problems.append(f"line {line_no}: invalid email {email!r} — skipped")
            else:
                valid.append((name, email))
    return valid, problems


def import_users(rows: list[tuple[str, str]], db_path: str) -> tuple[int, int]:
    """Insert rows, ignoring duplicate emails. Returns (inserted, duplicates)."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
            """
        )
        before = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        conn.executemany("INSERT OR IGNORE INTO users (name, email) VALUES (?, ?)", rows)
        conn.commit()
        after = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    inserted = after - before
    return inserted, len(rows) - inserted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default=str(Path(__file__).with_name("users.csv")))
    parser.add_argument("--db", default="users.db", help="SQLite database path")
    args = parser.parse_args(argv)

    try:
        rows, problems = read_users(args.csv)
    except (OSError, ValueError) as exc:
        print(f"Could not read {args.csv}: {exc}", file=sys.stderr)
        return 1

    for problem in problems:
        print(problem)
    inserted, duplicates = import_users(rows, args.db)
    print(f"Read {len(rows) + len(problems)} data rows from {args.csv}")
    print(f"Inserted {inserted} new user(s) into {args.db}; "
          f"{duplicates} duplicate(s) ignored; {len(problems)} invalid row(s) skipped.")

    with sqlite3.connect(args.db) as conn:
        stored = conn.execute("SELECT name, email FROM users ORDER BY name").fetchall()
    print(f"\nUsers now in {args.db} ({len(stored)}):")
    for name, email in stored:
        print(f"  {name:<24} {email}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
