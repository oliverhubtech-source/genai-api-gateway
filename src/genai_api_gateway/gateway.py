"""Gateway orchestration: cache -> rate limit -> primary provider -> fallback -> cost."""

from __future__ import annotations

import time
from dataclasses import dataclass

from .cache import SemanticCache
from .cost import estimate_cost_usd
from .providers import ProviderError, fallback_provider, primary_provider
from .rate_limiter import TokenBucket


class RateLimitExceeded(RuntimeError):
    pass


@dataclass
class GatewayResponse:
    text: str
    provider: str
    cache_hit: bool
    cost_usd: float
    latency_ms: float


class Gateway:
    def __init__(
        self,
        rate_limiter: TokenBucket | None = None,
        cache: SemanticCache | None = None,
    ) -> None:
        self.rate_limiter = rate_limiter or TokenBucket(capacity=5, refill_per_second=1.0)
        self.cache = cache or SemanticCache()

    def complete(self, prompt: str) -> GatewayResponse:
        started = time.perf_counter()

        cached = self.cache.get(prompt)
        if cached is not None:
            text, _similarity = cached
            return GatewayResponse(
                text=text,
                provider="cache",
                cache_hit=True,
                cost_usd=0.0,
                latency_ms=round((time.perf_counter() - started) * 1000, 3),
            )

        if not self.rate_limiter.allow():
            raise RateLimitExceeded("Rate limit exceeded; try again shortly.")

        try:
            text = primary_provider(prompt)
            provider = "primary"
        except ProviderError:
            text = fallback_provider(prompt)
            provider = "fallback"

        cost = estimate_cost_usd(provider, prompt, text)
        self.cache.put(prompt, text)
        return GatewayResponse(
            text=text,
            provider=provider,
            cache_hit=False,
            cost_usd=cost,
            latency_ms=round((time.perf_counter() - started) * 1000, 3),
        )
