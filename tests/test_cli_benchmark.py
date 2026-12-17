"""End-to-end orchestration of `jevbench benchmark` with fake systems and temporary folders.

No endpoint is called: `build_system` is replaced by fakes that answer instantly.
"""

from __future__ import annotations

import json

import pytest
from typer.testing import CliRunner

from jev_benchmark import cli, metrics, report, runner
from jev_benchmark.systems.base import Prediction
from jev_benchmark.tasks import TaskKind


class FakeSystem:
    def __init__(self, name: str, fail: bool = False) -> None:
        self.name, self.fail = name, fail
        base = name.partition("@")[0]
        self.order = name.partition("@")[2] or "canonical"
        self.perm = base.endswith("-perm")
        self.decision = base.startswith(("msdecision", "jev"))

    def supports(self, task) -> bool:
        if self.perm:
            return task.kind is TaskKind.CHOICE
        return self.order == "canonical" or task.kind is TaskKind.CHOICE

    async def classify(self, task, example):
        if self.fail:
            raise RuntimeError("deployment not found")
        probs = {k: (0.9 if k == example.label else 0.1 / (len(task.labels) - 1)) for k in task.label_names}
        return Prediction(
            task=task.name,
            system=self.name,
            example_id=example.id,
            gold=example.label,
            pred=example.label,
            p_pred=0.9,
            confidence=0.85,
            probabilities=probs if self.decision else None,
            expected_score=float(example.label) if task.kind is TaskKind.ORDINAL else None,
            latency_ms=100.0,
            input_tokens=1000,
            cost_usd=0.00004,
            model="fake",
            order="perm" if self.perm else self.order,
            extra={"agree": True} if self.perm else None,
        )

    def is_retryable(self, exc) -> bool:
        return False

    def describe(self) -> dict:
        return {"fake": True}

    async def aclose(self) -> None:
        return None


pytestmark = pytest.mark.filterwarnings("ignore::sklearn.exceptions.UndefinedMetricWarning")


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(metrics, "N_BOOT", 50)  # tiny fake data: keep the report fast
    monkeypatch.setattr(runner, "RESULTS_DIR", tmp_path / "results")
    monkeypatch.setattr(report, "RESULTS_DIR", tmp_path / "results")
    monkeypatch.setattr(report, "REPORTS_DIR", tmp_path / "reports")
    return tmp_path


def test_benchmark_runs_every_step(sandbox, monkeypatch):
    monkeypatch.setattr(cli, "build_system", lambda name, settings=None: FakeSystem(name))
    result = CliRunner().invoke(
        cli.app, ["benchmark", "--run-id", "t", "--limit", "3", "--decision-model", "msdecision"]
    )
    assert result.exit_code == 0, result.output
    results = sandbox / "results" / "t"
    # main + bias systems; option variants and -perm only on Choice scenarios
    assert (results / "intent_routing" / "msdecision@repeat.jsonl").exists()
    assert (results / "output_quality" / "msdecision.jsonl").exists()
    assert not (results / "output_quality" / "msdecision-perm.jsonl").exists()
    assert not (results / "output_quality" / "msdecision@shuffled.jsonl").exists()
    lines = (results / "intent_routing" / "gpt-5.4-mini-none.jsonl").read_text(encoding="utf-8").splitlines()
    assert len({json.loads(line)["example_id"] for line in lines}) == 3
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    assert [r["preset"] for r in manifest["runs"]] == ["main", "bias"]
    md = (sandbox / "reports" / "t" / "report.md").read_text(encoding="utf-8")
    assert "Microsoft-Decision-1" in md and "Bias di posizione" in md


def test_benchmark_stops_if_check_fails(sandbox, monkeypatch):
    monkeypatch.setattr(
        cli, "build_system", lambda name, settings=None: FakeSystem(name, fail=name == "msdecision")
    )
    result = CliRunner().invoke(
        cli.app, ["benchmark", "--run-id", "t", "--limit", "2", "--decision-model", "msdecision"]
    )
    assert result.exit_code == 1
    assert "nothing was run" in result.output
    assert not (sandbox / "results" / "t").exists()  # nothing spent


def test_slides_command_points_to_the_versioned_presentation():
    result = CliRunner().invoke(cli.app, ["slides", "--slide", "3", "--no-browser"])
    assert result.exit_code == 0, result.output
    assert cli.SLIDES_PATH.exists()
    assert "presentazione-system-one.html#3" in result.output.replace("\n", "")


def test_slides_full_opens_the_extended_presentation():
    result = CliRunner().invoke(cli.app, ["slides", "--full", "--no-browser"])
    assert result.exit_code == 0, result.output
    assert cli.FULL_SLIDES_PATH.exists()
    assert "index.html#1" in result.output.replace("\n", "")
