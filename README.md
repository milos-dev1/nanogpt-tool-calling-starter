# NanoGPT Tool-Calling Assistant

A small educational project showing how an LLM can request a function and how a Python application safely runs that function.

## What you will learn

- What tool/function calling means.
- How JSON tool schemas describe available functions.
- How the model requests a tool and how the application executes it.
- Why tool-call IDs matter when returning tool results.
- How to validate model-generated arguments.
- Why an allowlist is safer than executing arbitrary code.

## Included tools

- **calculator** — basic arithmetic using a restricted AST/operator allowlist; it does not use Python eval().
- **text_stats** — counts characters, words, and lines.

## Architecture

    User message + tool schemas
             |
             v
       NanoGPT model
             |
             v
       Structured tool request
             |
             v
    Python allowlist + validation
             |
             v
       Local tool function
             |
             v
    Tool result + matching call ID
             |
             v
       Model final response

## Requirements and setup

Use Python 3.11+ and a NanoGPT model whose current model page indicates tool/function-calling support.

    git clone https://github.com/milos-dev1/nanogpt-tool-calling-starter.git
    cd nanogpt-tool-calling-starter
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

Set NANOGPT_API_KEY and NANOGPT_MODEL in .env, then run:

    uvicorn app.main:app --reload

Open http://localhost:8000. Run tests with pytest -q.

## Learning chapters

- [Chapter 1 — Tool Calling Concepts](docs/chapter-1-concepts.md)
- [Chapter 2 — Build the Assistant](docs/chapter-2-build-guide.md)
- [Architecture notes](docs/architecture.md)

## Safety and limitations

The model proposes a tool call; Python validates and executes it. The loop has a small maximum number of rounds and total calls. This starter does not execute shell commands, browse the web, access arbitrary files, send email, or make purchases. Tool calls may incur API charges. Never put your API key in browser JavaScript or commit .env.
