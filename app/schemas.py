"""Small request and response models used by the chat endpoint."""

from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("message")
    @classmethod
    def message_must_contain_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message cannot be blank.")
        return value.strip()


class ChatResponse(BaseModel):
    answer: str
    tool_calls: list[str] = Field(default_factory=list)
    model: str
