"""
Assistant: the one entry point used by the CLI, the web app and the scripts, so every interface gives the same
answer for the same question. The knowledge base and the retriever are built on first use.
"""

from functools import cached_property
from pathlib import Path

from assistant.config import Settings, settings
from assistant.knowledge import KnowledgeBase
from assistant.llm import LLM
from assistant.rag import ask_grounded, ask_plain
from assistant.retrieval import Retriever
from assistant.schema import Answer
from assistant.vision import ask_about_image

MODES = ("rag", "plain")


class Assistant:
    def __init__(self, config: Settings | None = None):
        self.settings = config or settings()
        self.llm = LLM(self.settings)

    @cached_property
    def knowledge(self) -> KnowledgeBase:
        return KnowledgeBase.load(self.settings.path("knowledge"))

    @cached_property
    def retriever(self) -> Retriever:
        dense = self.llm if self.settings.retrieval.get("use_embeddings", True) else None
        return Retriever(self.knowledge.paragraphs, dense, self.settings.retrieval.get("rrf_k", 60))

    def ask(self, question: str, mode: str = "rag") -> Answer:
        if mode == "plain":
            return ask_plain(self.llm, question)
        options = self.settings.retrieval
        return ask_grounded(
            self.llm, self.retriever, question, top_k=options.get("top_k", 4), method=options.get("method", "hybrid")
        )

    def image(self, image: Path | bytes, question: str) -> Answer:
        return ask_about_image(self.llm, image, question)
