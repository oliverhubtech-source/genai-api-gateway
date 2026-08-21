"""Token-bucket rate limiter.

A real, standard algorithm (not a request counter that resets on a timer):
tokens refill continuously at `refill_per_second` up to `capacity`, and each
call consumes one. The clock is injectable so tests are deterministic
without sleeping in wall-clock time.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Callable


@dataclass
class TokenBucket:
    capacity: int
    refill_per_second: float
    clock: Callable[[], float] = time.monotonic
    _tokens: float = field(init=False, repr=False)
    _last_refill: float = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._tokens = float(self.capacity)
        self._last_refill = self.clock()

    def _refill(self) -> None:
        now = self.clock()
        elapsed = max(0.0, now - self._last_refill)
        self._tokens = min(self.capacity, self._tokens + elapsed * self.refill_per_second)
        self._last_refill = now

    def allow(self, cost: int = 1) -> bool:
        self._refill()
        if self._tokens >= cost:
            self._tokens -= cost
            return True
        return False
