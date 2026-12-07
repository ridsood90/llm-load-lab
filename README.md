# llm-load-lab

Small experiments on running a local open model at scale with Ollama.

Question: what changes when you send 1,000 structured requests instead of one?

## Plan

1. One request with and without a JSON schema constraint (`scripts/one_request.py`)
2. Many requests with a concurrency limit, timeout and retries (`scripts/run_benchmark.py`)
3. Measure invalid-output rate, p50 and p95 latency, tokens per second and throughput at concurrency 1, 2, 4 and 8

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen3:8b
PYTHONPATH=src python scripts/one_request.py
PYTHONPATH=src python scripts/run_benchmark.py --n 50
pytest
```

The benchmark sends one warm-up request first, so model loading is not counted.
Results are written to `results/` (not committed).

## Results

Setup: Qwen3 8B (Q4_K_M) through Ollama 0.40.14 on a MacBook Air (Apple M5, 24 GB, no fan).
Schema on, 20 requests per row, `OLLAMA_NUM_PARALLEL=4`. Concurrency was alternated
(4, 1, 4, 1) so heat affects each setting equally.

| Concurrency | Requests/s | Output tokens/s | p50 latency | p95 latency |
| --- | --- | --- | --- | --- |
| 4 | 1.58 | 51.7 | 2.53s | 2.81s |
| 1 | 0.69 | 22.6 | 1.45s | 1.64s |
| 4 | 1.87 | 61.2 | 2.07s | 2.45s |
| 1 | 0.68 | 22.1 | 1.43s | 1.59s |

What it shows:

- Before `OLLAMA_NUM_PARALLEL` was set, throughput stayed flat at about 0.6 requests/s from
  concurrency 1 to 8, and latency grew with concurrency. Requests were queued one at a time.
- With 4 slots, concurrency 4 gave about 2.3x to 2.7x the throughput of concurrency 1, at about
  1.5x to 1.75x the latency per request. The server log shows slots 0 to 3 busy at the same time.
- Schema on and off both gave 0 invalid replies in 50 requests per setting on this easy task,
  with no visible speed difference. The task is too easy to show what the constraint prevents.
- Heat matters. On a fanless laptop, an earlier long run measured 0.86 requests/s at
  concurrency 4, against 1.58 to 1.87 when the machine was cool. Alternate settings and repeat
  runs before trusting a comparison.

Not measured yet: concurrency 2 and 8 with the cool-machine method, and harder prompts where
invalid output might appear.
