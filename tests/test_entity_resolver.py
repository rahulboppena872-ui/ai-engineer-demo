from src.entity_resolver.resolver import EntityResolver

def test_openai_variants():
    resolver = EntityResolver(["OpenAI"])
    assert resolver.resolve("Open AI").canonical == "OpenAI"
    assert resolver.resolve("OpenAI, Inc.").canonical == "OpenAI"

def test_unresolved_is_not_guessed():
    resolver = EntityResolver(["OpenAI", "Anthropic"])
    result = resolver.resolve("Unknown Company")
    assert result.method == "unresolved"
