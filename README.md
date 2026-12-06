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

To be filled in after the benchmark runs.
