import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from src.crawler.arxiv import (
    fetch_papers,
    enrich_with_github,
)


async def collect_research_papers(limit=1000):
    """
    Collect real research papers from ArXiv and enrich
    them with GitHub repository information.

    GitHub repositories are only retained when they can
    be verified successfully.
    """

    papers = await fetch_papers(
        query="cat:cs.AI",
        limit=limit,
    )

    papers = await enrich_with_github(
        papers
    )

    for paper in papers:
        paper.setdefault(
            "paperswithcode_url",
            None,
        )

    return papers


def save_records(records):
    """Save research-paper records as JSONL."""

    output_file = Path(
        "data/research_papers.jsonl"
    )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    collected_at = datetime.now(
        timezone.utc
    ).isoformat()

    with output_file.open(
        "w",
        encoding="utf-8",
    ) as file:

        for record in records:

            record["collectedAt"] = (
                collected_at
            )

            file.write(
                json.dumps(
                    record,
                    ensure_ascii=False,
                )
                + "\n"
            )

    return output_file


async def main():

    print(
        "Collecting research papers..."
    )

    records = await collect_research_papers(
        limit=1000
    )

    output_file = save_records(
        records
    )

    github_count = sum(
        1
        for record in records
        if record.get("github_url")
    )

    print(
        f"Saved {len(records)} "
        f"research papers."
    )

    print(
        f"Found {github_count} papers "
        f"with verified GitHub repositories."
    )

    print(
        f"Output: {output_file}"
    )


if __name__ == "__main__":
    asyncio.run(main())