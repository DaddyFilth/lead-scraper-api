"""Simple in-memory rate limiter."""
import time
from collections import defaultdict


class RateLimiter:
    """Token bucket rate limiter per key."""

    def __init__(self, rate: float, burst: int = 1):
        self.rate = rate
        self.burst = burst
        self._last = defaultdict(float)
        self._tokens = defaultdict(float)

    def allow(self, key: str) -> bool:
        now = time.time()
        elapsed = now - self._last[key]
        self._tokens[key] = min(self._tokens[key] + elapsed * self.rate, self.burst)
        self._last[key] = now
        if self._tokens[key] >= 1.0:
            self._tokens[key] -= 1.0
            return True
        return False
