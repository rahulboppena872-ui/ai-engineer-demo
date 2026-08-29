# AI Engineer Demo Task

Production-oriented starter for the GraphOne / FrontierAtlas AI Engineer demo.

## Goals
- Async crawling with bounded concurrency
- Real-source provenance on every record
- ArXiv research-paper ingestion
- GitHub repository/star enrichment
- 24-hour freshness filtering for jobs/news
- LLM fallback orchestration with 413/429 handling
- Deterministic entity resolution
- JSONL/CSV-ready outputs for Google Sheets

## Setup

Python 3.12 recommended.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Do not commit API keys.

## First smoke test

```powershell
python -m src.crawler.arxiv --limit 20
```

The first implementation intentionally uses public, traceable sources. Do not fabricate records to satisfy row counts.

## Environment variables
See `.env.example`.

## Production direction
The local pipeline writes records to files first. For production, replace the local sink with PostgreSQL/object storage and a queue such as Kafka/SQS/Redis Streams. Workers remain stateless so horizontal scaling does not require crawler-code changes.
