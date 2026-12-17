"""Assignment 1, Q1 — API data retrieval and storage.

I fetch a list of books (title, author, publication year) from a public
REST API, store it in a local SQLite database, and display the stored rows.

API choice (documented assumption): the problem statement does not name an
API, so I use the Open Library Search API — free, no key required:
    https://openlibrary.org/search.json?q=python&limit=20
If the network is unavailable, the script falls back to a small built-in
sample so the storage/display path still runs end to end. The fallback is
always announced on stdout; it never silently pretends to be live data.

Usage:
    python q1_books_api.py [--query python] [--limit 20] [--db books.db]
    python q1_books_api.py --offline        # force the sample fallback
"""

from __future__ import annotations

import argparse
import sqlite3
import sys
from dataclasses import dataclass

import requests

API_URL = "https://openlibrary.org/search.json"

SAMPLE_BOOKS = [
    {"title": "Learning Python", "author": "Mark Lutz", "year": 2013},
    {"title": "Fluent Python", "author": "Luciano Ramalho", "year": 2022},
    {"title": "Python Crash Course", "author": "Eric Matthes", "year": 2023},
    {"title": "Automate the Boring Stuff with Python", "author": "Al Sweigart", "year": 2019},
    {"title": "Effective Python", "author": "Brett Slatkin", "year": 2019},
]


@dataclass
class Book:
    title: str
    author: str
    year: int | None


def fetch_books(query: str, limit: int, timeout: float = 15.0) -> list[Book]:
    """Fetch books from Open Library and normalise them to Book rows."""
    response = requests.get(
        API_URL,
        params={"q": query, "limit": limit, "fields": "title,author_name,first_publish_year"},
        headers={"User-Agent": "accuknox-assignment/1.0 (kommamani012@gmail.com)"},
        timeout=timeout,
    )
    response.raise_for_status()
    books: list[Book] = []
    for doc in response.json().get("docs", []):
        title = (doc.get("title") or "").strip()
        if not title:
            continue
        authors = doc.get("author_name") or ["Unknown"]
        year = doc.get("first_publish_year")
        books.append(Book(title=title, author=", ".join(authors), year=int(year) if year else None))
    return books


def store_books(books: list[Book], db_path: str) -> int:
    """Create the books table if needed and upsert rows. Returns row count."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                publication_year INTEGER,
                UNIQUE(title, author)
            )
            """
        )
        conn.executemany(
            "INSERT INTO books (title, author, publication_year) VALUES (?, ?, ?) "
            "ON CONFLICT(title, author) DO UPDATE SET publication_year = excluded.publication_year",
            [(b.title, b.author, b.year) for b in books],
        )
        conn.commit()
        return conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]


def display_books(db_path: str) -> None:
    """Print every stored book as an aligned table."""
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT title, author, publication_year FROM books ORDER BY publication_year, title"
        ).fetchall()
    if not rows:
        print("(no books stored)")
        return
    title_w = max(len(r[0]) for r in rows)
    author_w = max(len(r[1]) for r in rows)
    print(f"{'TITLE':<{title_w}}  {'AUTHOR':<{author_w}}  YEAR")
    print("-" * (title_w + author_w + 8))
    for title, author, year in rows:
        print(f"{title:<{title_w}}  {author:<{author_w}}  {year if year else '—'}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", default="python", help="search term for the books API")
    parser.add_argument("--limit", type=int, default=20, help="max books to fetch")
    parser.add_argument("--db", default="books.db", help="SQLite database path")
    parser.add_argument("--offline", action="store_true", help="use the built-in sample instead of the API")
    args = parser.parse_args(argv)

    if args.offline:
        books = [Book(**b) for b in SAMPLE_BOOKS]
        print("Offline mode: using the built-in sample list.")
    else:
        try:
            books = fetch_books(args.query, args.limit)
            print(f"Fetched {len(books)} books from Open Library (query={args.query!r}).")
        except requests.RequestException as exc:
            print(f"API fetch failed ({exc}); falling back to the built-in sample.", file=sys.stderr)
            books = [Book(**b) for b in SAMPLE_BOOKS]

    total = store_books(books, args.db)
    print(f"Stored in {args.db} — {total} book(s) in the database:\n")
    display_books(args.db)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
