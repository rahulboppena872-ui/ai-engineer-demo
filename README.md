# Research paper and GitHub repository pipeline

A Python data engineering project for the GraphOne / FrontierAtlas AI Engineer demo. The pipeline collects papers from arXiv, looks for associated GitHub repositories and exports the results for analysis.

[Pipeline](src/crawler/research_pipeline.py) · [Paper matching](src/crawler/paper_matcher.py) · [CSV export](src/crawler/export.py) · [Tests](tests)

## What the pipeline produces

Each paper record includes a title, authors, arXiv ID, source URL, publication date and collection timestamp. Repository URLs and star counts are added when available. A missing star count means the lookup did not return a value, which is different from a repository having zero stars.

| Generated file | Purpose |
| --- | --- |
| `data/research_papers.jsonl` | One structured record per line for further processing |
| `data/research_papers.csv` | Tabular export for spreadsheet analysis |

## Run locally

Use Python 3.12 or newer. From the repository root, create a virtual environment with `python -m venv .venv`. Activate it using `.venv\Scripts\Activate.ps1` in Windows PowerShell or `source .venv/bin/activate` on macOS and Linux.

```bash
python -m pip install -r requirements.txt
```

Copy [the environment template](.env.example) to `.env` and configure any services you plan to use. Keep credentials out of commits. The collection step needs network access and requests up to 1,000 papers. Run the export after collection finishes.

```bash
python -m src.crawler.research_pipeline
python -m src.crawler.export
```

## Check the results

Run `python -m pytest` from the repository root. The [test suite](tests) covers paper matching, repository lookups, CSV export, entity resolution, freshness checks, Papers with Code integration and provider fallback.

For a new collection, compare the row count with the number of distinct arXiv IDs. Check for missing titles and authors, then sample the paper-to-repository matches. API availability and rate limits can affect coverage.

## Other components

- [Entity resolution](src/entity_resolver/resolver.py) normalizes organization names and handles ambiguous matches.
- [Freshness checks](src/crawler/freshness.py) evaluate publication dates against a time window.
- [LLM orchestration](src/llm/orchestrator.py) handles retries, rate limits and fallback between providers.
- [Data schemas](src/models/schemas.py) describe the structured records used by the project.

These utilities have separate tests and can be reviewed independently of the collection pipeline.
