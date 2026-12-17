# Chapter 1 — Tool Calling Concepts

## 1. Why models need tools

A language model generates text from context. It cannot reliably perform live actions or inspect your local application data unless the application gives it a controlled way to request those capabilities. A tool is an ordinary function that the application makes available to the model.

## 2. The model requests; Python executes

Tool calling has two separate parts:

1. The model decides that a tool may help and returns a structured request: tool name plus arguments.
2. Your application checks that request and executes the corresponding function.

The model does not run the Python function itself. This separation is essential for safety and control.

## 3. Tool schemas

A tool schema describes the function name, what it does, and the JSON arguments it accepts. For example, a calculator tool can require one string property named `expression`. The schema helps the model construct the request, but the application must still validate the arguments.

## 4. The tool-calling loop

The basic flow is:

- Send user messages and tool definitions to the model.
- Inspect the assistant response for tool calls.
- Execute each permitted tool.
- Add each result as a `tool` message with its matching tool-call ID.
- Send the updated conversation back to the model.
- Stop when the model returns a normal answer or the application reaches its round limit.

## 5. Allowlisting and validation

Never execute an arbitrary function name supplied by a model. Keep a registry of allowed functions, validate argument types and fields, limit input sizes, and handle errors. The calculator in this project parses arithmetic syntax and permits only selected AST operators. It does not use `eval()`.

## 6. Model compatibility

Tool calling is not guaranteed for every model. Choose a NanoGPT model that explicitly supports tool/function calling, and check its current model details. The application uses the OpenAI-compatible Chat Completions request shape with `tools` and `tool_choice`.

## 7. Limits and costs

Every model round can be a separate billable API request. Keep the tool loop short, cap tool input sizes, and avoid giving the model unnecessary tools. This starter stops after a small number of tool rounds.

## 8. What this project does not do

It does not run arbitrary shell commands, access files, send emails, browse the internet, or make purchases. It demonstrates the tool-call protocol with two harmless local functions.
