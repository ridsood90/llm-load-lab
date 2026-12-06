from llm_load_lab.client import call_model


class FakeClient:
    """Stands in for the Ollama client so tests need no model."""

    def __init__(self, content: str):
        self.content = content
        self.last_kwargs = {}

    def chat(self, **kwargs):
        self.last_kwargs = kwargs
        return {
            "message": {"content": self.content},
            "eval_count": 20,
            "eval_duration": 1_000_000_000,
        }


GOOD = '{"category": "billing", "priority": "high", "summary": "Charged twice."}'


def test_valid_reply():
    result = call_model(FakeClient(GOOD), "m", "text")
    assert result.valid
    assert result.ticket.category == "billing"
    assert result.output_tokens == 20
    assert result.tokens_per_s == 20.0


def test_wrong_value_is_invalid():
    bad = '{"category": "refund", "priority": "high", "summary": "x"}'
    result = call_model(FakeClient(bad), "m", "text")
    assert not result.valid
    assert result.error


def test_not_json_is_invalid():
    result = call_model(FakeClient("Sure! Here is the ticket:"), "m", "text")
    assert not result.valid


def test_schema_is_sent_only_when_asked():
    with_schema = FakeClient(GOOD)
    call_model(with_schema, "m", "text", use_schema=True)
    assert "format" in with_schema.last_kwargs

    without_schema = FakeClient(GOOD)
    call_model(without_schema, "m", "text", use_schema=False)
    assert "format" not in without_schema.last_kwargs
