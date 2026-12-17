"""A short tool-calling loop: ask, execute requested tools, then ask again."""

import json

from app.tools.registry import TOOLS, execute_tool

SYSTEM_PROMPT = (
    "You are a helpful learning assistant. Use the calculator for arithmetic and "
    "text_stats when users ask for text counts. Do not invent tool results. "
    "Explain briefly how you used a tool when one was called."
)
MAX_TOOL_ROUNDS = 3


async def run_assistant(client, model: str, user_message: str) -> dict:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    used_tools: list[str] = []

    for _ in range(MAX_TOOL_ROUNDS + 1):
        result = await client.chat(model=model, messages=messages, tools=TOOLS)
        assistant_message = result["message"]
        messages.append(assistant_message)
        tool_calls = assistant_message.get("tool_calls") or []
        if not tool_calls:
            return {
                "answer": assistant_message.get("content") or "The model returned an empty answer.",
                "tool_calls": used_tools,
                "model": result["model"],
            }
        if len(used_tools) >= MAX_TOOL_ROUNDS:
            break

        for call in tool_calls:
            function = call.get("function", {})
            name = function.get("name", "")
            arguments = function.get("arguments", "{}")
            tool_call_id = call.get("id", "")
            used_tools.append(name or "unknown")
            tool_result = execute_tool(name, arguments)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call_id,
                "content": tool_result,
            })

    return {
        "answer": "I stopped after the maximum number of tool rounds. Please try a simpler request.",
        "tool_calls": used_tools,
        "model": model,
    }
