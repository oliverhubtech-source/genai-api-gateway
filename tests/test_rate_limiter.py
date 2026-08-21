import unittest

from genai_api_gateway.rate_limiter import TokenBucket


class TokenBucketTest(unittest.TestCase):
    def test_allows_up_to_capacity_then_denies(self):
        clock = {"t": 0.0}
        bucket = TokenBucket(capacity=2, refill_per_second=0.0, clock=lambda: clock["t"])
        self.assertTrue(bucket.allow())
        self.assertTrue(bucket.allow())
        self.assertFalse(bucket.allow())

    def test_refills_over_time(self):
        clock = {"t": 0.0}
        bucket = TokenBucket(capacity=1, refill_per_second=1.0, clock=lambda: clock["t"])
        self.assertTrue(bucket.allow())
        self.assertFalse(bucket.allow())
        clock["t"] = 1.0
        self.assertTrue(bucket.allow())

    def test_never_refills_above_capacity(self):
        clock = {"t": 0.0}
        bucket = TokenBucket(capacity=2, refill_per_second=10.0, clock=lambda: clock["t"])
        bucket.allow()
        clock["t"] = 100.0
        self.assertTrue(bucket.allow())
        self.assertTrue(bucket.allow())
        self.assertFalse(bucket.allow())


if __name__ == "__main__":
    unittest.main()
