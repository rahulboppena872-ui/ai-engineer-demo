import asyncio
import os
import random
import ssl

import aiohttp
import certifi
from dotenv import load_dotenv

load_dotenv()


class AsyncHttpClient:
    def __init__(self, concurrency=None, timeout=None):
        self.concurrency = concurrency or int(
            os.getenv("MAX_CONCURRENCY", "20")
        )

        self.timeout = timeout or int(
            os.getenv("REQUEST_TIMEOUT", "30")
        )

        self.user_agent = os.getenv(
            "USER_AGENT",
            "AIEngineerDemoBot/1.0"
        )

        self.sem = asyncio.Semaphore(
            self.concurrency
        )

    async def get_text(
        self,
        session,
        url,
        attempts=5
    ):
        # Use certifi's trusted CA certificates.
        # This helps Python verify HTTPS certificates
        # correctly on systems where the local certificate
        # store is incomplete.
        ssl_context = ssl.create_default_context(
            cafile=certifi.where()
        )

        async with self.sem:
            for attempt in range(attempts):
                try:
                    async with session.get(
                        url,
                        timeout=aiohttp.ClientTimeout(
                            total=self.timeout
                        ),
                        headers={
                            "User-Agent": self.user_agent
                        },
                        ssl=ssl_context,
                    ) as response:

                        # Handle API rate limits.
                        if response.status == 429:
                            retry_after = response.headers.get(
                                "Retry-After"
                            )

                            if retry_after:
                                delay = float(retry_after)
                            else:
                                delay = min(
                                    30,
                                    2 ** attempt
                                )

                            # Add jitter so multiple workers
                            # do not retry simultaneously.
                            delay *= random.uniform(
                                0.8,
                                1.2
                            )

                            await asyncio.sleep(delay)
                            continue

                        # Retry temporary server errors.
                        if response.status >= 500:
                            delay = min(
                                30,
                                2 ** attempt
                            )

                            delay *= random.uniform(
                                0.8,
                                1.2
                            )

                            await asyncio.sleep(delay)
                            continue

                        response.raise_for_status()

                        return await response.text()

                except (
                    aiohttp.ClientError,
                    asyncio.TimeoutError,
                ):
                    if attempt == attempts - 1:
                        raise

                    delay = min(
                        30,
                        2 ** attempt
                    )

                    delay *= random.uniform(
                        0.8,
                        1.2
                    )

                    await asyncio.sleep(delay)

        raise RuntimeError(
            f"Unable to fetch {url}"
        )