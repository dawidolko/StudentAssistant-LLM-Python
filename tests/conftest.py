"""
Shared fixtures: the settings, the knowledge base and a fake LLM that returns prepared answers, embeds text into
small deterministic vectors and records the calls.
"""

import json

import pytest

from assistant.config import ROOT, load_settings
from assistant.knowledge import KnowledgeBase


class FakeLLM:
    def __init__(self, answers: list[str], settings):
        self.answers = list(answers)
        self.settings = settings
        self.calls: list[dict] = []

    def chat(self, messages, options=None, format=None, model=None):
        self.calls.append({"messages": messages, "format": format, "options": options})
        return self.answers.pop(0)

    def stream(self, messages, options=None):
        self.calls.append({"messages": messages})
        yield from self.answers.pop(0).split(" ")

    def look(self, image, prompt):
        return self.answers.pop(0)

    def embed(self, texts):
        return [[float(len(text) % 11 + 1), float(text.count("a") + 1), 1.0] for text in texts]


def reply(**overrides) -> str:
    base = {"answer": "Sesja trwa od 24 lutego do 2 marca [§3.2].", "sources": ["§3.2"], "supported": True}
    return json.dumps({**base, **overrides}, ensure_ascii=False)


@pytest.fixture
def settings():
    return load_settings(ROOT / "config.yaml")


@pytest.fixture
def knowledge():
    return KnowledgeBase.load(ROOT / "data" / "knowledge")


@pytest.fixture
def fake_llm(settings):
    return lambda *answers: FakeLLM(list(answers), settings)
