# llm-load-lab

Small experiments on running a local open model at scale with Ollama.

Question: what changes when you send 1,000 structured requests instead of one?

## Plan

1. One request with and without a JSON schema constraint (done: `scripts/one_request.py`)
2. 1,000 requests with a concurrency limit, timeout and retries
3. Measure invalid-output rate, p50 and p95 latency, tokens per second and throughput at concurrency 1, 2, 4 and 8

## Run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
ollama pull qwen3:8b
PYTHONPATH=src python scripts/one_request.py
pytest
```

## Results

To be filled in after step 3.
