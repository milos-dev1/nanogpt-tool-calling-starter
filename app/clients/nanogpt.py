"""Minimal async NanoGPT Chat Completions client with tool support."""

import httpx


class NanoGPTError(RuntimeError):
    pass


class NanoGPTClient:
    def __init__(self, api_key: str, base_url: str, timeout: float = 60.0):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    async def chat(self, *, model: str, messages: list[dict], tools: list[dict]) -> dict:
        if not self.api_key:
            raise NanoGPTError("NANOGPT_API_KEY is missing. Add it to your .env file.")
        if not model:
            raise NanoGPTError("NANOGPT_MODEL is missing. Choose a NanoGPT model that supports tool calling.")
        payload = {"model": model, "messages": messages, "tools": tools, "tool_choice": "auto"}
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json=payload,
                )
                response.raise_for_status()
                data = response.json()
        except httpx.HTTPStatusError as exc:
            raise NanoGPTError(f"NanoGPT returned HTTP {exc.response.status_code}. Check model tool support and API settings.") from exc
        except httpx.RequestError as exc:
            raise NanoGPTError("Could not connect to NanoGPT. Check your network and API URL.") from exc
        except ValueError as exc:
            raise NanoGPTError("NanoGPT returned invalid JSON.") from exc
        try:
            message = data["choices"][0]["message"]
        except (KeyError, IndexError, TypeError) as exc:
            raise NanoGPTError("NanoGPT response did not contain a chat message.") from exc
        return {"message": message, "model": data.get("model", model)}
