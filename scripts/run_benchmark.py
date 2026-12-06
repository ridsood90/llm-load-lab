"""Send many requests to a local Ollama model and compare schema on/off and concurrency.

Example:
    PYTHONPATH=src python scripts/run_benchmark.py --n 50
    PYTHONPATH=src python scripts/run_benchmark.py --n 1000 --schema on --concurrency 1
"""

import argparse
import asyncio
import json
import time
from dataclasses import asdict
from pathlib import Path

import ollama

from llm_load_lab.client import acall_model
from llm_load_lab.messages import make_messages
from llm_load_lab.runner import run_batch, summarize

COLUMNS = [
    ("schema", 7),
    ("conc", 5),
    ("ok", 6),
    ("invalid", 8),
    ("failed", 7),
    ("p50_s", 7),
    ("p95_s", 7),
    ("wall_s", 8),
    ("requests_per_s", 15),
    ("output_tokens_per_s", 20),
]


def print_row(row: dict) -> None:
    print("".join(str(row[name]).ljust(width) for name, width in COLUMNS))


async def main(args) -> None:
    client = ollama.AsyncClient()
    texts = make_messages(args.n, args.seed)

    # Warm-up: the first request loads the model into memory, so keep it out of the numbers.
    await acall_model(client, args.model, texts[0], use_schema=True)

    modes = [True, False] if args.schema == "both" else [args.schema == "on"]
    print("".join(name.ljust(width) for name, width in COLUMNS))

    rows = []
    for use_schema in modes:
        for concurrency in args.concurrency:
            outcomes, wall_s = await run_batch(
                client,
                args.model,
                texts,
                concurrency,
                use_schema=use_schema,
                timeout_s=args.timeout,
                retries=args.retries,
            )
            row = {"schema": "on" if use_schema else "off", "conc": concurrency}
            row.update(summarize(outcomes, wall_s))
            print_row(row)
            rows.append({"summary": row, "outcomes": [asdict(o) for o in outcomes]})

    out_dir = Path("results")
    out_dir.mkdir(exist_ok=True)
    out_path = out_dir / f"benchmark-{time.strftime('%Y%m%d-%H%M%S')}.json"
    out_path.write_text(json.dumps(rows, indent=2))
    print(f"\nSaved to {out_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="qwen3:8b")
    parser.add_argument("--n", type=int, default=50, help="requests per run")
    parser.add_argument("--concurrency", type=int, nargs="+", default=[1, 2, 4, 8])
    parser.add_argument("--schema", choices=["on", "off", "both"], default="both")
    parser.add_argument("--timeout", type=float, default=60.0, help="seconds per attempt")
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--seed", type=int, default=0)
    asyncio.run(main(parser.parse_args()))
