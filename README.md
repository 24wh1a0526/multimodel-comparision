
# Multi-Model Comparison Tool

Ask one question and compare answers, latency, and cost across multiple LLMs side by side — via a Streamlit UI or the command line, using [OpenRouter](https://openrouter.ai) as a single gateway to every provider.

## What it does

- Sends the same prompt to several models in parallel comparison (not literally concurrent — run sequentially, one after another)
- Reports, per model: the answer, response latency, input/output token counts, and estimated cost in USD
- Works as a **Streamlit web app** (`app.py`) or a **CLI script** (`main.py`)

Models currently configured (edit `MODELS` in `main.py` to change):

| Model slug | Provider |
|---|---|
| `openai/gpt-5.5` | OpenAI |
| `anthropic/claude-opus-4-8` | Anthropic |
| `google/gemini-2.5-pro` | Google |
| `qwen/qwen3.7-max` | Alibaba |

## Requirements

- Python 3.9+
- An [OpenRouter API key](https://openrouter.ai/keys) with credit added (Settings → Credits)

## Setup

1. Clone/download this project folder.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root with your key:
   ```
   OPENROUTER_API_KEY=sk-or-v1-your-key-here
   ```

## Usage

### Streamlit app (recommended)

```bash
streamlit run app.py
```

Opens a browser UI where you can type a question, pick which models to compare, and view results side by side.

### Command line

```bash
python main.py
```

Runs a fixed sample question ("What is the capital of France, and why is it historically significant?") against all configured models and prints a formatted results table to the terminal. Edit the `QUESTION` constant in `main.py` to change it.

## Notes on cost

- Prices in `PRICES` (inside `main.py`) are **manually entered estimates** based on published per-million-token rates — they are not fetched live, so double-check current pricing at [openrouter.ai/models](https://openrouter.ai/models) before relying on the cost figures for anything important.
- Every run against a model incurs real cost on your OpenRouter balance. Comparing all 4 models on one question is cheap (well under a cent for most prompts), but costs scale with question length and how many models you select.
- If you see a `402` or `429` error mentioning `insufficient_quota` or "rejected the request," your OpenRouter account is out of credit — top up at [openrouter.ai/settings/credits](https://openrouter.ai/settings/credits).

## Project structure

```
.
├── app.py            # Streamlit UI
├── main.py           # Core logic (ask()) + CLI entry point
├── requirements.txt
├── .env               # your API key (create this, not tracked in git)
└── README.md
```

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `AuthenticationError: User not found` | API key is invalid, revoked, or mistyped in `.env` |
| `insufficient_quota` / `402` | OpenRouter account balance is empty — add credit |
| App still fails after fixing `.env` | Restart the app — env vars are only re-read on startup |
| `Request timed out` for one model | That provider is slow/overloaded; try again or increase `REQUEST_TIMEOUT` in `main.py` |