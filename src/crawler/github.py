import os

import aiohttp

from urllib.parse import quote

from dotenv import load_dotenv


load_dotenv()


class GitHubClient:

    def __init__(self):

        token = os.getenv(
            "GITHUB_TOKEN"
        )

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2026-03-10",
        }

        if token:
            headers["Authorization"] = (
                f"Bearer {token}"
            )

        self.session = aiohttp.ClientSession(
            headers=headers
        )

    async def repo(
        self,
        owner,
        repo
    ):

        url = (
            "https://api.github.com/repos/"
            f"{quote(owner)}/"
            f"{quote(repo)}"
        )

        async with self.session.get(
            url
        ) as response:

            response.raise_for_status()

            return await response.json()

    async def close(self):

        await self.session.close()