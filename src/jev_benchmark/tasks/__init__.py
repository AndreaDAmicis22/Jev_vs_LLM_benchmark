"""Registry of the benchmark scenarios."""

from __future__ import annotations

from collections.abc import Callable
from types import ModuleType

from jev_benchmark.tasks import (
    answer_verification,
    complaint_urgency,
    gas_pec_routing,
    intent_routing,
    intent_routing_it,
    it_ticket_triage,
    meter_reading_dispute,
    output_quality,
    workflow_next_step,
)
from jev_benchmark.tasks.base import ORDERS, VARIANTS, Example, Task, TaskKind

# "main": the benchmark on public datasets (S1-S5, 500 examples each), run "main". "business": the
# business scenarios BS1-BS4, decisions of a gas distributor on synthetic, hand-written data, run
# separately (run "business") so that the two analyses and their reports stay apart. Each suite covers
# the three primitives of the decision models: Choice, Score and the yes/no Noul.
SUITES: dict[str, tuple[ModuleType, ...]] = {
    "main": (intent_routing, workflow_next_step, output_quality, intent_routing_it, answer_verification),
    "business": (gas_pec_routing, it_ticket_triage, meter_reading_dispute, complaint_urgency),
}

_MODULES: dict[str, ModuleType] = {m.TASK.name: m for suite in SUITES.values() for m in suite}

TASKS: dict[str, Task] = {name: m.TASK for name, m in _MODULES.items()}

# Examples per public scenario (benchmark v2; S5 added later with the same size). v1 used 308 / 300 / 300.
BENCHMARK_SIZE = 500


def get_task(name: str) -> Task:
    try:
        return TASKS[name]
    except KeyError:
        raise KeyError(f"Unknown task {name!r}. Available: {', '.join(TASKS)}") from None


def get_preparer(name: str) -> Callable[..., list[Example]]:
    get_task(name)
    return _MODULES[name].prepare


def suite_tasks(suite: str) -> list[Task]:
    return [m.TASK for m in SUITES[suite]]


def resolve_tasks(spec: str) -> list[Task]:
    """`"all"` (the main benchmark, S1-S5), `"business"` (BS1-BS4), `"choice"` (the Choice scenarios of
    the main benchmark, used by the position-bias study) or comma separated names."""
    key = spec.strip().lower()
    if key in ("all", "main"):
        return suite_tasks("main")
    if key in SUITES:
        return suite_tasks(key)
    if key == "choice":
        return [t for t in suite_tasks("main") if t.kind is TaskKind.CHOICE]
    return [get_task(name.strip()) for name in spec.split(",") if name.strip()]


__all__ = [
    "BENCHMARK_SIZE",
    "ORDERS",
    "SUITES",
    "TASKS",
    "VARIANTS",
    "Example",
    "Task",
    "TaskKind",
    "get_preparer",
    "get_task",
    "resolve_tasks",
    "suite_tasks",
]
