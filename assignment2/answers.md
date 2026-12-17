# Assignment 2 — My Answers

**K. Sasikumar Yadav** · AI Security Engineer Trainee

## 1. Where I rate myself (LLM, Deep Learning, AI, ML)

Scale: **A** = I can code independently · **B** = I can code under supervision ·
**C** = I have little or no understanding.

| Area | My rating | Why I say so |
|---|---|---|
| LLM application development | **A** | I have independently built and shipped LLM applications: a RAG PDF assistant with page-level citations (Qdrant + an OpenRouter-hosted model), a multilingual QA engine, and a live interview-prep app generating questions on an open model served through Nebius Token Factory, with real latency/throughput telemetry. Prompt design, retrieval pipelines, streaming, rate-limiting and cost control are things I do on my own. |
| Machine Learning | **B** | I can build and evaluate classical ML pipelines (data cleaning, train/test discipline, metrics, simple models with scikit-learn) and I understand where they beat an LLM — but I would want review on feature engineering choices for a production model. |
| Deep Learning | **B− / C+** | I understand the architecture level well — embeddings, attention, transformers, fine-tuning vs. RAG trade-offs — and I can use pre-trained models and APIs confidently. I have not trained a large network from scratch, so I will not claim A here. |
| AI (overall) | **B+** | Strongest where AI meets software engineering: turning models into reliable, secure, observable products. That intersection is exactly why I applied for an AI *security* role. |

I would rather rate myself honestly than inflate: the A above is backed by
public code and live deployments linked in this repository.

## 2. Key architectural components of an LLM-based chatbot

My high-level approach, component by component:

```
User ──► Frontend (chat UI, streaming tokens)
            │
            ▼
        API gateway / backend service
        (auth, rate limits, request validation, logging)
            │
            ├──► Conversation manager
            │    (session history, context-window budgeting,
            │     summarisation of old turns)
            │
            ├──► Retrieval layer (RAG)
            │    documents ─► chunking ─► embedding model ─► vector DB
            │    query ─► embed ─► similarity search ─► top-k chunks
            │    (+ metadata filters for access control)
            │
            ├──► Prompt builder
            │    system prompt + retrieved context + history + user turn
            │    (delimiters so retrieved/user text cannot override system rules)
            │
            ├──► LLM inference
            │    hosted API or self-hosted open model; temperature,
            │    max tokens, stop sequences; streaming response
            │
            ├──► Tools / function calling (optional)
            │    search, calculators, internal APIs — allow-listed,
            │    schema-validated, executed server-side only
            │
            └──► Safety & observability
                 input/output filtering, PII redaction, prompt-injection
                 checks, latency/token/cost metrics, feedback capture
```

Key design decisions I would defend in a review:

- **Retrieval before generation.** Grounding answers in retrieved documents
  (RAG) reduces hallucination and lets me cite sources. The embedding model
  used at index time must match the one used at query time.
- **Context is a budget.** History, retrieved chunks and the answer share one
  context window; I trim/summarise oldest turns first and cap chunk count.
- **Security boundaries.** User input and retrieved text are *data*, never
  instructions — I separate them with delimiters, validate tool calls against
  schemas, enforce per-user rate limits, and filter metadata by the caller's
  permissions so one tenant can never retrieve another's documents. This is
  the part most chatbot tutorials skip, and it is where AI security lives.
- **Observability from day one.** Log model, latency, tokens and cost per
  request (my Shipmas app shows this live in its UI badge); without it you
  cannot debug quality or control spend.
- **Graceful failure.** Timeouts, retries with backoff, a fallback model, and
  an honest error message instead of a hung spinner.

## 3. Vector databases — what they are, and which one I would choose

**What they are.** A vector database stores *embeddings* — dense numeric
vectors (often 384–3072 dimensions) produced by an embedding model from text,
images or audio — and answers nearest-neighbour queries: "given this query
vector, return the k stored vectors closest to it" under a distance metric
such as cosine similarity or dot product. Exact search over millions of
vectors is too slow, so these systems use approximate nearest-neighbour (ANN)
indexes — most commonly HNSW graphs or IVF clustering — trading a tiny amount
of recall for orders-of-magnitude speed. Around that core they add metadata
payloads and filtering (e.g. "only documents from 2026, only this tenant"),
persistence, replication and hybrid search (vector + keyword/BM25).

**My hypothetical problem.** A security-operations knowledge assistant for a
CNAPP-style product: ~200k documents (runbooks, CVE write-ups, cloud
misconfiguration guides, past incident notes), multi-tenant, updated daily,
answers must cite sources, and — critically — a tenant must never retrieve
another tenant's private incident notes.

**My choice: Qdrant.** Reasons:

1. **I have shipped with it.** My RAG PDF assistant uses Qdrant with
   page-level citations; I know its API, payload model and failure modes
   first-hand rather than from a comparison blog.
2. **Payload filtering is first-class.** Tenant ID, document type and date
   filters are applied *during* ANN search, which is exactly the access-control
   boundary my hypothetical problem needs — post-filtering after retrieval
   leaks both results and result counts.
3. **Operational fit.** Single Rust binary, Docker-friendly, runs embedded
   locally for development and as a clustered service in production; open
   source, so no per-vector pricing surprise at 200k+ documents.
4. **Hybrid search.** Dense vectors plus sparse/BM25-style retrieval helps with
   exact identifiers (CVE IDs, error codes) that pure semantic search misses.

Where I would choose differently: if the data already lived in PostgreSQL and
scale stayed under ~1M vectors, **pgvector** avoids a second datastore; for a
fully managed, zero-ops team, **Pinecone** is reasonable. For my stated
problem — multi-tenant, filter-heavy, self-hostable — Qdrant is the honest pick.
