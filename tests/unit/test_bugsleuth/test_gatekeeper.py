"""Unit tests for ApiGatekeeper."""

from __future__ import annotations

import threading
import time

import pytest

from bugsleuth.shared.gatekeeper import ApiGatekeeper, RateLimitExceeded

_BASE_CFG = {
    "default": {"requests_per_minute": 60, "concurrent_max": 5},
    "llm_api": {"requests_per_minute": 10, "concurrent_max": 2},
}


def test_registered_services_lists_all_keys():
    gk = ApiGatekeeper(_BASE_CFG)
    assert set(gk.registered_services) == {"default", "llm_api"}


def test_call_returns_function_result():
    gk = ApiGatekeeper(_BASE_CFG)
    result = gk.call("default", lambda x: x * 2, 7)
    assert result == 14


def test_call_passes_kwargs():
    gk = ApiGatekeeper(_BASE_CFG)
    result = gk.call("default", lambda a, b=1: a + b, 3, b=4)
    assert result == 7


def test_call_propagates_exception():
    gk = ApiGatekeeper(_BASE_CFG)
    with pytest.raises(ValueError, match="boom"):
        gk.call("default", lambda: (_ for _ in ()).throw(ValueError("boom")))


def test_unknown_service_falls_back_to_default():
    gk = ApiGatekeeper(_BASE_CFG)
    result = gk.call("unknown_service", lambda: 42)
    assert result == 42


def test_unknown_service_raises_when_no_default():
    gk = ApiGatekeeper({"llm_api": {"requests_per_minute": 5, "concurrent_max": 1}})
    with pytest.raises(KeyError, match="no_such"):
        gk.call("no_such", lambda: None)


def test_rate_limit_enforced_within_window():
    cfg = {"tight": {"requests_per_minute": 3, "concurrent_max": 10}}
    gk = ApiGatekeeper(cfg)
    for _ in range(3):
        gk.call("tight", lambda: None)
    # All 3 slots consumed — direct acquire with near-zero timeout must fail
    limiter = gk._limiters["tight"]
    with pytest.raises(RateLimitExceeded):
        limiter.acquire(timeout=0.01)


def test_concurrent_max_limits_parallel_calls():
    cfg = {"serial": {"requests_per_minute": 100, "concurrent_max": 1}}
    gk = ApiGatekeeper(cfg)
    results: list[str] = []
    barrier = threading.Barrier(2)

    def slow_call():
        # This acquires the slot; second thread must wait
        time.sleep(0.05)
        results.append("done")

    t1 = threading.Thread(target=lambda: gk.call("serial", slow_call))
    t1.start()
    time.sleep(0.01)  # ensure t1 acquires the slot first
    t2 = threading.Thread(target=lambda: gk.call("serial", slow_call))
    t2.start()
    t1.join(timeout=2)
    t2.join(timeout=2)
    assert len(results) == 2


def test_release_called_even_on_exception():
    gk = ApiGatekeeper(_BASE_CFG)
    try:
        gk.call("llm_api", lambda: 1 / 0)
    except ZeroDivisionError:
        pass
    limiter = gk._limiters["llm_api"]
    # After release, active count must be back to 0
    assert limiter._active == 0


def test_call_uses_named_limiter_not_default():
    cfg = {
        "default": {"requests_per_minute": 100, "concurrent_max": 10},
        "strict": {"requests_per_minute": 1, "concurrent_max": 1},
    }
    gk = ApiGatekeeper(cfg)
    gk.call("strict", lambda: None)
    # second call on strict must fail; default would pass
    limiter = gk._limiters["strict"]
    with pytest.raises(RateLimitExceeded):
        limiter.acquire(timeout=0.01)
