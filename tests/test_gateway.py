import unittest

from genai_api_gateway.cache import SemanticCache
from genai_api_gateway.gateway import Gateway, RateLimitExceeded
from genai_api_gateway.rate_limiter import TokenBucket


class GatewayTest(unittest.TestCase):
    def test_second_identical_call_is_served_from_cache(self):
        gateway = Gateway()
        first = gateway.complete("summarize invoice risk")
        second = gateway.complete("summarize invoice risk")
        self.assertFalse(first.cache_hit)
        self.assertTrue(second.cache_hit)
        self.assertEqual(second.cost_usd, 0.0)
        self.assertEqual(first.text, second.text)

    def test_outage_prompt_falls_back_to_the_secondary_provider(self):
        gateway = Gateway()
        result = gateway.complete("there is an outage right now")
        self.assertEqual(result.provider, "fallback")

    def test_rate_limit_is_enforced(self):
        clock = {"t": 0.0}
        gateway = Gateway(rate_limiter=TokenBucket(capacity=1, refill_per_second=0.0, clock=lambda: clock["t"]))
        gateway.complete("first prompt")
        with self.assertRaises(RateLimitExceeded):
            gateway.complete("a completely different second prompt")

    def test_cache_hit_bypasses_the_rate_limiter(self):
        clock = {"t": 0.0}
        bucket = TokenBucket(capacity=1, refill_per_second=0.0, clock=lambda: clock["t"])
        cache = SemanticCache()
        cache.put("summarize invoice risk", "cached answer")
        gateway = Gateway(rate_limiter=bucket, cache=cache)
        result = gateway.complete("summarize invoice risk")
        self.assertTrue(result.cache_hit)
        # the bucket was never touched, so a fresh prompt can still go through once
        second = gateway.complete("a totally different prompt")
        self.assertFalse(second.cache_hit)


if __name__ == "__main__":
    unittest.main()
