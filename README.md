# AI Engineer Demo Task

Production-oriented AI engineering pipeline for the GraphOne / FrontierAtlas AI Engineer demo.

## Overview

This project collects real research-paper data from ArXiv and enriches available paper records with verified GitHub repository information.

The pipeline produces structured JSONL data and a CSV export suitable for further analysis or Google Sheets.

## Goals

- Async crawling with bounded concurrency
- Real-source provenance on every record
- ArXiv research-paper ingestion
- GitHub repository and star enrichment
- 24-hour freshness filtering for jobs/news
- LLM fallback orchestration with 413/429 handling
- Deterministic entity resolution
- JSONL/CSV-ready outputs for Google Sheets
- Automated testing with pytest

## Project Structure

```text
ai_engineer_demo/
│
├── data/
│   ├── research_papers.jsonl
│   └── research_papers.csv
│
├── src/
│   ├── crawler/
│   │   ├── arxiv.py
│   │   ├── export.py
│   │   ├── freshness.py
│   │   ├── github.py
│   │   ├── http.py
│   │   ├── paperswithcode.py
│   │   ├── paper_matcher.py
│   │   └── research_pipeline.py
│   │
│   ├── entity_resolver/
│   │   └── resolver.py
│   │
│   ├── llm/
│   │   └── orchestrator.py
│   │
│   └── models/
│       └── schemas.py
│
├── tests/
│   ├── test_entity_resolver.py
│   ├── test_export.py
│   ├── test_freshness.py
│   ├── test_github.py
│   ├── test_orchestrator.py
│   ├── test_paperswithcode.py
│   └── test_paper_matcher.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## Setup

Python 3.12 or newer is recommended.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

Create the environment file:

```powershell
copy .env.example .env
```

Do not commit API keys, passwords, or other secrets.

## Research Paper Pipeline

Run the complete research-paper collection pipeline:

```powershell
python -m src.crawler.research_pipeline
```

The pipeline collects up to 1,000 research papers and writes:

```text
data/research_papers.jsonl
```

The records contain research-paper information such as:

- Title
- Authors
- Paper URL
- Published date
- ArXiv ID
- GitHub repository URL when verified
- GitHub star count when available
- Papers with Code URL when available
- Collection timestamp

## CSV Export

Convert the JSONL output into CSV:

```powershell
python -m src.crawler.export
```

Output:

```text
data/research_papers.csv
```

The CSV is structured for analysis and can be imported into Google Sheets.

## Data Validation

The generated research dataset was validated with:

- 1,000 records
- 1,000 unique ArXiv IDs
- 0 empty titles
- 0 empty author fields
- GitHub repositories included when successfully verified
- GitHub star counts included when successfully retrieved

GitHub API rate limits can prevent enrichment for some repositories. When that occurs, the pipeline preserves the research-paper record rather than fabricating GitHub information.

## GitHub Enrichment

The pipeline identifies GitHub repository URLs associated with research papers and attempts to retrieve current repository information.

When GitHub API access is available, repository information includes:

- Repository URL
- Current star count

The implementation also handles GitHub API failures without discarding the underlying research-paper record.

## Papers with Code

The project includes Papers with Code integration for identifying research-paper and repository relationships.

Repository information is only retained when a valid relationship can be identified.

## Entity Resolution

The project contains deterministic organization-name normalization and resolution.

Normalization handles:

- Case differences
- Punctuation
- Common legal suffixes
- Unnecessary spacing

The resolver uses conservative matching and avoids guessing when an entity is ambiguous or unknown.

## Freshness Filtering

The crawler utilities include support for parsing published dates and determining whether records fall within a 24-hour freshness window.

This functionality is intended for time-sensitive job and news data.

## LLM Orchestration

The LLM orchestrator supports multiple providers through a common provider interface.

It includes handling for:

- Large prompts / HTTP 413 errors
- Rate limiting / HTTP 429 errors
- Retry attempts
- Exponential backoff
- Provider fallback

Large prompts are compacted before being sent to providers.

## Testing

Run the complete test suite:

```powershell
pytest
```

Current test result:

```text
13 passed
```

The tests cover:

- Entity resolution
- Freshness handling
- GitHub repository lookup
- LLM orchestration
- JSONL-to-CSV export
- Paper matching
- Papers with Code integration

## Output Files

The pipeline generates:

```text
data/research_papers.jsonl
data/research_papers.csv
```

These generated data files are excluded from Git through `.gitignore` so that large generated datasets do not need to be committed to the source repository.

## Security

The project follows basic secret-management practices:

- API keys are stored through environment variables.
- `.env` is excluded from Git.
- Virtual environments are excluded from Git.
- Python cache files are excluded from Git.
- Generated data files are excluded from Git.

No passwords or API keys are stored in the repository.

## Production Direction

The current implementation writes records to local JSONL and CSV files.

For production deployment, the local sink could be replaced with PostgreSQL or object storage.

A queue such as Kafka, SQS, or Redis Streams could be used to distribute crawling and enrichment work across stateless workers.

This would allow the crawler and enrichment components to scale horizontally without requiring changes to the core crawling logic.

## Project Status

The core AI Engineer demo pipeline has been implemented and tested successfully.

```text
Research collection       ✓
GitHub enrichment         ✓
Papers with Code          ✓
Entity resolution         ✓
Freshness utilities       ✓
LLM orchestration         ✓
JSONL output              ✓
CSV export                ✓
Automated tests            ✓
```