"""Local semantic-style similarity used by the conflict and trigger engines.

The default backend is a dependency-free TF-IDF cosine model with light
synonym expansion. If ``sentence-transformers`` is installed and
``SKILLGUARD_EMBEDDINGS=1`` is set, real embeddings are used instead.
"""

from __future__ import annotations

import logging
import math
import os
import re
from collections import Counter
from typing import Protocol

logger = logging.getLogger(__name__)

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "but", "by",
    "can", "could", "did", "do", "does", "for", "from", "had", "has", "have",
    "how", "if", "in", "into", "is", "it", "its", "may", "might", "must",
    "not", "of", "on", "or", "our", "should", "so", "than", "that", "the",
    "their", "them", "then", "there", "these", "they", "this", "those", "to",
    "use", "used", "using", "was", "we", "were", "what", "when", "where",
    "which", "who", "will", "with", "would", "you", "your", "skill", "skills",
    "agent", "agents", "file", "files", "task", "tasks", "work", "works",
}

#: Groups of words treated as the same concept before vectorization.
SYNONYMS: dict[str, str] = {
    "formatting": "format", "formatted": "format", "formatter": "format",
    "styling": "style", "styled": "style",
    "compact": "minimal", "strip": "minimal", "trim": "minimal", "concise": "minimal",
    "verbose": "detailed", "elaborate": "detailed", "expand": "detailed",
    "documentation": "docs", "document": "docs", "documents": "docs",
    "testing": "test", "tests": "test", "tested": "test", "pytest": "test",
    "deploying": "deploy", "deployment": "deploy", "release": "deploy", "ship": "deploy",
    "reviewing": "review", "reviewed": "review", "audit": "review", "auditing": "review",
    "security": "secure", "securing": "secure", "vulnerability": "secure",
    "generate": "create", "generating": "create", "creation": "create",
    "search": "find", "searching": "find", "locate": "find",
    "analyze": "analyse", "analyzing": "analyse", "analysis": "analyse",
    "summarize": "summary", "summarizing": "summary", "summaries": "summary",
    "write": "author", "writing": "author", "writer": "author",
    "diagram": "chart", "diagrams": "chart", "graph": "chart",
    "image": "picture", "images": "picture", "photo": "picture",
    "video": "clip", "videos": "clip",
}

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_+-]{1,}")
SUFFIXES = ("ing", "edly", "ed", "es", "s")


def _stem(token: str) -> str:
    if token in SYNONYMS:
        return SYNONYMS[token]
    for suffix in SUFFIXES:
        if len(token) > len(suffix) + 3 and token.endswith(suffix):
            token = token[: -len(suffix)]
            break
    return SYNONYMS.get(token, token)


def tokenize(text: str) -> list[str]:
    """Lowercase, stem, expand synonyms, and drop stopwords."""
    tokens: list[str] = []
    for raw in TOKEN_RE.findall(text.lower()):
        if raw in STOPWORDS:
            continue
        token = _stem(raw)
        if token and token not in STOPWORDS:
            tokens.append(token)
    return tokens


def keywords(text: str) -> set[str]:
    """Return the canonical keyword set for a piece of text."""
    return set(tokenize(text))


def shared_keywords(a: set[str], b: set[str], limit: int = 8) -> list[str]:
    return sorted(a & b)[:limit]


class SimilarityModel(Protocol):
    """Minimal interface shared by the TF-IDF and embedding backends."""

    def cosine(self, i: int, j: int) -> float: ...

    def similarity_to_text(self, index: int, text: str) -> float: ...


class TfidfModel:
    """TF-IDF cosine model with synonym-expanded tokens."""

    def __init__(self, documents: list[str]) -> None:
        self.token_sets = [keywords(doc) for doc in documents]
        self._tokens = [tokenize(doc) for doc in documents]
        self._doc_count = len(documents)
        document_frequency: Counter[str] = Counter()
        for tokens in self.token_sets:
            document_frequency.update(tokens)
        self._idf = {
            token: math.log((1 + self._doc_count) / (1 + frequency)) + 1.0
            for token, frequency in document_frequency.items()
        }
        self._vectors = [self._vector(tokens) for tokens in self._tokens]

    def _vector(self, tokens: list[str]) -> dict[str, float]:
        if not tokens:
            return {}
        counts = Counter(tokens)
        length = float(len(tokens))
        vector = {
            token: (count / length) * self._idf.get(token, 1.0)
            for token, count in counts.items()
        }
        norm = math.sqrt(sum(value * value for value in vector.values()))
        if norm == 0:
            return {}
        return {token: value / norm for token, value in vector.items()}

    @staticmethod
    def _dot(a: dict[str, float], b: dict[str, float]) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(value * b.get(token, 0.0) for token, value in a.items())

    def cosine(self, i: int, j: int) -> float:
        if i == j:
            return 1.0 if self._vectors[i] else 0.0
        return max(0.0, min(1.0, self._dot(self._vectors[i], self._vectors[j])))

    def similarity_to_text(self, index: int, text: str) -> float:
        vector = self._vector(tokenize(text))
        return max(0.0, min(1.0, self._dot(self._vectors[index], vector)))

    def shared_keywords(self, i: int, j: int, limit: int = 8) -> list[str]:
        return shared_keywords(self.token_sets[i], self.token_sets[j], limit=limit)


class EmbeddingModel:
    """Optional sentence-transformers backend for higher-quality semantics."""

    def __init__(self, documents: list[str], model_name: str) -> None:
        from sentence_transformers import SentenceTransformer  # type: ignore[import-not-found]

        self._model = SentenceTransformer(model_name)
        self._vectors = [
            [float(value) for value in vector]
            for vector in self._model.encode(documents, normalize_embeddings=True)
        ]
        self.token_sets = [keywords(doc) for doc in documents]

    @staticmethod
    def _dot(a: list[float], b: list[float]) -> float:
        return sum(x * y for x, y in zip(a, b, strict=False))

    def cosine(self, i: int, j: int) -> float:
        if i == j:
            return 1.0
        return max(0.0, min(1.0, self._dot(self._vectors[i], self._vectors[j])))

    def similarity_to_text(self, index: int, text: str) -> float:
        vector = self._model.encode([text], normalize_embeddings=True)[0]
        return max(0.0, min(1.0, self._dot(self._vectors[index], [float(v) for v in vector])))

    def shared_keywords(self, i: int, j: int, limit: int = 8) -> list[str]:
        return shared_keywords(self.token_sets[i], self.token_sets[j], limit=limit)


def build_model(documents: list[str]) -> SimilarityModel:
    """Build the best available similarity model.

    Real embeddings are opt-in so the default install stays lightweight and
    deterministic. Any failure falls back to TF-IDF.
    """

    if os.environ.get("SKILLGUARD_EMBEDDINGS") == "1" and documents:
        try:
            return EmbeddingModel(
                documents,
                os.environ.get("SKILLGUARD_EMBEDDING_MODEL", "all-MiniLM-L6-v2"),
            )
        except Exception as exc:  # pragma: no cover - depends on optional install
            logger.debug("Falling back to TF-IDF similarity: %s", exc)
    return TfidfModel(documents)
