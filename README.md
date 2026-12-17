# AccuKnox AI Security Engineer Trainee — My Assignment

**K. Sasikumar Yadav** · kommamani012@gmail.com · Bengaluru, India
B.Tech CSE graduate (July 2026), Vellore Institute of Technology

This repository is my response to the AccuKnox AI Security Engineer Trainee
problem statement. Everything here runs; the outputs below are from real runs,
and the test suite passes.

## Assignment 1 — Code

| # | Task | My solution | Run it |
|---|---|---|---|
| 1 | Fetch books from a REST API → SQLite → display | [`assignment1/q1_books_api.py`](assignment1/q1_books_api.py) | `python assignment1/q1_books_api.py` |
| 2 | Fetch students' scores from an API → average → bar chart | [`assignment1/q2_scores_chart.py`](assignment1/q2_scores_chart.py) | `python assignment1/q2_scores_chart.py` |
| 3 | Import a users CSV into SQLite | [`assignment1/q3_csv_import.py`](assignment1/q3_csv_import.py) | `python assignment1/q3_csv_import.py` |
| 4 | Most complex Python code I have written | see below | — |
| 5 | Most complex database code I have written | see below | — |

**Assumptions I documented** (the statement invites assumptions):
Q1 names no API, so I use the free, keyless Open Library Search API, with an
announced sample fallback if the network is down. Q2 names no API or dataset,
so I host the scores JSON in this repo and fetch it over HTTPS from GitHub's
raw endpoint — a real HTTP JSON GET; `--url` accepts any endpoint with the
same shape. Q3's sample CSV deliberately contains a duplicate email, a broken
email and a missing name so the validation/dedupe report is visible.

**Q4 — most complex Python code:**
[RAG-App](https://github.com/KmSasikumar/RAG-App) — my retrieval-augmented
PDF assistant: document ingestion and chunking, embeddings, Qdrant vector
search with page-level citations, and an LLM answer step, deployed as a
public Hugging Face Space. It is the Python codebase where the most moving
parts (parsing, vectors, prompting, serving) had to work together correctly.

**Q5 — most complex database code:**
[SmartAgriculture](https://github.com/KmSasikumar/SmartAgriculture/tree/main/farming)
— a Django application I rebuilt and hardened in production: relational
models across farmers, crops, soil and finance, a migration history that
includes a data-seeding migration for a permanent demo account, and the
collectstatic/STATIC_ROOT shadowing bug I diagnosed and fixed on the live
deployment. The Prisma schema in my
[Lead Management Platform](https://github.com/KmSasikumar/Digital-Heros-Lead-Management-Platform-/blob/main/prisma/schema.prisma)
is a close second.

### Verified output (real runs)

Q2, fetched live from the API endpoint:

```
Fetched 10 student scores from https://raw.githubusercontent.com/KmSasikumar/accuknox-ai-security-trainee-assignment/main/assignment1/sample_scores.json
Students : 10
Average  : 78.70
Median   : 79.5
Highest  : Meera (95)
Lowest   : Rohan (58)
Bar chart saved to scores_chart.png
```

![Students' test scores bar chart](assignment1/scores_chart.png)

Q3 import report (note the duplicate/invalid handling):

```
line 11: invalid email 'not-an-email' — skipped
line 12: empty name — skipped
Read 11 data rows from assignment1/users.csv
Inserted 8 new user(s) into users.db; 1 duplicate(s) ignored; 2 invalid row(s) skipped.
```

Tests: `python -m unittest discover -s assignment1/tests -v` — **7 tests, all passing**
(API normalisation with a mocked response, upsert idempotency, average/extremes,
chart creation, CSV validation + dedupe, schema rejection).

Dependencies: `requests`, `matplotlib` (see `requirements.txt`). SQLite is stdlib.

## Assignment 2 — Written answers

[`assignment2/answers.md`](assignment2/answers.md) — my honest self-rating across
LLM/ML/DL/AI, the architectural components of an LLM chatbot (with the security
boundaries I would enforce), and vector databases explained with my choice
(Qdrant) justified against a concrete multi-tenant problem.

## Assignment 3 — A project I am proud of

**Interview Prep Sprint** — live at
https://kommamani012--interview-prep-sprint-shipmas-web.us-east.modal.run ·
code at https://github.com/KmSasikumar/interview-prep-sprint-shipmas

Why it was hard, in three lines:
I generate rapid-fire interview questions live on an open model through Nebius
Token Factory, with real model/latency/throughput shown on every run. The hard
part was shipping it keyless-safe: the API key had to reach a serverless host
without ever touching the repo, chat or logs, so I routed deployment through
GitHub Actions secrets into a Modal secret. Then real peer testers found the
gaps (cold-start silence, empty-input abuse, always-visible hints) and I fixed
every one before submitting.
