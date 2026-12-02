"""Shared abstractions for the benchmark scenarios.

A `Task` holds everything that defines the decision: the question (`instructions`) and the ordered
set of options with their descriptions (`labels`). Both systems receive exactly the same text:

* Jev gets `instructions` + `labels` as a `Choice`/`Score`/`Noul` question and the example `state` as
  JSON.
* The LLM gets `instructions` + `labels` in the system prompt and the same `state` rendered as
  XML-tagged sections in the user message; its answer is constrained by a JSON schema enum.

The *order* in which the options are listed is a parameter (`Task.ordered_labels`): the main runs use
the canonical order, the position-bias study repeats CHOICE tasks with the reversed order and with a
random order drawn per example from a fixed seed.
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, Field

from jev_benchmark.config import BENCHMARK_DIR

T = TypeVar("T")

# Option orders. "shuffled" is a different permutation for every example, drawn from SHUFFLE_SEED and
# the example id: reproducible, and it decouples the position of an option from its identity.
ORDERS = ("canonical", "reversed", "shuffled")
# Run variants of the position-bias study: the three orders plus "repeat", a second independent run
# with the canonical order. Answers that change between two identical calls are noise, not position
# bias (Microsoft documents that ~2% of Decision-1 verdicts change on a rerun of the same call).
VARIANTS = (*ORDERS, "repeat")
SHUFFLE_SEED = 20261113


class TaskKind(StrEnum):
    """How the decision is modelled, and therefore which Jev primitive is used."""

    CHOICE = "choice"  # one option out of N            -> Jev `Choice`
    ORDINAL = "ordinal"  # ordered levels "0".."K-1"     -> Jev `Score`
    BINARY = "binary"  # yes / no (first label = yes)   -> Jev `Noul`

    @property
    def categorical(self) -> bool:
        """Labels are names to pick (CHOICE, BINARY), not the levels of a scale (ORDINAL)."""
        return self is not TaskKind.ORDINAL


class Example(BaseModel):
    """One benchmark item. `state` holds named text fields shown to both systems."""

    id: str
    label: str
    state: dict[str, str]
    meta: dict[str, Any] = Field(default_factory=dict)


@dataclass(frozen=True)
class Task:
    name: str
    title: str
    kind: TaskKind
    instructions: str
    labels: dict[str, str]
    dataset: str

    def __post_init__(self) -> None:
        if self.kind is TaskKind.BINARY and len(self.labels) != 2:
            raise ValueError(f"{self.name}: a yes/no task needs exactly two labels, yes first")

    @property
    def yes_no(self) -> tuple[str, str]:
        """BINARY tasks: (yes label, no label), i.e. the `true` and `false` answers of a Noul."""
        if self.kind is not TaskKind.BINARY:
            raise ValueError(f"{self.name} is not a yes/no task")
        yes, no = self.labels
        return yes, no

    @property
    def label_names(self) -> list[str]:
        return list(self.labels)

    def ordered_labels(self, order: str = "canonical", example_id: str = "") -> dict[str, str]:
        """Options (name -> description) in the order they are presented to the system."""
        names = list(self.labels)
        if order == "reversed":
            names.reverse()
        elif order == "shuffled":
            random.Random(f"{SHUFFLE_SEED}:{example_id}").shuffle(names)
        elif order not in ("canonical", "repeat"):  # "repeat" = canonical order, independent run
            raise ValueError(f"Unknown option order {order!r}: use one of {VARIANTS}")
        return {name: self.labels[name] for name in names}

    @property
    def path(self) -> Path:
        return BENCHMARK_DIR / f"{self.name}.jsonl"

    def load(self, limit: int | None = None) -> list[Example]:
        if not self.path.exists():
            raise FileNotFoundError(f"{self.path} not found: run `jevbench prepare` first")
        with self.path.open(encoding="utf-8") as fh:
            examples = [Example.model_validate_json(line) for line in fh if line.strip()]
        return examples[:limit] if limit else examples

    def save(self, examples: Iterable[Example]) -> Path:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8", newline="\n") as fh:
            for ex in examples:
                if ex.label not in self.labels:
                    raise ValueError(f"{ex.id}: label {ex.label!r} is not an option of {self.name}")
                fh.write(ex.model_dump_json() + "\n")
        return self.path


def render_state_text(state: dict[str, str]) -> str:
    """Render the state for the LLM: same fields Jev receives as JSON, as XML-tagged sections."""
    return "\n\n".join(f"<{key}>\n{value}\n</{key}>" for key, value in state.items())


def balanced_quotas(available: dict[str, int], total: int, seed: int) -> dict[str, int]:
    """Split `total` across classes as evenly as their availability allows.

    Water-filling: every class gets one more item per round until it runs out of items; the last
    partial round favours classes in a seeded random order. With 77 classes and 500 items, for example,
    every class gets 6 and 38 of them get a 7th.
    """
    if total > sum(available.values()):
        raise ValueError(f"Cannot sample {total} items: only {sum(available.values())} available")
    order = sorted(available)
    random.Random(seed).shuffle(order)
    quotas = dict.fromkeys(order, 0)
    remaining = total
    while remaining:
        for cls in order:
            if remaining and quotas[cls] < available[cls]:
                quotas[cls] += 1
                remaining -= 1
    return quotas


def stratified_sample(
    items: Sequence[T],
    key: Callable[[T], str],
    per_class: int | dict[str, int],
    seed: int,
    exclude: Callable[[T], bool] | None = None,
) -> list[T]:
    """Pick `per_class` items for every class (all of them if fewer), deterministically.

    Each class bucket is shuffled once with the seeded generator and its first k items are taken, so
    the sample for a larger k always contains the sample for a smaller k (same seed): enlarging the
    benchmark keeps every example, and every result, of the previous version.

    `exclude` drops items *after* the shuffle, so the next item in the bucket's order takes the place
    of an excluded one and every other item of the sample stays the same.
    """
    groups: dict[str, list[T]] = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    rng = random.Random(seed)
    picked: list[T] = []
    for cls in sorted(groups):
        bucket = list(groups[cls])
        rng.shuffle(bucket)
        if exclude is not None:
            bucket = [item for item in bucket if not exclude(item)]
        k = per_class.get(cls, 0) if isinstance(per_class, dict) else per_class
        picked.extend(bucket[:k])
    rng.shuffle(picked)
    return picked


def download(url: str, dest: Path) -> Path:
    """Download `url` to `dest` once (no-op if the file already exists)."""
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_name(dest.name + ".part")
    with httpx.stream("GET", url, follow_redirects=True, timeout=300) as response:
        response.raise_for_status()
        with tmp.open("wb") as fh:
            for chunk in response.iter_bytes():
                fh.write(chunk)
    tmp.replace(dest)
    return dest
