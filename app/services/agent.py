"""A bounded tool-calling loop: ask, execute approved tools, then ask again."""

from app.tools.registry import TOOLS, execute_tool


SYSTEM_PROMPT = (
    "You are a helpful learning assistant. Use the calculator for arithmetic and "
    "text_stats when users ask for text counts. Do not invent tool results. "
    "Explain briefly how you used a tool when one was called."
)

# Model requests cost time and may incur provider charges. Keep both limits small.
MAX_TOOL_ROUNDS = 3
MAX_TOOL_CALLS = 6


async def run_assistant(client, model: str, user_message: str) -> dict:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_message},
    ]
    used_tools: list[str] = []
    tool_rounds = 0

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

        # A round is one model response containing one or more tool requests.
        if tool_rounds >= MAX_TOOL_ROUNDS:
            break
        tool_rounds += 1

        for call in tool_calls:
            function = call.get("function", {})
            name = function.get("name", "")
            tool_call_id = call.get("id")

            # The provider protocol requires each tool result to reference its
            # request. Without an ID, we cannot safely construct that response.
            if not tool_call_id:
                return {
                    "answer": "The model returned a malformed tool request without an ID. Please try again.",
                    "tool_calls": used_tools,
                    "model": result["model"],
                }

            used_tools.append(name or "unknown")
            if len(used_tools) > MAX_TOOL_CALLS:
                tool_result = "Tool error: this task reached its maximum number of tool calls."
            else:
                function_arguments = function.get("arguments", "{}")
                tool_result = execute_tool(name, function_arguments)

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
