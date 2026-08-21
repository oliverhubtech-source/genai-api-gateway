import unittest

from genai_api_gateway.cost import count_tokens, estimate_cost_usd


class CostTest(unittest.TestCase):
    def test_count_tokens_is_whitespace_based(self):
        self.assertEqual(count_tokens("one two three"), 3)

    def test_primary_is_more_expensive_than_fallback_for_the_same_text(self):
        cost_primary = estimate_cost_usd("primary", "one two", "three four")
        cost_fallback = estimate_cost_usd("fallback", "one two", "three four")
        self.assertGreater(cost_primary, cost_fallback)

    def test_cost_scales_with_token_count(self):
        short = estimate_cost_usd("primary", "hi", "there")
        long = estimate_cost_usd("primary", "hi " * 100, "there")
        self.assertGreater(long, short)


if __name__ == "__main__":
    unittest.main()
