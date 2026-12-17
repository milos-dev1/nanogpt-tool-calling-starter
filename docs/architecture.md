# Architecture

```text
Browser
  | POST /api/chat
  v
FastAPI
  |
  v
Agent loop --------------------------+
  |                                  |
  v                                  |
NanoGPT Chat Completions              |
  |                                  |
  | assistant tool call              |
  v                                  |
Allowlisted Python tool registry ----+
  |
  | tool result
  v
Agent loop -> NanoGPT final answer -> Browser
```

The model only proposes a tool name and JSON arguments. Python validates the name and arguments, executes one of the explicitly registered functions, and sends the result back as a `tool` message. The model then writes a user-facing response.

The starter includes two local tools: `calculator` and `text_stats`. The calculator uses Python's AST parser and a small operator allowlist; it does not use `eval()`. The agent loop is limited to three tool rounds.
