"""Factory for the systems under test.

System names:

* `msdecision`, `msdecision-perm`  -> Microsoft-Decision-1 on Foundry (plain / average over 3 orders)
* `jev`, `jev-perm`                -> Jev via the TypeSafe API (plain / average over 3 orders)
* `<deployment>-<effort>`          -> Foundry LLM, e.g. `gpt-5.4-none`, `gpt-5.4-medium`, `gpt-5.4-mini-none`
* `<system>@<variant>`             -> same system with the options `reversed` or `shuffled`, or a
                                      `repeat` run in canonical order (position-bias study)

Presets depend on the decision model chosen for the analyses (DECISION_MODEL / --decision-model):
`main` (systems compared in the report), `bias` (position-bias variants), `all`.
"""

from __future__ import annotations

from jev_benchmark.config import DECISION_MODELS, Settings, get_settings, resolve_decision_model
from jev_benchmark.systems.base import Classifier, Prediction
from jev_benchmark.systems.foundry import REASONING_EFFORTS, FoundryLLMClassifier
from jev_benchmark.systems.jev import JevClassifier
from jev_benchmark.systems.msdecision import MSDecisionClassifier
from jev_benchmark.tasks.base import VARIANTS

LLM_SYSTEMS = ["gpt-5.4-none", "gpt-5.4-medium", "gpt-5.4-mini-none"]
DEFAULT_SYSTEMS = "main"


def main_systems(decision_model: str | None = None) -> list[str]:
    dm = resolve_decision_model(decision_model)
    return [dm, f"{dm}-perm", *LLM_SYSTEMS]


def bias_systems(decision_model: str | None = None) -> list[str]:
    dm = resolve_decision_model(decision_model)
    return [
        f"{dm}@reversed",
        f"{dm}@shuffled",
        f"{dm}@repeat",
        "gpt-5.4-none@reversed",
        "gpt-5.4-none@shuffled",
    ]


def presets(decision_model: str | None = None) -> dict[str, list[str]]:
    main, bias = main_systems(decision_model), bias_systems(decision_model)
    return {"main": main, "bias": bias, "all": main + bias}


def default_concurrency(name: str) -> int:
    """Parallel requests per system when --concurrency is not given.

    Microsoft-Decision-1 answers in about half a second and its deployment has a fixed per-minute
    quota: few parallel requests plus the client-side limiter keep it below the quota. The LLMs (and
    Jev) take longer per request and have generous quotas.
    """
    return 3 if name.partition("@")[0].removesuffix("-perm") == "msdecision" else 8


def is_decision_system(name: str) -> bool:
    """True for the decision models and their variants (as opposed to the generative LLMs)."""
    return name.partition("@")[0].removesuffix("-perm") in DECISION_MODELS


def build_system(name: str, settings: Settings | None = None) -> Classifier:
    settings = settings or get_settings()
    base, _, order = name.partition("@")
    order = order or "canonical"
    if order not in VARIANTS:
        raise ValueError(f"Unknown option order {order!r} in {name!r}: use one of {VARIANTS}")
    family, perm = base.removesuffix("-perm"), base.endswith("-perm")
    if family == "msdecision":
        return MSDecisionClassifier(
            settings.ms_decision_endpoint,
            settings.ms_decision_api_key.get_secret_value(),
            settings.ms_decision_deployment,
            order=order,
            perm=perm,
            requests_per_minute=settings.ms_decision_rpm,
            tokens_per_minute=settings.ms_decision_tpm,
        )
    if family == "jev":
        return JevClassifier(
            settings.typesafe_api_key.get_secret_value(),
            settings.jev_model,
            order=order,
            base_url=settings.typesafe_base_url,
            perm=perm,
        )
    deployment, _, effort = base.rpartition("-")
    if deployment and effort in REASONING_EFFORTS:
        return FoundryLLMClassifier(settings, reasoning_effort=effort, deployment=deployment, order=order)
    raise ValueError(
        f"Unknown system {name!r}: use 'msdecision', 'jev' (optionally '-perm') or "
        "'<deployment>-<effort>' (e.g. gpt-5.4-mini-none), optionally with '@reversed', '@shuffled' "
        "or '@repeat'"
    )


def parse_systems(spec: str, decision_model: str | None = None) -> list[str]:
    """Comma separated system names and/or presets (`main`, `bias`, `all`), duplicates removed."""
    table = presets(decision_model)
    names: list[str] = []
    for item in (s.strip() for s in spec.split(",")):
        if item:
            names.extend(table.get(item, [item]))
    return list(dict.fromkeys(names))


__all__ = [
    "DEFAULT_SYSTEMS",
    "LLM_SYSTEMS",
    "Classifier",
    "Prediction",
    "bias_systems",
    "build_system",
    "default_concurrency",
    "is_decision_system",
    "main_systems",
    "parse_systems",
    "presets",
]
