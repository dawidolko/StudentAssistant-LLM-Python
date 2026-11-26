"""
Thin client over the Ollama API: chat with optional options and JSON schema, streamed chat, a request with an image
and embeddings. keep_alive keeps a model loaded between the questions of one session; the Polish chat model is large,
so reloading it for every answer would cost several seconds each time.
"""

from pathlib import Path

import ollama

from assistant.config import Settings


class LLM:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.client = ollama.Client(host=settings.ollama_host, timeout=900)

    def models(self) -> list[str]:
        return sorted(model.model for model in self.client.list().models)

    def missing_models(self) -> list[str]:
        available = set(self.models())
        wanted = [self.settings.chat_model, self.settings.vision_model, self.settings.embed_model]
        return [name for name in wanted if name not in available and f"{name}:latest" not in available]

    def chat(
        self,
        messages: list[dict],
        options: dict | None = None,
        format: dict | str | None = None,
        model: str | None = None,
    ) -> str:
        response = self.client.chat(
            model=model or self.settings.chat_model,
            messages=messages,
            options=options if options is not None else self.settings.generation,
            format=format,
            keep_alive="30m",
        )
        return response.message.content

    def stream(self, messages: list[dict], options: dict | None = None):
        for part in self.client.chat(
            model=self.settings.chat_model,
            messages=messages,
            options=options if options is not None else self.settings.chat,
            stream=True,
            keep_alive="30m",
        ):
            yield part.message.content

    def look(self, image: Path | bytes, prompt: str) -> str:
        return self.chat(
            [{"role": "user", "content": prompt, "images": [image]}],
            options={**self.settings.generation, "num_predict": 600},
            model=self.settings.vision_model,
        )

    def embed(self, texts: list[str]) -> list[list[float]]:
        return list(self.client.embed(model=self.settings.embed_model, input=texts).embeddings)
