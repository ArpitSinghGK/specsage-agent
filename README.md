# SpecSage — Product Knowledge Agent & Digest Automation

SpecSage is a website chat agent that answers visitor questions with accurate, sourced product
specifications pulled straight from your own product knowledge base — nothing else. Alongside it,
a lightweight automation layer watches that same knowledge base for new or updated entries, drafts
a short daily digest, and pushes it to your team or customers by email (or Slack) without anyone
lifting a finger. It's built as a reusable foundation for any company — electronics, industrial
equipment, SaaS API docs — whose product catalog changes often enough that "ask a human" and
"read the changelog" don't scale.

![Architecture](assets/architecture.svg)

> 📽️ A matching animated GIF is in `assets/architecture.gif`.

## Overview

Visitors land on your site with narrow, factual questions — "what's the flow rate on the X1?",
"does this sensor support LoRaWAN?" — and today those questions either go unanswered or eat up
support time. SpecSage's chat widget answers them instantly, using retrieval-augmented generation
(RAG) over your structured catalog so every answer is grounded in real specs, not a hallucination
and not a sales pitch. The agent's system prompt is deliberately narrow: disseminate facts, redirect
anything else (billing, returns, general support) elsewhere.

The second half of the brief — "keep people updated without manual effort" — is handled by a
separate automation loop. It diffs the knowledge base against its last-seen state, asks Claude to
draft a concise summary of what changed, and delivers it through whichever channel you've configured.
Both halves share the same ingestion and knowledge-base layer, so a new SKU or spec update is
immediately answerable by the chat agent *and* shows up in the next digest.

## Architecture Walkthrough

**Knowledge ingestion (top row):** the `Ingestion Loader` reads your structured product records,
the `Embedder` (a local sentence-transformers model) turns each record into a vector, and those
vectors land in the `Vector Store` — FAISS by default, Pinecone as a drop-in swap.

**Chat serving (middle row):** a website visitor opens the `Chat Widget`, which posts to the
FastAPI `/chat` endpoint. The `RAG Chat Agent` embeds the question, retrieves the top-matching
spec records from the vector store, and hands them to Claude Haiku as grounding context. Claude
answers strictly from that context; the widget renders the answer.

**Digest automation (bottom row):** the `Change Monitor` runs on a daily schedule, hashes every
record, and diffs against the last run. Anything new or changed goes to the `Digest Summarizer`
(Claude Sonnet), which drafts a short factual summary. The `Notifier` delivers it by email or Slack
to stakeholders and customers.

## Tech Stack

- **Language:** Python 3.11+
- **Orchestration:** LangChain (`langchain-anthropic`) for prompt assembly and the Claude calls
- **LLM:** Anthropic Claude — `claude-haiku-4-5` for low-latency chat answers, `claude-sonnet-5`
  for digest synthesis (both configurable via `.env`)
- **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`, run locally (Anthropic has no
  embeddings endpoint, so this keeps the only paid API key to Claude itself)
- **Vector store:** FAISS (local, zero-infra default) or Pinecone (managed, swap via config)
- **API:** FastAPI + Uvicorn
- **Automation:** APScheduler for the daily cron job; SMTP or Slack webhook for delivery
- **Widget:** framework-free vanilla JS, served as a static asset and embedded via `<script>`

## Project Structure

```
specsage-agent/
├── src/specsage/
│   ├── config.py                # env-driven settings (pydantic-settings)
│   ├── ingestion/
│   │   ├── loader.py            # reads structured product records
│   │   └── embedder.py          # sentence-transformers embedding connector
│   ├── store/
│   │   ├── vector_store.py      # VectorStore interface
│   │   ├── faiss_store.py       # default local connector
│   │   └── pinecone_store.py    # managed connector (stubbed, wired)
│   ├── agent/
│   │   ├── prompts.py           # strictly-factual system prompt
│   │   └── chat_agent.py        # retrieval + Claude Haiku RAG agent
│   ├── api/
│   │   ├── main.py              # FastAPI app, /chat + /health
│   │   └── schemas.py
│   ├── automation/
│   │   ├── monitor.py           # detects new/changed KB entries
│   │   ├── summarizer.py        # Claude Sonnet digest drafting
│   │   ├── notifier.py          # email / Slack delivery
│   │   └── scheduler.py         # daily cron orchestration
│   └── cli.py                   # `ingest` / `serve` / `digest` / `schedule`
├── widget/
│   ├── chat-widget.js           # embeddable widget
│   └── embed-snippet.html       # <script> snippet for your site
├── data/sample_products.json    # sample structured knowledge base
├── tests/                       # pytest unit tests
└── assets/architecture.*        # architecture diagram (spec, svg, gif)
```

## Getting Started

### Prerequisites

- Python 3.11+
- An Anthropic API key
- (Optional) a Pinecone project if you want the managed vector store instead of FAISS
- (Optional) SMTP credentials or a Slack incoming-webhook URL for the digest

### Install

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### Configure

```bash
cp .env.example .env
# then edit .env: at minimum set ANTHROPIC_API_KEY
```

### Ingest your knowledge base

Replace `data/sample_products.json` with your real structured export (or point
`KNOWLEDGE_BASE_PATH` at it), then build the vector index:

```bash
python -m specsage.cli ingest
```

### Run the chat API

```bash
python -m specsage.cli serve
# -> http://localhost:8000/chat  and  http://localhost:8000/widget/chat-widget.js
```

Embed the widget on your site using `widget/embed-snippet.html` as a template.

### Run the daily digest

One-off run:

```bash
python -m specsage.cli digest
```

Always-on scheduler (daily cron, configurable in `automation/scheduler.py`):

```bash
python -m specsage.cli schedule
```

## Testing

```bash
pytest -v
```

Covers the FAISS vector store round-trip, the chat agent's context-grounding behavior (including
the "no matching context" short-circuit), and the digest summarizer's LLM wiring — all against
stubbed embeddings/LLM calls, so tests run without live API credentials.

## Roadmap — What a Full Production Build Adds

This starter proves the architecture end-to-end; a production rollout typically adds:

- **Incremental re-embedding** — only re-embed records the change monitor flags as modified,
  instead of a full `ingest` pass
- **Conversation memory** — multi-turn chat context per visitor session (currently single-turn)
- **Auth & rate limiting** on the `/chat` endpoint for public deployment
- **Structured knowledge base connector** — swap the JSON loader for your live DB/CMS/PIM
- **Observability** — token/cost tracking per query, retrieval-quality evals, digest delivery logs
- **A/B-tested prompts** and a feedback loop (thumbs up/down) to keep answers tight over time

---

*Starter architecture by Arpit Singh — Senior AI & Data Engineer.*
