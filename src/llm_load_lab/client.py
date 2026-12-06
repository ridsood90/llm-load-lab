import time
from dataclasses import dataclass

from pydantic import ValidationError

from .schema import Ticket

SYSTEM_PROMPT = (
    "You triage customer support messages. "
    "Reply with JSON only, with the keys: "
    "category (billing, bug, feature or other), "
    "priority (low, medium or high), "
    "summary (one short sentence)."
)


@dataclass
class Result:
    valid: bool
    ticket: Ticket | None
    raw: str
    latency_s: float
    output_tokens: int
    tokens_per_s: float
    error: str | None = None


def _request_kwargs(model: str, text: str, use_schema: bool) -> dict:
    """Build the arguments for client.chat().

    use_schema=True passes the JSON schema to Ollama, which constrains generation.
    use_schema=False only asks for JSON in the prompt, then validates afterwards.
    The prompt is the same in both cases so the two runs can be compared fairly.
    """
    kwargs = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        "options": {"temperature": 0},
        "think": False,
    }
    if use_schema:
        kwargs["format"] = Ticket.model_json_schema()
    return kwargs


def _to_result(response, latency_s: float) -> Result:
    """Turn an Ollama reply into a Result, checking it against the Ticket schema."""
    raw = response["message"]["content"]
    output_tokens = response.get("eval_count") or 0
    eval_duration_ns = response.get("eval_duration") or 0
    tokens_per_s = output_tokens / (eval_duration_ns / 1e9) if eval_duration_ns else 0.0

    try:
        ticket = Ticket.model_validate_json(raw)
        error = None
    except ValidationError as exc:
        ticket = None
        error = str(exc).splitlines()[0]

    return Result(
        valid=ticket is not None,
        ticket=ticket,
        raw=raw,
        latency_s=latency_s,
        output_tokens=output_tokens,
        tokens_per_s=tokens_per_s,
        error=error,
    )


def call_model(client, model: str, text: str, use_schema: bool = True) -> Result:
    """Send one message to the model and check the reply (blocking)."""
    start = time.perf_counter()
    response = client.chat(**_request_kwargs(model, text, use_schema))
    return _to_result(response, time.perf_counter() - start)


async def acall_model(client, model: str, text: str, use_schema: bool = True) -> Result:
    """Same as call_model, for an async client, so many requests can run at once."""
    start = time.perf_counter()
    response = await client.chat(**_request_kwargs(model, text, use_schema))
    return _to_result(response, time.perf_counter() - start)
