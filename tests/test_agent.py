import asyncio

from app.services.agent import run_assistant


class FakeClient:
    def __init__(self):
        self.calls = 0

    async def chat(self, *, model, messages, tools):
        self.calls += 1
        if self.calls == 1:
            return {"model": model, "message": {
                "role": "assistant", "content": None,
                "tool_calls": [{"id": "call_1", "type": "function", "function": {
                    "name": "calculator", "arguments": '{"expression":"6 * 7"}'
                }}]
            }}
        tool_message = next(message for message in messages if message["role"] == "tool")
        assert tool_message["content"] == "42"
        return {"model": model, "message": {"role": "assistant", "content": "The answer is 42."}}


def test_agent_executes_tool_then_returns_final_answer():
    client = FakeClient()
    result = asyncio.run(run_assistant(client, "test-model", "What is 6 times 7?"))
    assert result["answer"] == "The answer is 42."
    assert result["tool_calls"] == ["calculator"]
    assert client.calls == 2
