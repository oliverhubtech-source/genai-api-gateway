"""Token counting and per-provider cost estimation.

Word-count tokenization is a rough stand-in for a real tokenizer (tiktoken
and friends), but the accounting logic - price table per provider, cost
attached to every non-cached response - is the real thing being shown here.
"""

from __future__ import annotations

PRICE_PER_1K_TOKENS_USD = {
    "primary": 0.03,
    "fallback": 0.002,
}


def count_tokens(text: str) -> int:
    return len(text.split())


def estimate_cost_usd(provider: str, prompt: str, completion: str) -> float:
    tokens = count_tokens(prompt) + count_tokens(completion)
    price = PRICE_PER_1K_TOKENS_USD.get(provider, PRICE_PER_1K_TOKENS_USD["fallback"])
    return round(tokens / 1000 * price, 6)
