"""
The shapes the app works with. A RAG answer is a Pydantic model whose JSON schema is also passed to Ollama's
`format`, with the list of sources narrowed to the ids of the retrieved paragraphs, so the model cannot cite a
paragraph it was not shown. Answer is what every mode returns to the CLI and the web app.
"""

from pydantic import BaseModel, Field, field_validator


class GroundedReply(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)
    supported: bool

    @field_validator("sources")
    @classmethod
    def tidy_sources(cls, value: list[str]) -> list[str]:
        cleaned = []
        for item in value:
            item = item.strip().strip("[]")
            if item and not item.startswith("§"):
                item = f"§{item}"
            if item and item not in cleaned:
                cleaned.append(item)
        return cleaned


class Answer(BaseModel):
    question: str
    text: str
    mode: str
    model: str
    latency_s: float
    sources: list[str] = Field(default_factory=list)
    retrieved: list[str] = Field(default_factory=list)
    supported: bool = True
    note: str | None = None
    read_text: str | None = None


def reply_schema(allowed: list[str]) -> dict:
    schema = GroundedReply.model_json_schema()
    schema["properties"]["sources"] = {"type": "array", "items": {"type": "string", "enum": allowed}}
    schema["required"] = ["answer", "sources", "supported"]
    return schema
