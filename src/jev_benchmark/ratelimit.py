"""Client-side rate limiter: keep a deployment under its requests/minute and tokens/minute quota.

Microsoft-Decision-1 deployments have a fixed quota (1 request and 1,000 tokens per minute per capacity
unit). Throttling on the server side would only produce 429 responses and retries; pacing the requests
on the client keeps the run clean. The limiter uses a sliding 60-second window and a safety margin.
"""

from __future__ import annotations

import asyncio
import time
from collections import deque
from collections.abc import Awaitable, Callable

WINDOW_S = 60.0


class RateLimiter:
    def __init__(
        self,
        requests_per_minute: int | None,
        tokens_per_minute: int | None,
        safety: float = 0.85,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self.rpm = int(requests_per_minute * safety) if requests_per_minute else None
        self.tpm = int(tokens_per_minute * safety) if tokens_per_minute else None
        self._clock, self._sleep = clock, sleep
        self._events: deque[list[float]] = deque()  # [timestamp, tokens]
        self._lock = asyncio.Lock()

    @property
    def enabled(self) -> bool:
        return bool(self.rpm or self.tpm)

    def _prune(self, now: float) -> None:
        while self._events and now - self._events[0][0] >= WINDOW_S:
            self._events.popleft()

    async def acquire(self, tokens: int) -> list[float]:
        """Wait until a request of `tokens` fits in the window; returns a handle for `settle`."""
        if not self.enabled:
            return [self._clock(), float(tokens)]
        if self.tpm:
            tokens = min(tokens, self.tpm)  # a single request larger than the quota must still pass
        async with self._lock:  # FIFO: waiting requests keep their turn
            while True:
                now = self._clock()
                self._prune(now)
                used = sum(e[1] for e in self._events)
                fits_requests = not self.rpm or len(self._events) < self.rpm
                fits_tokens = not self.tpm or used + tokens <= self.tpm
                if fits_requests and fits_tokens:
                    event = [now, float(tokens)]
                    self._events.append(event)
                    return event
                await self._sleep(max(0.05, WINDOW_S - (now - self._events[0][0])))

    def settle(self, handle: list[float], actual_tokens: int) -> None:
        """Replace the estimate with the tokens actually billed, if higher (keeps the window honest)."""
        if actual_tokens > handle[1]:
            handle[1] = float(actual_tokens)
