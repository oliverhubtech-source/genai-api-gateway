"""Deterministic local stand-ins for real LLM providers.

They exist so the gateway's rate limiting / fallback / caching logic can be
exercised and tested without a network call or an API key. Swapping either
function for a real HTTP call to an actual provider does not change
anything in `gateway.py` - it only ever sees "a string came back, or
`ProviderError` was raised".
"""

from __future__ import annotations


class ProviderError(RuntimeError):
    """Raised when a provider cannot serve the request."""


def primary_provider(prompt: str) -> str:
    if "outage" in prompt.lower():
        raise ProviderError("primary provider is down")
    return f"(primary) answer for: {prompt}"


def fallback_provider(prompt: str) -> str:
    return f"(fallback) answer for: {prompt}"
