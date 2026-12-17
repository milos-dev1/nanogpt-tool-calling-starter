# Chapter 2 — Build the Tool-Calling Assistant

This chapter follows the project in the order you should build it. Each milestone introduces one responsibility. Read the source after each step, run the tests, and inspect Git history to see how the application grows.

## 1. Prepare the environment

Use Python 3.10 or newer.

    git clone https://github.com/milos-dev1/nanogpt-tool-calling-starter.git
    cd nanogpt-tool-calling-starter
    python3 -m venv .venv
    source .venv/bin/activate
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -r requirements.txt
    cp .env.example .env

Add your NanoGPT API key and a model ID that supports tool calling to .env. Keep the real file private; commit only .env.example.

## 2. Read the project structure

    app/
      clients/nanogpt.py       Provider HTTP client
      config.py                Environment configuration
      main.py                  FastAPI endpoint and page
      schemas.py               Request/response validation
      services/agent.py        Model/tool conversation loop
      tools/calculator.py      Restricted arithmetic evaluator
      tools/text_stats.py      Character, word, and line counts
      tools/registry.py        Tool schemas, validation, dispatch
      templates/ and static/   Browser interface
    tests/                     Unit and API tests
    docs/                      These two learning chapters

The code is separated by responsibility. The NanoGPT client knows about HTTP. The registry knows which functions are allowed. The agent service coordinates the conversation. FastAPI connects the browser to that service.

## 3. Milestone A — Configure the provider

Files: app/config.py and .env.example.

Configuration reads the API key, base URL, and model ID from environment variables. This means the same code can run with different model IDs without editing Python source.

The API key belongs on the server. Do not put it in browser JavaScript, HTML, a screenshot, or a committed configuration file.

## 4. Milestone B — Define the tools

File: app/tools/registry.py.

The TOOLS list contains the JSON schemas sent to NanoGPT. Each schema includes a stable function name, a specific description, a JSON object describing accepted parameters, required fields, and additionalProperties=false.

A good description is specific. "Count characters, words, and lines in a text string" is more useful than "process text."

The registry is also where the application maps names to local functions. Never allow a model to choose an arbitrary Python function.

## 5. Milestone C — Implement narrow Python functions

Files: app/tools/calculator.py and app/tools/text_stats.py.

The text-statistics function is intentionally simple. It demonstrates that a tool can be any ordinary function with a predictable input and output.

The calculator uses ast.parse(..., mode="eval") to parse arithmetic into a syntax tree. The evaluator accepts numeric constants and a small set of operators. It rejects everything else. This is safer than evaluating a string as Python code.

It also applies limits to expression length, exponent size, and numeric result magnitude. These checks prevent the teaching example from accepting obviously unreasonable inputs.

## 6. Milestone D — Validate and dispatch tool calls

File: app/tools/registry.py.

The execute_tool function is the trust boundary between the model and the local application:

1. Parse the model's argument string as JSON.
2. Require a JSON object.
3. Check the requested tool name against the explicit allowlist.
4. Check the exact required keys and their types.
5. Apply size limits to user-controlled text.
6. Call the matching Python function.
7. Return the result as JSON text.

Malformed JSON, unknown names, and invalid arguments become explicit error results. This allows the agent to report a failure instead of pretending an operation succeeded.

## 7. Milestone E — Connect to NanoGPT

File: app/clients/nanogpt.py.

The client sends a Chat Completions request to the configured NanoGPT endpoint. The request includes the model, messages, tool schemas, and automatic tool selection.

The client is deliberately small. It should not contain the agent loop or execute tools; its job is to translate application inputs into an HTTP request and return the provider response.

A real API call requires a valid key and a compatible model. Automated tests use a fake client, so they do not spend API credits.

## 8. Milestone F — Implement the tool-calling loop

File: app/services/agent.py.

The loop is the central teaching point:

1. Start with a system message and the user's message.
2. Ask NanoGPT for the next assistant message.
3. Append that assistant message to the conversation.
4. If there are no tool calls, return its text as the final answer.
5. Otherwise, execute each requested tool through the registry.
6. Append a tool message with the matching tool_call_id.
7. Ask NanoGPT again, subject to the configured round limit.

The tool result must be associated with the correct tool-call ID. The assistant message containing the tool call must remain in the conversation before its corresponding tool result. Do not send only the result and discard the request that caused it.

## 9. Milestone G — Expose the service through FastAPI

Files: app/main.py and app/schemas.py.

FastAPI exposes a small POST /api/chat endpoint. Pydantic request models validate the incoming message before the agent service is called.

The browser sends the user's message to the backend and displays the final answer and tool names. The browser does not decide which tool to run. Tool selection and execution remain server-side.

## 10. Milestone H — Test the application

Run:

    pytest -q

| Test area | What it proves |
|---|---|
| Calculator | Allowed arithmetic works; unsafe syntax is rejected |
| Registry | Known tools execute; unknown tools and malformed arguments fail safely |
| Text statistics | Counts are correct for representative input |
| Agent service | Tool calls are executed and results are returned to the model |
| API | Valid requests work and invalid requests are rejected |

A fake client returns predictable responses so the agent loop can be tested deterministically. A test should not fail just because an external model changes its wording.

## 11. Run and experiment

Start the application:

    uvicorn app.main:app --reload

Open http://localhost:8000. Try:
- Calculate (18 * 7) + 12.
- Count the words in: Agents can use tools to complete tasks.
- Calculate 10 / 0.
- Ask it to use a tool that does not exist.

Inspect the tool names and final answer. Then change one tool description or system-prompt instruction and compare the model's choice.

## 12. Study the Git commit sequence

The project history is part of the lesson. Identify commits corresponding to these conceptual milestones:

1. Project scaffold and configuration.
2. First local tool implementation.
3. Tool schemas and allowlisted registry.
4. NanoGPT client.
5. Tool-calling loop.
6. FastAPI endpoint and browser interface.
7. Unit and API tests.
8. Documentation and final cleanup.

For each commit, ask: what new responsibility was introduced, what file changed, and what test demonstrates that it works?

## 13. Common mistakes

- Executing model output: never use eval or exec on model-generated content.
- Trusting the schema alone: validate the actual JSON again in Python.
- Forgetting the tool-call ID: the tool result must match the request.
- Dropping the assistant tool-call message: preserve the conversation protocol.
- Unlimited loops: cap the number of rounds and total tool calls.
- Leaking the key: keep credentials on the backend.
- Testing only with a live model: use fake clients for deterministic tests.

## 14. What to add next

A safe next tool might convert temperatures or look up an item in a small local JSON catalogue. Give it a strict schema, a bounded input, a predictable output, and tests for valid and invalid arguments. Avoid shell execution or unrestricted file access.

You have completed the starter when the app runs locally, a model can request an allowed tool, Python validates and executes it, the result is returned to the model, and the test suite passes.
