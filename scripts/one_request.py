"""Send one message to a local Ollama model, with and without the schema constraint."""

import sys

import ollama

from llm_load_lab.client import call_model

MODEL = "qwen3:8b"
TEXT = "I was charged twice for my subscription this month and I need a refund today."


def show(label: str, result) -> None:
    print(f"--- {label}")
    print(f"valid:         {result.valid}")
    print(f"raw reply:     {result.raw}")
    print(f"latency:       {result.latency_s:.2f}s")
    print(f"output tokens: {result.output_tokens} ({result.tokens_per_s:.1f} tokens/s)")
    if result.error:
        print(f"error:         {result.error}")


if __name__ == "__main__":
    model = sys.argv[1] if len(sys.argv) > 1 else MODEL
    client = ollama.Client()
    show("with schema", call_model(client, model, TEXT, use_schema=True))
    show("without schema", call_model(client, model, TEXT, use_schema=False))
