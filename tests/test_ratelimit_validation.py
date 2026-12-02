"""Client-side rate limiter, answer validation and per-system concurrency (offline)."""

from __future__ import annotations

import json

import httpx
import pytest

from jev_benchmark.ratelimit import RateLimiter
from jev_benchmark.systems import default_concurrency
from jev_benchmark.systems.decision import DecisionAnswer, normalize_answer
from jev_benchmark.systems.msdecision import MSDecisionClassifier, estimate_tokens
from jev_benchmark.tasks import Example, get_task


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    async def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


async def test_limiter_keeps_requests_per_minute():
    clock = FakeClock()
    limiter = RateLimiter(
        requests_per_minute=10, tokens_per_minute=None, safety=1.0, clock=clock, sleep=clock.sleep
    )
    for _ in range(10):
        await limiter.acquire(1)
    assert clock.sleeps == []  # the first 10 fit in the window
    await limiter.acquire(1)  # the 11th waits until the oldest leaves the 60 s window
    assert clock.sleeps and clock.now >= 60.0


async def test_limiter_keeps_tokens_per_minute_with_safety_margin():
    clock = FakeClock()
    limiter = RateLimiter(
        requests_per_minute=250, tokens_per_minute=10_000, safety=0.85, clock=clock, sleep=clock.sleep
    )
    assert limiter.tpm == 8_500 and limiter.rpm == 212
    await limiter.acquire(5_000)
    await limiter.acquire(3_000)
    assert clock.sleeps == []
    await limiter.acquire(1_000)  # 9,000 > 8,500: must wait for the window to free up
    assert clock.now >= 60.0


async def test_settle_raises_the_estimate_to_the_billed_tokens():
    clock = FakeClock()
    limiter = RateLimiter(None, 1_000, safety=1.0, clock=clock, sleep=clock.sleep)
    slot = await limiter.acquire(100)
    limiter.settle(slot, 900)  # the request actually cost 900 tokens
    await limiter.acquire(200)  # 900 + 200 > 1,000 -> waits
    assert clock.now >= 60.0
    limiter.settle(slot, 10)  # never lowered
    assert slot[1] == 900


async def test_disabled_limiter_never_waits():
    clock = FakeClock()
    limiter = RateLimiter(None, None, clock=clock, sleep=clock.sleep)
    for _ in range(1000):
        await limiter.acquire(10_000)
    assert not limiter.enabled and clock.sleeps == []


def test_estimate_tokens_is_conservative():
    body = {"model": "m", "state": {"x": "a" * 3000}, "questions": {}}
    assert estimate_tokens(body) >= 1000  # ~3 characters per token, rounded up with a margin


def test_normalize_choice_rejects_unknown_options():
    task = get_task("intent_routing")
    ok = normalize_answer(
        task, DecisionAnswer(probabilities={"card_arrival": 0.9, "zzz": 0.1}, choice="card_arrival")
    )
    assert ok.probabilities == {"card_arrival": 0.9}
    with pytest.raises(ValueError, match="not an option"):
        normalize_answer(task, DecisionAnswer(probabilities={"card_arrival": 1.0}, choice="zzz"))
    with pytest.raises(ValueError, match="unknown options"):
        normalize_answer(task, DecisionAnswer(probabilities={"a": 1.0}))


@pytest.mark.parametrize(
    "keys",
    [
        ["0", "1", "2", "3", "4"],
        ["0.0", "1.0", "2.0", "3.0", "4.0"],
        "descriptions",
    ],
)
def test_normalize_score_maps_level_keys(keys):
    task = get_task("output_quality")
    if keys == "descriptions":
        keys = list(task.labels.values())
    probs = dict(zip(keys, [0.1, 0.1, 0.2, 0.5, 0.1], strict=True))
    out = normalize_answer(task, DecisionAnswer(probabilities=probs, score=2.4))
    assert out.probabilities == pytest.approx({"0": 0.1, "1": 0.1, "2": 0.2, "3": 0.5, "4": 0.1})


def test_normalize_score_rejects_out_of_range_levels():
    with pytest.raises(ValueError, match="score level"):
        normalize_answer(get_task("output_quality"), DecisionAnswer(probabilities={"5": 1.0}))


def test_normalize_noul_maps_true_false_to_the_task_labels():
    task = get_task("meter_reading_dispute")
    out = normalize_answer(task, DecisionAnswer(probabilities={"true": 0.3, "false": 0.7}, choice="false"))
    assert out.probabilities == {"si": 0.3, "no": 0.7} and out.choice == "no"
    assert out.confidence == pytest.approx(0.4)
    with pytest.raises(ValueError, match="unknown keys"):
        normalize_answer(task, DecisionAnswer(probabilities={"maybe": 1.0}))


def test_default_concurrency():
    assert default_concurrency("msdecision") == default_concurrency("msdecision-perm@shuffled") == 3
    assert default_concurrency("gpt-5.4-none") == default_concurrency("jev") == 8


async def test_client_paces_requests_and_settles_billed_tokens():
    task = get_task("intent_routing")

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        probs = {name: (0.9 if name == "card_arrival" else 0.1 / 76) for name in task.label_names}
        answers = {
            qid: {"type": "choice", "choice": "card_arrival", "probabilities": probs}
            for qid in body["questions"]
        }
        return httpx.Response(200, json={"answers": answers, "usage": {"input_tokens": 50_000}})

    clf = MSDecisionClassifier(
        "https://res.services.ai.azure.com",
        "k",
        "dep",
        transport=httpx.MockTransport(handler),
        requests_per_minute=250,
        tokens_per_minute=100_000,
    )
    clock = FakeClock()
    clf.limiter._clock, clf.limiter._sleep = clock, clock.sleep
    example = Example(id="x", label="card_arrival", state={"customer_message": "where is my card"})
    await clf.classify(task, example)  # billed 50,000 tokens: window 50,000 / 85,000
    await clf.classify(task, example)  # estimate fits, then settles to 100,000
    assert clock.sleeps == []
    await clf.classify(task, example)  # over 85,000 -> waits for the window
    await clf.aclose()
    assert clock.now >= 60.0
    assert clf.describe()["client_rate_limit"] == {"requests_per_minute": 212, "tokens_per_minute": 85_000}
