"""
Search over the paragraphs of the university documents: BM25 on normalised five-letter stems (a crude stemmer that
still joins Polish word forms such as "stypendium" and "stypendia"), dense search with the multilingual bge-m3
embeddings, and Reciprocal Rank Fusion of both. The paragraph vectors are computed once per process.
"""

import re
import unicodedata

import numpy as np
from rank_bm25 import BM25Okapi

from assistant.knowledge import Paragraph
from assistant.llm import LLM

WORD = re.compile(r"[a-z0-9]+")
STEM = 5
METHODS = ("bm25", "dense", "hybrid")


def normalise(text: str) -> str:
    text = text.lower().replace("ł", "l")
    return "".join(char for char in unicodedata.normalize("NFKD", text) if not unicodedata.combining(char))


def tokens(text: str) -> list[str]:
    return [word[:STEM] for word in WORD.findall(normalise(text)) if len(word) > 1]


def rrf(rankings: list[list[int]], k: int = 60) -> list[int]:
    scores: dict[int, float] = {}
    for ranking in rankings:
        for position, index in enumerate(ranking):
            scores[index] = scores.get(index, 0.0) + 1.0 / (k + position + 1)
    return sorted(scores, key=scores.get, reverse=True)


def unit(matrix: np.ndarray) -> np.ndarray:
    return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)


class Retriever:
    def __init__(self, paragraphs: list[Paragraph], llm: LLM | None = None, rrf_k: int = 60):
        self.paragraphs = paragraphs
        self.llm = llm
        self.rrf_k = rrf_k
        self.bm25 = BM25Okapi([tokens(f"{p.title} {p.text}") for p in paragraphs])
        self._vectors: np.ndarray | None = None

    def vectors(self) -> np.ndarray:
        if self._vectors is None:
            self._vectors = unit(np.array(self.llm.embed([f"{p.title}. {p.text}" for p in self.paragraphs])))
        return self._vectors

    def bm25_ranking(self, query: str) -> list[int]:
        return list(np.argsort(-self.bm25.get_scores(tokens(query)), kind="stable"))

    def dense_ranking(self, query: str) -> list[int]:
        query_vector = unit(np.array(self.llm.embed([query])))[0]
        return list(np.argsort(-(self.vectors() @ query_vector), kind="stable"))

    def ranking(self, query: str, method: str = "hybrid") -> list[int]:
        if method == "bm25" or self.llm is None:
            return self.bm25_ranking(query)
        if method == "dense":
            return self.dense_ranking(query)
        return rrf([self.bm25_ranking(query), self.dense_ranking(query)], self.rrf_k)

    def search(self, query: str, top_k: int = 4, method: str = "hybrid") -> list[Paragraph]:
        return [self.paragraphs[index] for index in self.ranking(query, method)[:top_k]]
