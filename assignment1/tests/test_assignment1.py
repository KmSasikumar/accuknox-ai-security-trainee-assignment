"""Tests for Assignment 1 — run with: python -m unittest discover -s tests -v"""

import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import q1_books_api as q1
import q2_scores_chart as q2
import q3_csv_import as q3


class TestQ1Books(unittest.TestCase):
    def test_fetch_normalises_api_response(self):
        payload = {"docs": [
            {"title": "Fluent Python", "author_name": ["Luciano Ramalho"], "first_publish_year": 2015},
            {"title": "", "author_name": ["Nobody"]},  # dropped: no title
            {"title": "Anonymous Work"},               # author/year defaulted
        ]}
        with patch.object(q1.requests, "get", return_value=Mock(json=lambda: payload,
                                                               raise_for_status=lambda: None)):
            books = q1.fetch_books("python", 10)
        self.assertEqual(len(books), 2)
        self.assertEqual(books[0], q1.Book("Fluent Python", "Luciano Ramalho", 2015))
        self.assertEqual(books[1].author, "Unknown")
        self.assertIsNone(books[1].year)

    def test_store_upserts_without_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "books.db")
            books = [q1.Book("A", "X", 2000), q1.Book("B", "Y", 2001)]
            self.assertEqual(q1.store_books(books, db), 2)
            self.assertEqual(q1.store_books(books, db), 2)  # idempotent re-run


class TestQ2Scores(unittest.TestCase):
    def test_average_and_extremes(self):
        rows = q2.validate([{"student": "A", "score": 80},
                            {"student": "B", "score": 100},
                            {"student": "C", "score": 60}])
        stats = q2.summarise(rows)
        self.assertAlmostEqual(stats["average"], 80.0)
        self.assertEqual(stats["highest"]["student"], "B")
        self.assertEqual(stats["lowest"]["student"], "C")

    def test_validate_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            q2.validate([{"student": "A", "score": 140}])

    def test_chart_file_is_created(self):
        rows = q2.validate([{"student": "A", "score": 80}, {"student": "B", "score": 60}])
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "chart.png")
            q2.draw_chart(rows, 70.0, out)
            self.assertGreater(Path(out).stat().st_size, 0)


class TestQ3CsvImport(unittest.TestCase):
    def test_import_validates_and_dedupes(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "users.csv"
            csv_path.write_text(
                "name,email\n"
                "Asha,asha@example.com\n"
                "Asha Again,asha@example.com\n"
                "Broken,not-an-email\n"
                ",noname@example.com\n"
            )
            rows, problems = q3.read_users(str(csv_path))
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(problems), 2)

            db = str(Path(tmp) / "users.db")
            inserted, duplicates = q3.import_users(rows, db)
            self.assertEqual((inserted, duplicates), (1, 1))
            inserted, duplicates = q3.import_users(rows, db)  # idempotent
            self.assertEqual((inserted, duplicates), (0, 2))
            with sqlite3.connect(db) as conn:
                self.assertEqual(conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 1)

    def test_missing_columns_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "bad.csv"
            csv_path.write_text("name,phone\nAsha,123\n")
            with self.assertRaises(ValueError):
                q3.read_users(str(csv_path))


if __name__ == "__main__":
    unittest.main()
