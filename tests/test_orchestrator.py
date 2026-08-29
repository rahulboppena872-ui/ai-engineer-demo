import pytest

from src.llm.orchestrator import (
    LLMError,
    LLMOrchestrator,
)


class FakeProvider:
    def __init__(self, name, responses=None, errors=None):
        self.name = name
        self.responses = responses or []
        self.errors = errors or []
        self.calls = 0
        self.prompts = []

    async def generate(self, prompt):
        self.calls += 1
        self.prompts.append(prompt)

        if self.errors:
            error = self.errors.pop(0)
            raise error

        if self.responses:
            return self.responses.pop(0)

        return "success"


@pytest.mark.asyncio
async def test_413_compacts_prompt_and_retries():

    provider = FakeProvider(
        "provider-a",
        responses=["success"],
        errors=[
            LLMError(
                provider="provider-a",
                status=413,
                message="payload too large",
            )
        ],
    )

    orchestrator = LLMOrchestrator(
        [provider],
        max_attempts=3,
    )

    prompt = "A" * 10000

    name, result = await orchestrator.run(prompt)

    assert name == "provider-a"
    assert result == "success"
    assert provider.calls == 2
    assert len(provider.prompts[1]) < len(provider.prompts[0])


@pytest.mark.asyncio
async def test_429_retries_then_succeeds(monkeypatch):

    provider = FakeProvider(
        "provider-a",
        responses=["success"],
        errors=[
            LLMError(
                provider="provider-a",
                status=429,
                message="rate limited",
            )
        ],
    )

    sleep_calls = []

    async def fake_sleep(seconds):
        sleep_calls.append(seconds)

    monkeypatch.setattr(
        "src.llm.orchestrator.asyncio.sleep",
        fake_sleep,
    )

    orchestrator = LLMOrchestrator(
        [provider],
        max_attempts=3,
    )

    name, result = await orchestrator.run(
        "test prompt"
    )

    assert name == "provider-a"
    assert result == "success"
    assert provider.calls == 2
    assert len(sleep_calls) == 1


@pytest.mark.asyncio
async def test_falls_back_to_next_provider():

    first = FakeProvider(
        "provider-a",
        errors=[
            LLMError(
                provider="provider-a",
                status=500,
                message="server error",
            )
        ],
    )

    second = FakeProvider(
        "provider-b",
        responses=["fallback success"],
    )

    orchestrator = LLMOrchestrator(
        [first, second],
        max_attempts=1,
    )

    name, result = await orchestrator.run(
        "test prompt"
    )

    assert name == "provider-b"
    assert result == "fallback success"
    assert first.calls == 1
    assert second.calls == 1