import asyncio
import math
import time
from dataclasses import dataclass

from .client import acall_model


@dataclass
class Outcome:
    index: int
    status: str  # "ok" (valid reply), "invalid" (reply failed validation) or "failed"
    attempts: int
    latency_s: float
    output_tokens: int
    error: str | None = None


async def _run_one(index, client, model, text, use_schema, timeout_s, retries, semaphore):
    # The semaphore is the concurrency limit: at most N requests are in flight.
    async with semaphore:
        start = time.perf_counter()
        error = None
        for attempt in range(1, retries + 2):
            try:
                result = await asyncio.wait_for(
                    acall_model(client, model, text, use_schema), timeout_s
                )
            except Exception as exc:  # timeout, connection error or server error
                error = f"{type(exc).__name__}: {exc}"
                if attempt <= retries:
                    await asyncio.sleep(0.5 * 2 ** (attempt - 1))  # back off, then retry
                continue
            # An invalid reply is not retried: at temperature 0 it would come back the same.
            status = "ok" if result.valid else "invalid"
            elapsed = time.perf_counter() - start
            return Outcome(index, status, attempt, elapsed, result.output_tokens, result.error)
        elapsed = time.perf_counter() - start
        return Outcome(index, "failed", retries + 1, elapsed, 0, error)


async def run_batch(
    client, model, texts, concurrency, use_schema=True, timeout_s=60.0, retries=2
):
    """Send all texts with at most `concurrency` in flight. Returns (outcomes, wall_seconds)."""
    semaphore = asyncio.Semaphore(concurrency)
    start = time.perf_counter()
    outcomes = await asyncio.gather(
        *(
            _run_one(i, client, model, text, use_schema, timeout_s, retries, semaphore)
            for i, text in enumerate(texts)
        )
    )
    return list(outcomes), time.perf_counter() - start


def percentile(values: list[float], p: float) -> float:
    """Nearest-rank percentile: the smallest value that at least p% of values are <= to."""
    if not values:
        return 0.0
    ordered = sorted(values)
    rank = math.ceil(p / 100 * len(ordered))
    return ordered[max(rank - 1, 0)]


def summarize(outcomes: list[Outcome], wall_s: float) -> dict:
    n = len(outcomes)
    replied = [o for o in outcomes if o.status != "failed"]
    latencies = [o.latency_s for o in replied]
    return {
        "requests": n,
        "ok": sum(o.status == "ok" for o in outcomes),
        "invalid": sum(o.status == "invalid" for o in outcomes),
        "failed": sum(o.status == "failed" for o in outcomes),
        "retried": sum(o.attempts > 1 for o in outcomes),
        "p50_s": round(percentile(latencies, 50), 2),
        "p95_s": round(percentile(latencies, 95), 2),
        "wall_s": round(wall_s, 1),
        "requests_per_s": round(n / wall_s, 2) if wall_s else 0.0,
        "output_tokens_per_s": round(sum(o.output_tokens for o in outcomes) / wall_s, 1)
        if wall_s
        else 0.0,
    }
