# Chapter 2 — Build the Tool-Calling Assistant

## Step 1 — Configure NanoGPT

`app/config.py` reads the API key, base URL, and model ID from `.env`. The model ID must identify a model that supports tool calling.

## Step 2 — Describe the request

`app/tools/registry.py` contains JSON schemas for `calculator` and `text_stats`. A schema tells the model the tool's name, purpose, required arguments, and argument types.

## Step 3 — Implement safe local functions

`app/tools/calculator.py` parses arithmetic with Python's AST module and evaluates only a small allowlist of numeric operations. It does not call `eval`. `app/tools/text_stats.py` returns character, word, and line counts.

## Step 4 — Build the allowlisted registry

`execute_tool` parses JSON, validates the exact expected fields, rejects unknown tool names, applies input limits, and returns JSON text. The model cannot choose an arbitrary Python function.

## Step 5 — Connect to NanoGPT

`app/clients/nanogpt.py` sends messages and tool definitions to `POST /api/v1/chat/completions`. The request uses `tool_choice: auto`, allowing the model to decide whether a tool is useful.

## Step 6 — Implement the agent loop

`app/services/agent.py` sends the first request, inspects `tool_calls`, executes allowed functions, appends tool results with matching IDs, and asks the model again. A small round limit prevents an endless loop.

## Step 7 — Add the API and browser page

FastAPI exposes `POST /api/chat`. The browser submits a message and displays the final answer and names of tools used. The API key stays on the server.

## Step 8 — Test without a paid API call

The tests cover arithmetic, rejected expressions, argument validation, text counts, and the agent loop using a fake client. They do not require NanoGPT credentials.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your NanoGPT key and a tool-capable model ID
uvicorn app.main:app --reload
```

Open `http://localhost:8000`; run tests with `pytest -q`.
