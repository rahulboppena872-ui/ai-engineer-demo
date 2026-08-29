import argparse
import asyncio
import re
from urllib.parse import quote

import aiohttp
from bs4 import BeautifulSoup

from src.crawler.github import GitHubClient
from src.crawler.http import AsyncHttpClient
from src.crawler.paper_matcher import find_best_match


GITHUB_PATTERN = re.compile(
    r"https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+"
)


SEARCH_URL = (
    "https://paperswithcode.co/search"
    "?q={query}"
)


def find_github_repository(html):
    """Find a GitHub repository linked from a paper page."""

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    for link in soup.find_all(
        "a",
        href=True
    ):
        href = link["href"]

        match = GITHUB_PATTERN.search(
            href
        )

        if match:
            return match.group(0).rstrip("/")

    return None


def split_repository(url):
    """Extract GitHub owner and repository."""

    if not url:
        return None

    parts = url.rstrip("/").split("/")

    if len(parts) < 5:
        return None

    return (
        parts[3],
        parts[4].replace(
            ".git",
            ""
        )
    )


async def get_page(url):
    """Download a web page."""

    client = AsyncHttpClient()

    async with aiohttp.ClientSession() as session:
        return await client.get_text(
            session,
            url
        )


def find_paper_candidates(html):
    """
    Extract paper titles and URLs from search results.
    """

    soup = BeautifulSoup(
        html,
        "html.parser"
    )

    candidates = []

    for link in soup.find_all(
        "a",
        href=True
    ):
        href = link["href"].strip()

        text = " ".join(
            link.get_text(
                " ",
                strip=True
            ).split()
        )

        if not text:
            continue

        if "/paper/" not in href:
            continue

        if href.startswith("/"):
            href = (
                "https://paperswithcode.co"
                + href
            )

        candidates.append(
            {
                "title": text,
                "url": href
            }
        )

    return candidates


async def search_paper(title):
    """
    Search Papers with Code for a paper title.

    A result is accepted only when the title matcher
    finds a sufficiently strong match.
    """

    url = SEARCH_URL.format(
        query=quote(title)
    )

    html = await get_page(
        url
    )

    candidates = find_paper_candidates(
        html
    )

    return find_best_match(
        title,
        candidates
    )


async def get_star_count(github_url):
    """Get the current GitHub star count."""

    repository = split_repository(
        github_url
    )

    if not repository:
        return None

    owner, repo = repository

    github = GitHubClient()

    try:
        data = await github.repo(
            owner,
            repo
        )

        return data.get(
            "stargazers_count"
        )

    except Exception as error:
        print(
            f"GitHub lookup failed for "
            f"{owner}/{repo}: {error}"
        )
        return None

    finally:
        await github.close()


async def enrich_paper(paper):
    """
    Find a verified Papers with Code match and
    retrieve its GitHub information.
    """

    title = paper.get(
        "title",
        ""
    )

    match = await search_paper(
        title
    )

    if not match:
        return paper

    paper["paperswithcode_url"] = (
        match["url"]
    )

    html = await get_page(
        match["url"]
    )

    github_url = find_github_repository(
        html
    )

    if not github_url:
        return paper

    paper["github_url"] = github_url

    paper["github_stars"] = (
        await get_star_count(
            github_url
        )
    )

    return paper


async def collect(url):
    """
    Inspect one known Papers with Code page.
    """

    print(
        f"Checking paper page:\n{url}"
    )

    html = await get_page(
        url
    )

    github_url = find_github_repository(
        html
    )

    if not github_url:
        print(
            "No GitHub repository was "
            "found on the paper page."
        )
        return None

    stars = await get_star_count(
        github_url
    )

    result = {
        "paperswithcode_url": url,
        "github_url": github_url,
        "github_stars": stars
    }

    print(
        f"GitHub repository: {github_url}"
    )

    print(
        f"Current GitHub stars: {stars}"
    )

    return result


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--url",
        required=True
    )

    args = parser.parse_args()

    asyncio.run(
        collect(args.url)
    )