# Chapter 1 — Tool Calling: Concepts and Mental Models

This chapter explains what tool calling is, why the model does not execute code itself, and how an application safely connects a language model to ordinary functions. Read it before following Chapter 2.

## 1. Why a language model needs tools

A language model generates text from the messages it receives. It can explain how to calculate a value, but that is not the same as running a calculator. It cannot inspect your application's database, read a local file, or perform a real-world action unless the surrounding application exposes a controlled capability.

A **tool** is an ordinary function that the application makes available to the model. Examples include a calculator, a database lookup, a search operation, or a shipping-rate query.

The important distinction is that the model proposes an action; the application performs it.

## 2. Three separate responsibilities

| Part | Responsibility | This repository |
|---|---|---|
| Language model | Understand the request and decide whether a tool may help | NanoGPT chat-completions model |
| Application | Validate the request, enforce policy, execute approved code | FastAPI service and registry |
| Tool function | Perform one narrow operation and return a result | Calculator and text statistics |

Keeping these responsibilities separate makes the system easier to test. It also prevents a model response from becoming executable code.

## 3. The request/response protocol

A typical interaction has multiple model requests:

1. The application sends the user's message and available tool schemas.
2. The model returns an assistant message containing a structured tool call.
3. The application reads the tool name and JSON arguments.
4. The application validates the request and calls its own Python function.
5. The application adds a tool-result message with the matching tool-call ID.
6. The application sends the updated conversation to the model.
7. The model writes a user-facing answer.

The tool-call ID links a result to the exact request that produced it. A tool result is not automatically shown to the user; the model usually interprets it and writes the final explanation.

    User: "What is (12 + 8) * 3?"
          |
          v
    Application sends messages + tool schemas
          |
          v
    NanoGPT requests calculator(expression="(12 + 8) * 3")
          |
          v
    Application validates and runs calculate(...)
          |
          v
    Tool result: 60
          |
          v
    Application sends tool result back to NanoGPT
          |
          v
    NanoGPT: "The answer is 60."

## 4. What a tool schema does—and does not do

A schema describes the function's name, purpose, parameters, types, and required fields. The calculator, for example, accepts one string named expression.

The schema is a communication contract that helps the model construct a well-shaped request. It is **not** a security boundary. A model can still return malformed JSON, omit a field, provide the wrong type, or invent a tool name. The application must validate the request again before execution.

This project uses additionalProperties=false and validates the exact argument keys in Python. This keeps the contract narrow and makes unexpected fields visible.

## 5. The allowlist is the security boundary

Never dispatch a model-provided function name with dynamic lookup, and never execute model output with eval() or exec().

Instead, use an explicit registry:
- calculator maps to a known arithmetic function.
- text_stats maps to a known text-counting function.
- Every other name is rejected.

The calculator parses an expression into Python's Abstract Syntax Tree (AST), then evaluates only selected numeric constants and arithmetic operators. It rejects function calls, attribute access, imports, and other Python syntax. This is a deliberately small safe subset, not a general Python interpreter.

A useful design rule is: **a tool should have one clear purpose, narrow inputs, bounded work, and a predictable result.**

## 6. Tool errors are observations too

A tool can fail because its arguments are invalid, a resource is missing, or an operation is not permitted. Return an explicit error result rather than silently pretending the action succeeded.

The model can then explain the problem or ask the user to correct the input. The application should not rely on the model to validate the request on its behalf.

## 7. Why the loop needs limits

A model can request multiple tools or repeatedly ask for more actions. Each model round can add latency and provider cost. This starter uses a small maximum number of tool rounds and exposes only two simple tools.

Other useful controls include maximum message and argument sizes, per-tool timeouts, a maximum number of tool calls per response, rate limits, user-level quotas, and human confirmation before consequential actions.

## 8. Tool calling is not the same as an autonomous agent

Tool calling is the protocol that lets a model request application functions. An **agent** is a broader control loop that uses model decisions and tool results repeatedly to make progress toward a goal.

This repository focuses on the tool-calling mechanism. The separate NanoGPT AI Agent Starter builds on the same idea by adding a bounded task loop and short-term task notes.

## 9. Model compatibility and provider details

This project uses NanoGPT's OpenAI-compatible Chat Completions request format. Tool calling depends on the selected model and provider implementation; not every model supports it in the same way. Choose a model that advertises tool/function-calling support in your NanoGPT account and test its response shape.

An OpenAI-compatible request format does not mean the application is sending requests to OpenAI. The configured NanoGPT base URL determines the provider endpoint.

## 10. What this starter intentionally does not do

It does not execute shell commands, browse the web, access arbitrary files, send emails, make purchases, or call arbitrary APIs. Those capabilities introduce additional permission, privacy, and reliability concerns. Start with small local tools, understand the protocol, and add capabilities only when you can validate and test them.

## Check your understanding

1. Which component actually executes a Python function: the model or the application?
2. Why is a JSON schema not enough to protect a tool?
3. What does the tool-call ID connect?
4. Why is an allowlist safer than dynamic function lookup?
5. What could happen if the tool loop had no maximum number of rounds?

**Next:** Chapter 2 — Build the Tool-Calling Assistant.
