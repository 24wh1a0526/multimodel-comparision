import os
import time
from dotenv import load_dotenv
from openai import OpenAI, APITimeoutError, APIStatusError, APIConnectionError

# Load environment variables from .env into os.environ
load_dotenv()

# Point the OpenAI client at OpenRouter instead of api.openai.com
client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)

MODELS = [
    "openai/gpt-5.5",
    "anthropic/claude-opus-4-8",
    "google/gemini-2.5-pro",
    "qwen/qwen3.7-max",
]

# Input and output price per million tokens (USD), sourced from OpenRouter
PRICES = {
    "openai/gpt-5.5":          {"input": 2.00,  "output": 8.00},
    "anthropic/claude-opus-4-8": {"input": 5.00, "output": 25.00},
    "google/gemini-2.5-pro":   {"input": 1.25,  "output": 10.00},
    "qwen/qwen3.7-max":        {"input": 0.50,  "output": 1.50},
}

QUESTION = "What is the capital of France, and why is it historically significant?"


REQUEST_TIMEOUT = 60  # seconds


def ask(question, model):
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
        max_tokens=256,
        timeout=REQUEST_TIMEOUT,
    )
    latency = time.perf_counter() - start

    answer = response.choices[0].message.content
    usage = response.usage
    input_tokens = usage.prompt_tokens
    output_tokens = usage.completion_tokens

    price = PRICES[model]
    cost = (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000

    return answer, latency, input_tokens, output_tokens, cost


PREVIEW_LEN = 55  # characters of answer text shown in table


if __name__ == "__main__":
    # ── Collect results ───────────────────────────────────────────────────────
    results = []
    for model in MODELS:
        print(f"  querying {model} …", flush=True)
        try:
            answer, latency, input_toks, output_toks, cost = ask(QUESTION, model)
            preview = answer.replace("\n", " ").strip()
            if len(preview) > PREVIEW_LEN:
                preview = preview[:PREVIEW_LEN] + "…"
            results.append({"model": model, "preview": preview,
                            "latency": latency, "cost": cost, "error": None})
        except APITimeoutError:
            results.append({"model": model, "preview": None, "latency": None,
                            "cost": None, "error": f"timed out after {REQUEST_TIMEOUT}s"})
        except APIStatusError as e:
            import json
            body = json.dumps(e.body, indent=2) if e.body else e.message
            print(f"  [{model}] HTTP {e.status_code} body:\n{body}")
            results.append({"model": model, "preview": None, "latency": None,
                            "cost": None, "error": f"HTTP {e.status_code}: {e.message}"})
        except APIConnectionError as e:
            results.append({"model": model, "preview": None, "latency": None,
                            "cost": None, "error": f"connection error: {e}"})

    # ── Render table ──────────────────────────────────────────────────────────
    C_MODEL   = max(len(r["model"]) for r in results)
    C_PREVIEW = PREVIEW_LEN + 1          # +1 for the ellipsis character
    C_LAT     = 8
    C_COST    = 11

    header  = (f"{'Model':<{C_MODEL}}  {'Answer preview':<{C_PREVIEW}}"
               f"  {'Latency':>{C_LAT}}  {'Cost (USD)':>{C_COST}}")
    divider = "─" * len(header)

    print(f"\n{divider}")
    print(header)
    print(divider)
    for r in results:
        if r["error"]:
            preview_col   = f"ERROR: {r['error']}"[:C_PREVIEW]
            latency_col   = "—"
            cost_col      = "—"
        else:
            preview_col   = r["preview"]
            latency_col   = f"{r['latency']:.2f}s"
            cost_col      = f"${r['cost']:.6f}"
        print(f"{r['model']:<{C_MODEL}}  {preview_col:<{C_PREVIEW}}"
              f"  {latency_col:>{C_LAT}}  {cost_col:>{C_COST}}")
    print(divider)
