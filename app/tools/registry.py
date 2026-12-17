"""The allowlist of tools the assistant is permitted to execute."""

import json

from app.tools.calculator import CalculatorError, calculate
from app.tools.text_stats import text_stats

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Calculate a basic arithmetic expression, for example (12 + 8) * 3.",
            "parameters": {
                "type": "object",
                "properties": {"expression": {"type": "string", "description": "Arithmetic expression."}},
                "required": ["expression"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "text_stats",
            "description": "Count characters, words, and lines in a text string.",
            "parameters": {
                "type": "object",
                "properties": {"text": {"type": "string", "description": "Text to measure."}},
                "required": ["text"],
                "additionalProperties": False,
            },
        },
    },
]


def execute_tool(name: str, arguments_json: str) -> str:
    """Validate arguments and execute one allowlisted local tool."""
    try:
        arguments = json.loads(arguments_json)
        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be a JSON object.")
        if name == "calculator":
            if set(arguments) != {"expression"} or not isinstance(arguments["expression"], str):
                raise ValueError("calculator requires only a string 'expression'.")
            result = calculate(arguments["expression"])
        elif name == "text_stats":
            if set(arguments) != {"text"} or not isinstance(arguments["text"], str):
                raise ValueError("text_stats requires only a string 'text'.")
            if len(arguments["text"]) > 10000:
                raise ValueError("Text is too long (maximum 10,000 characters).")
            result = text_stats(arguments["text"])
        else:
            raise ValueError(f"Unknown tool: {name}")
        return json.dumps(result)
    except (json.JSONDecodeError, KeyError, TypeError, ValueError, CalculatorError) as exc:
        return json.dumps({"error": str(exc)})
