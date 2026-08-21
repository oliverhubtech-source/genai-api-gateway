import unittest

from genai_api_gateway.cache import SemanticCache


class SemanticCacheTest(unittest.TestCase):
    def test_exact_repeat_is_a_hit(self):
        cache = SemanticCache()
        cache.put("summarize invoice risk", "the answer")
        hit = cache.get("summarize invoice risk")
        self.assertEqual(hit, ("the answer", 1.0))

    def test_near_paraphrase_above_threshold_is_a_hit(self):
        cache = SemanticCache(threshold=0.5)
        cache.put("summarize the risk in this invoice", "the answer")
        hit = cache.get("summarize invoice risk")
        self.assertIsNotNone(hit)

    def test_unrelated_prompt_is_a_miss(self):
        cache = SemanticCache()
        cache.put("summarize invoice risk", "the answer")
        self.assertIsNone(cache.get("what is the weather today"))

    def test_len_tracks_number_of_entries(self):
        cache = SemanticCache()
        cache.put("a", "1")
        cache.put("b", "2")
        self.assertEqual(len(cache), 2)


if __name__ == "__main__":
    unittest.main()
