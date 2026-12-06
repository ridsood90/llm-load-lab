import asyncio

from llm_load_lab.messages import make_messages
from llm_load_lab.runner import percentile, run_batch, summarize

GOOD = '{"category": "bug", "priority": "low", "summary": "Export fails."}'
BAD = '{"category": "refund", "priority": "low", "summary": "x"}'


def reply(content: str) -> dict:
    return {
        "message": {"content": content},
        "eval_count": 10,
        "eval_duration": 1_000_000_000,
    }


class ScriptedClient:
    """Async stand-in for Ollama. Each call takes the next scripted step."""

    def __init__(self, steps):
        self.steps = list(steps)
        self.calls = 0

    async def chat(self, **kwargs):
        step = self.steps[self.calls] if self.calls < len(self.steps) else self.steps[-1]
        self.calls += 1
        if isinstance(step, Exception):
            raise step
        if step == "hang":
            await asyncio.sleep(10)
        return reply(step)


def run(client, n=1, **kwargs):
    texts = [f"message {i}" for i in range(n)]
    return asyncio.run(run_batch(client, "m", texts, **kwargs))


def test_all_valid():
    outcomes, wall = run(ScriptedClient([GOOD]), n=5, concurrency=2)
    assert [o.status for o in outcomes] == ["ok"] * 5
    assert summarize(outcomes, wall)["ok"] == 5


def test_invalid_reply_is_not_retried():
    client = ScriptedClient([BAD])
    outcomes, _ = run(client, concurrency=1, retries=2)
    assert outcomes[0].status == "invalid"
    assert outcomes[0].attempts == 1
    assert client.calls == 1


def test_error_is_retried_then_succeeds():
    client = ScriptedClient([ConnectionError("down"), GOOD])
    outcomes, _ = run(client, concurrency=1, retries=2)
    assert outcomes[0].status == "ok"
    assert outcomes[0].attempts == 2


def test_timeout_ends_as_failed_after_retries():
    client = ScriptedClient(["hang"])
    outcomes, _ = run(client, concurrency=1, timeout_s=0.05, retries=1)
    assert outcomes[0].status == "failed"
    assert outcomes[0].attempts == 2
    assert "TimeoutError" in outcomes[0].error


def test_percentile():
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert percentile(values, 50) == 5.0
    assert percentile(values, 95) == 10.0
    assert percentile([], 95) == 0.0


def test_messages_are_unique_and_repeatable():
    first = make_messages(200, seed=1)
    assert len(set(first)) == 200
    assert first == make_messages(200, seed=1)
    assert first != make_messages(200, seed=2)
