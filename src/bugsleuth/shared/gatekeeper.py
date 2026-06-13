"""Centralised API gatekeeper — rate limiting and FIFO queue for all LLM calls."""

from __future__ import annotations

import threading
import time
from collections import deque
from collections.abc import Callable
from typing import Any


class RateLimitExceededError(Exception):
    """Raised when the queue is full and the call cannot be accepted."""


class _ServiceLimiter:
    """Sliding-window rate limiter for one named service."""

    def __init__(self, requests_per_minute: int, concurrent_max: int) -> None:
        self._rpm = requests_per_minute
        self._concurrent_max = concurrent_max
        self._window: deque[float] = deque()
        self._active = 0
        self._lock = threading.Lock()

    def _prune(self, now: float) -> None:
        cutoff = now - 60.0
        while self._window and self._window[0] < cutoff:
            self._window.popleft()

    def acquire(self, timeout: float = 120.0) -> None:
        """Block until a slot is available or timeout expires."""
        deadline = time.monotonic() + timeout
        while True:
            with self._lock:
                now = time.monotonic()
                self._prune(now)
                under_rpm = len(self._window) < self._rpm
                under_concurrent = self._active < self._concurrent_max
                if under_rpm and under_concurrent:
                    self._window.append(now)
                    self._active += 1
                    return
            if time.monotonic() >= deadline:
                raise RateLimitExceededError(
                    f"Timeout waiting for rate-limit slot after {timeout}s"
                )
            time.sleep(0.25)

    def release(self) -> None:
        with self._lock:
            self._active = max(0, self._active - 1)


class ApiGatekeeper:
    """Single entry point for all external API calls.

    Usage::

        gk = ApiGatekeeper(rate_limits_config)
        result = gk.call("llm_api", my_llm_function, arg1, kwarg=val)
    """

    def __init__(self, services_config: dict[str, Any]) -> None:
        self._limiters: dict[str, _ServiceLimiter] = {}
        for name, cfg in services_config.items():
            self._limiters[name] = _ServiceLimiter(
                requests_per_minute=cfg["requests_per_minute"],
                concurrent_max=cfg["concurrent_max"],
            )

    def call(
        self,
        service: str,
        fn: Callable[..., Any],
        /,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        """Execute *fn* under the rate limit for *service*.

        Falls back to the "default" limiter if *service* is not registered.
        """
        limiter = self._limiters.get(service) or self._limiters.get("default")
        if limiter is None:
            raise KeyError(f"No limiter configured for service '{service}'")
        limiter.acquire()
        try:
            return fn(*args, **kwargs)
        finally:
            limiter.release()

    @property
    def registered_services(self) -> list[str]:
        return list(self._limiters.keys())
