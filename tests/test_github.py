import pytest

from src.crawler.github import GitHubClient


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    def raise_for_status(self):
        pass

    async def json(self):
        return self.payload


class FakeSession:
    def __init__(self):
        self.requested_url = None

    def get(self, url):
        self.requested_url = url

        return FakeResponse(
            {
                "html_url": "https://github.com/THUDM/slime",
                "stargazers_count": 8302,
            }
        )

    async def close(self):
        pass


@pytest.mark.asyncio
async def test_github_repo(monkeypatch):
    github = GitHubClient()

    await github.close()

    fake_session = FakeSession()
    github.session = fake_session

    result = await github.repo(
        "thudm",
        "slime",
    )

    assert fake_session.requested_url == (
        "https://api.github.com/repos/thudm/slime"
    )

    assert result["html_url"] == (
        "https://github.com/THUDM/slime"
    )

    assert result["stargazers_count"] == 8302