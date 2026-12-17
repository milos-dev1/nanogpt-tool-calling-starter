import json

from app.tools.registry import execute_tool


def test_calculator_tool_returns_json_result():
    assert json.loads(execute_tool("calculator", '{"expression":"6 * 7"}')) == 42


def test_text_stats_tool_counts_words_and_characters():
    result = json.loads(execute_tool("text_stats", '{"text":"hello world"}'))
    assert result == {"characters": 11, "words": 2, "lines": 1}


def test_unknown_tool_is_rejected():
    assert "error" in json.loads(execute_tool("delete_everything", "{}"))


def test_extra_arguments_are_rejected():
    result = json.loads(execute_tool("calculator", '{"expression":"1+1","extra":true}'))
    assert "error" in result
