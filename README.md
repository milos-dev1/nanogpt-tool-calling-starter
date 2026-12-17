# NanoGPT Tool-Calling Assistant

A small educational project showing how an LLM can request a function and how a Python application safely runs that function.

## Learn

- What tool/function calling means
- How JSON tool schemas describe available functions
- How the model requests a tool
- How Python validates and executes an allowlisted tool
- How tool results are returned to the model
- Why a model must not directly execute arbitrary code

## Included tools

- `calculator`: basic arithmetic using a safe AST/operator allowlist (not `eval`).
- `text_stats`: counts characters, words, and lines.

## Requirements

Python 3.11+ and a NanoGPT API key. Choose a NanoGPT model whose current model page indicates tool/function calling support. Model capabilities vary, so do not assume every model supports tools.

## Setup on Ubuntu/Linux

```bash
git clone https://github.com/milos-dev1/nanogpt-tool-calling-starter.git
cd nanogpt-tool-calling-starter
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set `NANOGPT_API_KEY` and `NANOGPT_MODEL` in `.env`, then run:

```bash
uvicorn app.main:app --reload
```

Open http://localhost:8000. Run tests with `pytest -q`.

## Flow

1. Send the conversation and tool descriptions to NanoGPT Chat Completions.
2. If the model requests a tool, parse its JSON arguments.
3. Check the requested tool against the local allowlist.
4. Execute the function and add a tool-result message.
5. Ask the model for a final answer.

The loop has a small maximum number of rounds to prevent unbounded execution. Tool calls may incur API charges. Never put your API key in browser JavaScript or commit `.env`.
