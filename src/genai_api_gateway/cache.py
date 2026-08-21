"""Near-duplicate prompt cache using Jaccard similarity over tokens.

No embedding model is required, so the gateway keeps working with zero API
keys and zero network calls: this is a legitimate, if coarser, way to get
cache hits on paraphrased prompts. Swapping `_similarity` for real embedding
cosine similarity later is a like-for-like replacement - nothing in
`gateway.py` depends on how similarity is computed.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_TOKEN_RE = re.compile(r"[a-z0-9]+")


def _tokenize(text: str) -> set[str]:
    return set(_TOKEN_RE.findall(text.lower()))


def _similarity(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


@dataclass
class SemanticCache:
    threshold: float = 0.6
    _entries: list[tuple[set[str], str]] = field(default_factory=list)

    def get(self, prompt: str) -> tuple[str, float] | None:
        tokens = _tokenize(prompt)
        best_response: str | None = None
        best_score = 0.0
        for cached_tokens, response in self._entries:
            score = _similarity(tokens, cached_tokens)
            if score > best_score:
                best_score, best_response = score, response
        if best_response is not None and best_score >= self.threshold:
            return best_response, best_score
        return None

    def put(self, prompt: str, response: str) -> None:
        self._entries.append((_tokenize(prompt), response))

    def __len__(self) -> int:
        return len(self._entries)
