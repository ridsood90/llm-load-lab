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


def call_model(client, model: str, text: str, use_schema: bool = True) -> Result:
    """Send one message to the model and check the reply against the Ticket schema.

    use_schema=True passes the JSON schema to Ollama, which constrains generation.
    use_schema=False only asks for JSON in the prompt, then validates afterwards.
    The prompt is the same in both cases so the two runs can be compared fairly.
    """
    kwargs = {}
    if use_schema:
        kwargs["format"] = Ticket.model_json_schema()

    start = time.perf_counter()
    response = client.chat(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        options={"temperature": 0},
        think=False,
        **kwargs,
    )
    latency_s = time.perf_counter() - start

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
