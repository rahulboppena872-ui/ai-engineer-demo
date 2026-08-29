import argparse
import asyncio
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
import xml.etree.ElementTree as ET

import aiohttp

from src.crawler.http import AsyncHttpClient
from src.crawler.github import GitHubClient


ARXIV_API = "https://export.arxiv.org/api/query"

NS = {
    "a": "http://www.w3.org/2005/Atom"
}

GITHUB_PATTERN = re.compile(
    r"https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
)


def find_github_url(text):
    """Find a GitHub repository URL in source text."""

    if not text:
        return None

    match = GITHUB_PATTERN.search(text)

    if not match:
        return None

    return match.group(0).rstrip(".,)")


def parse_feed(xml_text):
    """Parse the ArXiv Atom response."""

    root = ET.fromstring(xml_text)

    papers = []

    for entry in root.findall(
        "a:entry",
        NS
    ):

        title = " ".join(
            entry.findtext(
                "a:title",
                default="",
                namespaces=NS
            ).split()
        )

        authors = []

        for author in entry.findall(
            "a:author",
            NS
        ):

            name = author.findtext(
                "a:name",
                default="",
                namespaces=NS
            ).strip()

            if name:
                authors.append(name)

        paper_url = entry.findtext(
            "a:id",
            default="",
            namespaces=NS
        ).strip()

        # Extract ArXiv ID
        #
        # Example:
        # http://arxiv.org/abs/2608.27454v1
        #
        # becomes:
        # 2608.27454v1
        arxiv_id = (
            paper_url
            .rstrip("/")
            .split("/")[-1]
        )

        published_date = entry.findtext(
            "a:published",
            default="",
            namespaces=NS
        ).strip()

        summary = entry.findtext(
            "a:summary",
            default="",
            namespaces=NS
        )

        source_links = []

        for link in entry.findall(
            "a:link",
            NS
        ):

            href = link.attrib.get(
                "href"
            )

            if href:
                source_links.append(href)

        source_text = " ".join(
            [
                summary,
                " ".join(source_links)
            ]
        )

        github_url = find_github_url(
            source_text
        )

        papers.append(
            {
                "title": title,
                "authors": authors,
                "paper_url": paper_url,
                "published_date": published_date,
                "github_url": github_url,
                "github_stars": None,
                "arxiv_id": arxiv_id,
                "paperswithcode_url": None,
            }
        )

    return papers


async def fetch_papers(
    query="cat:cs.AI",
    limit=20
):
    """
    Fetch research papers from ArXiv.
    """

    client = AsyncHttpClient()

    params = urlencode(
        {
            "search_query": query,
            "start": 0,
            "max_results": min(
                limit,
                2000
            ),
            "sortBy": "submittedDate",
            "sortOrder": "descending"
        }
    )

    url = (
        f"{ARXIV_API}?{params}"
    )

    async with aiohttp.ClientSession() as session:

        xml_text = await client.get_text(
            session,
            url
        )

    return parse_feed(
        xml_text
    )


def split_github_url(url):
    """
    Extract GitHub owner and repository.
    """

    if not url:
        return None

    parts = (
        url
        .rstrip("/")
        .split("/")
    )

    if len(parts) < 5:
        return None

    owner = parts[3]

    repository = (
        parts[4]
        .replace(".git", "")
    )

    return owner, repository


async def enrich_with_github(papers):
    """
    Retrieve current GitHub star counts.

    Invalid, deleted, private, or inaccessible
    repositories are skipped without stopping
    the research-paper pipeline.
    """

    github = GitHubClient()

    try:

        for index, paper in enumerate(
            papers,
            start=1
        ):

            github_url = paper.get(
                "github_url"
            )

            repository = split_github_url(
                github_url
            )

            if not repository:
                continue

            owner, repo = repository

            try:

                print(
                    f"Checking GitHub "
                    f"{index}/{len(papers)}: "
                    f"{owner}/{repo}"
                )

                data = await asyncio.wait_for(
                    github.repo(
                        owner,
                        repo
                    ),
                    timeout=10
                )

                paper["github_url"] = data.get(
                    "html_url",
                    github_url
                )

                paper["github_stars"] = data.get(
                    "stargazers_count"
                )

            except asyncio.TimeoutError:

                print(
                    f"GitHub timeout: "
                    f"{owner}/{repo}"
                )

                paper["github_url"] = None
                paper["github_stars"] = None

            except Exception as error:

                print(
                    f"GitHub enrichment failed "
                    f"for {owner}/{repo}: {error}"
                )

                paper["github_url"] = None
                paper["github_stars"] = None

    finally:

        await github.close()

    return papers


async def main(limit):

    papers = await fetch_papers(
        limit=limit
    )

    papers = await enrich_with_github(
        papers
    )

    output_file = Path(
        "data/research_papers.jsonl"
    )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    collected_at = datetime.now(
        timezone.utc
    ).isoformat()

    with output_file.open(
        "w",
        encoding="utf-8"
    ) as file:

        for paper in papers:

            paper["collectedAt"] = (
                collected_at
            )

            file.write(
                json.dumps(
                    paper,
                    ensure_ascii=False
                )
                + "\n"
            )

    github_count = sum(
        1
        for paper in papers
        if paper.get("github_url")
    )

    print(
        f"Wrote {len(papers)} "
        f"research papers."
    )

    print(
        f"Found {github_count} papers "
        f"with verified GitHub repositories."
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--limit",
        type=int,
        default=20
    )

    args = parser.parse_args()

    asyncio.run(
        main(args.limit)
    )