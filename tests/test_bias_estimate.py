"""Position-bias analysis on synthetic answers and the offline cost estimator."""

from __future__ import annotations

import pandas as pd
import pytest

from jev_benchmark import bias as B
from jev_benchmark import estimate as E
from jev_benchmark.config import GPT54_PRICING, JEV_PRICING, MS_DECISION_PRICING
from jev_benchmark.tasks import get_task
from jev_benchmark.tasks.base import Task, TaskKind

TOY = Task(
    name="toy",
    title="toy",
    kind=TaskKind.CHOICE,
    instructions="Pick one",
    labels={name: f"option {name}" for name in "abcdefgh"},
    dataset="synthetic",
)


def _biased_answers(order: str) -> pd.DataFrame:
    """Every other example the system picks whatever is listed first (p 0.4), else the gold (p 0.9)."""
    rows = []
    for i in range(80):
        ex_id, gold = f"toy-{i}", "abcdefgh"[i % 8]
        first = next(iter(TOY.ordered_labels(order, ex_id)))
        pred, p = (first, 0.4) if i % 2 == 0 else (gold, 0.9)
        rows.append(
            {
                "example_id": ex_id,
                "gold": gold,
                "pred": pred,
                "ok": True,
                "correct": pred == gold,
                "p_pred": p,
                "probabilities": None,
            }
        )
    return pd.DataFrame(rows)


def test_position_bias_is_detected():
    res = B.analyse(TOY, {o: _biased_answers(o) for o in ("canonical", "reversed", "shuffled")})
    shuffled = res["orders"]["shuffled"]
    assert shuffled["gold_first"] < 0.25 < shuffled["pred_first"]  # first position over-selected
    assert shuffled["pred_deciles"][0] > shuffled["gold_deciles"][0]
    assert res["consistency"] < 1 and res["flips"]["n"] > 0
    assert res["flips"]["median_p_flip"] < res["flips"]["median_p_stable"]
    assert res["flips"]["auroc_low_p_flags_flip"] > 0.5  # low probability flags unstable answers


def test_unbiased_system_is_consistent():
    def perfect(order: str) -> pd.DataFrame:
        df = _biased_answers(order)
        df["pred"], df["correct"], df["p_pred"] = df["gold"], True, 0.95
        return df

    res = B.analyse(TOY, {o: perfect(o) for o in ("canonical", "reversed", "shuffled")})
    assert res["consistency"] == 1.0 and res["flips"]["n"] == 0
    assert all(o["accuracy"] == 1.0 for o in res["orders"].values())


def test_estimate_model_without_measurements(tmp_path):
    one = lambda text: 1  # noqa: E731 - every rendered string counts as one token
    rows = E.estimate(
        ["jev", "jev-perm", "gpt-5.4-none"], [get_task("intent_routing")], run_id="_none", count=one
    )
    by = {r.system: r for r in rows}
    assert by["jev"].pending == 500 and by["jev"].input_tokens == 3  # state + instructions + options
    assert by["jev-perm"].input_tokens == 7  # state + 3 x (instructions + options)
    assert by["jev"].usd == pytest.approx(500 * JEV_PRICING.cost(3, 0))
    llm = by["gpt-5.4-none"]
    assert llm.input_tokens == 2 + 1 + E.MESSAGE_OVERHEAD_TOKENS  # prompt + schema, state, overhead
    assert llm.output_tokens == 18 and llm.output_basis == "default"
    assert llm.usd == pytest.approx(500 * GPT54_PRICING.cost(15, 18))


def test_estimate_cache_model():
    big = lambda text: 2000  # noqa: E731
    task = get_task("intent_routing")
    canonical, shuffled = E.estimate(
        ["gpt-5.4-none", "gpt-5.4-none@shuffled"], [task], run_id="_none", count=big
    )
    assert canonical.cached_tokens == (4000 // 128) * 128  # prompt + schema prefix, 128-token blocks
    assert shuffled.cached_tokens == 0  # a different option order per example breaks the cache
    assert shuffled.usd > canonical.usd


def test_estimate_skips_unsupported_combinations():
    rows = E.estimate(["jev@reversed", "jev-perm"], [get_task("output_quality")], run_id="_none", count=len)
    assert rows == []


def test_repeat_run_sets_the_noise_floor():
    variants = {o: _biased_answers(o) for o in ("canonical", "reversed", "shuffled")}
    repeat = _biased_answers("canonical").copy()
    repeat.loc[:3, "pred"] = "zzz"  # 4 of 80 answers change between two identical calls -> 5% noise
    repeat["correct"] = repeat["pred"] == repeat["gold"]
    res = B.analyse(TOY, {**variants, "repeat": repeat})
    assert res["noise"]["flip_rate"] == pytest.approx(0.05)
    assert res["noise"]["expected_inconsistency"] == pytest.approx(1 - 0.95**2)
    # inconsistency across the 3 orders minus what noise alone explains
    assert res["noise"]["excess_inconsistency"] == pytest.approx((1 - res["consistency"]) - (1 - 0.95**2))
    assert "repeat" in res["mcnemar_vs_canonical"] and res["orders"]["repeat"]["n"] == 80


def test_estimate_microsoft_decision_and_throughput():
    one = lambda text: 1  # noqa: E731
    rows = E.estimate(
        ["msdecision", "msdecision-perm", "msdecision@repeat"],
        [get_task("intent_routing")],
        run_id="_none",
        count=one,
    )
    by = {r.system: r for r in rows}
    assert by["msdecision"].provider == "Foundry · Microsoft-Decision-1"
    assert by["msdecision"].input_tokens == 3 and by["msdecision-perm"].input_tokens == 7
    assert by["msdecision"].usd == pytest.approx(500 * MS_DECISION_PRICING.cost(3, 0))
    # 1,500 requests of 3-7 tokens: the request limit binds (1 request/min per capacity unit)
    assert E.ms_decision_minutes(rows, capacity=10) == pytest.approx(1500 / 10)
    big = E.estimate(["msdecision"], [get_task("intent_routing")], run_id="_none", count=lambda t: 2000)
    # 500 requests x 6,000 tokens: the token limit binds (1,000 tokens/min per unit)
    assert E.ms_decision_minutes(big, capacity=50) == pytest.approx(500 * 6000 / (50 * 1000))
    assert E.ms_decision_minutes(rows, capacity=0) is None


async def test_runner_honours_retry_after(monkeypatch):
    from jev_benchmark import runner
    from jev_benchmark.systems.msdecision import DecisionAPIError

    sleeps: list[float] = []

    async def fake_sleep(seconds):
        sleeps.append(seconds)

    class Flaky:
        name = "flaky"
        calls = 0

        async def classify(self, task, example):
            self.calls += 1
            if self.calls == 1:
                raise DecisionAPIError(429, "slow down", retry_after=20.0)
            from jev_benchmark.systems.base import Prediction

            return Prediction(
                task=task.name,
                system=self.name,
                example_id=example.id,
                gold=example.label,
                pred=example.label,
            )

        def is_retryable(self, exc):
            return True

        def retry_after(self, exc):
            return exc.retry_after

    monkeypatch.setattr(runner.asyncio, "sleep", fake_sleep)
    task = get_task("intent_routing")
    ex = task.load(limit=1)[0]
    pred = await runner._attempts(Flaky(), task, ex, max_attempts=3)
    assert pred.ok and pred.attempts == 2 and sleeps and sleeps[0] >= 20.0
