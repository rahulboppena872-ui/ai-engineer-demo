import pytest

from src.crawler import paperswithcode


@pytest.mark.asyncio
async def test_paperswithcode_known_page(monkeypatch):

    async def fake_repo(self, owner, repo):
        return {
            "html_url": f"https://github.com/{owner}/{repo}",
            "stargazers_count": 123,
        }

    monkeypatch.setattr(
        paperswithcode.GitHubClient,
        "repo",
        fake_repo,
    )

    result = await paperswithcode.collect(
        "https://paperswithcode.co/paper/98456"
    )

    assert result is not None

    assert result["paperswithcode_url"] == (
        "https://paperswithcode.co/paper/98456"
    )

    assert result["github_url"] is not None

    assert result["github_stars"] == 123