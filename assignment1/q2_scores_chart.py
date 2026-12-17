"""Assignment 1, Q2 — Data processing and visualization.

I fetch a dataset of students' test scores from an API, calculate the
average score, and create a bar chart visualising every student's score
with the class average marked.

API choice (documented assumption): the problem statement does not name an
API or dataset, so I host the sample dataset as JSON in this repository and
fetch it over HTTPS from GitHub's raw content endpoint — a real HTTP GET
returning JSON, exactly like a scores service would:
    https://raw.githubusercontent.com/KmSasikumar/accuknox-ai-security-trainee-assignment/main/assignment1/sample_scores.json
Pass --url to point at any other endpoint with the same shape:
    [{"student": "Asha", "score": 88}, ...]
If the fetch fails, the script reads the local sample_scores.json next to
itself and says so on stdout.

Usage:
    python q2_scores_chart.py [--url URL] [--out scores_chart.png]
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from pathlib import Path

import requests

DEFAULT_URL = (
    "https://raw.githubusercontent.com/KmSasikumar/"
    "accuknox-ai-security-trainee-assignment/main/assignment1/sample_scores.json"
)
LOCAL_SAMPLE = Path(__file__).with_name("sample_scores.json")


def fetch_scores(url: str, timeout: float = 15.0) -> list[dict]:
    """Fetch and validate the scores dataset from an HTTP JSON endpoint."""
    response = requests.get(url, timeout=timeout)
    response.raise_for_status()
    return validate(response.json())


def validate(data: object) -> list[dict]:
    if not isinstance(data, list) or not data:
        raise ValueError("dataset must be a non-empty JSON list")
    rows = []
    for item in data:
        name = str(item["student"]).strip()
        score = float(item["score"])
        if not name or not 0 <= score <= 100:
            raise ValueError(f"invalid record: {item!r}")
        rows.append({"student": name, "score": score})
    return rows


def summarise(rows: list[dict]) -> dict:
    scores = [r["score"] for r in rows]
    return {
        "count": len(scores),
        "average": statistics.fmean(scores),
        "median": statistics.median(scores),
        "highest": max(rows, key=lambda r: r["score"]),
        "lowest": min(rows, key=lambda r: r["score"]),
    }


def draw_chart(rows: list[dict], average: float, out_path: str) -> None:
    """Bar chart of every score, average as a dashed line. Saved as PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    names = [r["student"] for r in rows]
    scores = [r["score"] for r in rows]
    colours = ["#2e7d5b" if s >= average else "#c0392b" for s in scores]

    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.bar(names, scores, color=colours, edgecolor="white")
    ax.axhline(average, color="#1a5276", linestyle="--", linewidth=1.6,
               label=f"Class average = {average:.1f}")
    for bar, score in zip(bars, scores):
        ax.text(bar.get_x() + bar.get_width() / 2, score + 1.5, f"{score:.0f}",
                ha="center", va="bottom", fontsize=9)
    ax.set_title("Students' Test Scores", fontsize=14, fontweight="bold")
    ax.set_xlabel("Student")
    ax.set_ylabel("Score (out of 100)")
    ax.set_ylim(0, 112)
    ax.grid(axis="y", alpha=0.25)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default=DEFAULT_URL, help="scores API endpoint")
    parser.add_argument("--out", default="scores_chart.png", help="chart PNG path")
    args = parser.parse_args(argv)

    try:
        rows = fetch_scores(args.url)
        print(f"Fetched {len(rows)} student scores from {args.url}")
    except (requests.RequestException, ValueError, KeyError) as exc:
        print(f"API fetch failed ({exc}); reading local {LOCAL_SAMPLE.name}.", file=sys.stderr)
        rows = validate(json.loads(LOCAL_SAMPLE.read_text()))

    stats = summarise(rows)
    print(f"Students : {stats['count']}")
    print(f"Average  : {stats['average']:.2f}")
    print(f"Median   : {stats['median']:.1f}")
    print(f"Highest  : {stats['highest']['student']} ({stats['highest']['score']:.0f})")
    print(f"Lowest   : {stats['lowest']['student']} ({stats['lowest']['score']:.0f})")

    draw_chart(rows, stats["average"], args.out)
    print(f"Bar chart saved to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
