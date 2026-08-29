import asyncio
import random
from dataclasses import dataclass
from typing import Protocol


class Provider(Protocol):
    name: str

    async def generate(self, prompt: str) -> str:
        ...


@dataclass
class LLMError(Exception):
    provider: str
    status: int
    message: str


def compact_text(text, max_chars=24000):
    if len(text) <= max_chars:
        return text
    head = int(max_chars * 0.65)
    tail = max_chars - head
    return text[:head] + "\n\n[TRUNCATED]\n\n" + text[-tail:]


class LLMOrchestrator:
    def __init__(self, providers, max_attempts=3):
        self.providers = providers
        self.max_attempts = max_attempts

    async def run(self, prompt):
        safe_prompt = compact_text(prompt)
        for provider in self.providers:
            for attempt in range(self.max_attempts):
                try:
                    return provider.name, await provider.generate(safe_prompt)
                except LLMError as exc:
                    if exc.status == 413:
                        safe_prompt = compact_text(
                            safe_prompt, max_chars=max(4000, len(safe_prompt) // 2)
                        )
                        continue
                    if exc.status == 429:
                        await asyncio.sleep(min(30, 2 ** attempt) * random.uniform(0.8, 1.2))
                        continue
                    break
        raise RuntimeError("All LLM providers failed")
