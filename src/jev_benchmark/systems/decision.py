"""Common logic of the decision models ("System One" style): Jev (TypeSafe) and Microsoft-Decision-1.

Both models take a `state` plus typed questions and answer with a probability distribution over the
options; their request format is the same:

    {"model": ..., "state": {...}, "questions": {"<id>": {"type": "choice" | "score" | "noul",
                                                         "instructions": "...", "criteria": ...}}}

Mapping of the benchmark onto the primitives:

* CHOICE tasks  -> `choice` question, criteria = {label: description}
* ORDINAL tasks -> `score` question, criteria = [level_0, level_1, ...]
* BINARY tasks  -> `noul` question, criteria = {"true": yes description, "false": no description};
  the answer is P(yes), mapped back to the two labels of the task.

Variants (same for both models, only the transport differs):

* `<model>@reversed` / `<model>@shuffled`: options listed in another order, to *measure* position bias;
* `<model>@repeat`: canonical order again, an independent run that measures run-to-run noise;
* `<model>-perm`: the same Choice asked three times in one request (canonical, reversed, shuffled
  order) with the probabilities averaged in code, to *mitigate* position bias. Questions of a request
  are evaluated in parallel and in isolation, so latency barely changes; the repeated options cost
  extra input tokens. Disagreement between the three answers is recorded as an uncertainty signal.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from statistics import fmean

from jev_benchmark.config import Pricing
from jev_benchmark.systems.base import Prediction
from jev_benchmark.tasks.base import ORDERS, VARIANTS, Example, Task, TaskKind

QUESTION_ID = "decision"
PERM_ORDERS = ORDERS  # canonical, reversed, shuffled
RETRYABLE_STATUS = {408, 409, 429, 500, 502, 503, 504, 529}


def question_payload(task: Task, labels: dict[str, str] | None = None) -> dict:
    """Question as plain JSON; `labels` are the options in presentation order (default canonical)."""
    labels = task.labels if labels is None else labels
    if task.kind is TaskKind.CHOICE:
        return {"type": "choice", "instructions": task.instructions, "criteria": dict(labels)}
    if task.kind is TaskKind.BINARY:
        yes, no = task.yes_no  # a Noul has no option order: always yes = true, no = false
        criteria = {"true": task.labels[yes], "false": task.labels[no]}
        return {"type": "noul", "instructions": task.instructions, "criteria": criteria}
    return {"type": "score", "instructions": task.instructions, "criteria": list(labels.values())}


def choice_confidence(probabilities: dict[str, float]) -> float:
    """Choice confidence as defined by TypeSafe: (p_max - 1/n) / (1 - 1/n)."""
    n = len(probabilities)
    if n < 2:
        return 1.0
    return max(0.0, min(1.0, (max(probabilities.values()) - 1 / n) / (1 - 1 / n)))


@dataclass
class DecisionAnswer:
    """One answer, normalised: probabilities keyed by option name (ordinal levels as "0".."K-1")."""

    probabilities: dict[str, float]
    choice: str | None = None
    confidence: float | None = None
    score: float | None = None


def noul_answer(p_yes: float) -> DecisionAnswer:
    """A `noul` answer (only P(yes) on the wire), keyed "true"/"false" until `normalize_answer`."""
    p = max(0.0, min(1.0, float(p_yes)))
    probabilities = {"true": p, "false": 1 - p}
    return DecisionAnswer(
        probabilities=probabilities,
        choice="true" if p >= 0.5 else "false",
        confidence=choice_confidence(probabilities),  # = |2p - 1|
    )


def normalize_answer(task: Task, answer: DecisionAnswer) -> DecisionAnswer:
    """Check that an answer refers to the task's options; map ordinal keys to "0".."K-1".

    A wrong key format would otherwise turn into silently wrong predictions, so anything that cannot
    be mapped raises: the runner records the error and `jevbench check` shows it before a long run.
    """
    if task.kind is TaskKind.CHOICE:
        probabilities = {k: v for k, v in answer.probabilities.items() if k in task.labels}
        if not probabilities:
            raise ValueError(f"probabilities keyed by unknown options: {list(answer.probabilities)[:5]}")
        if answer.choice is not None and answer.choice not in task.labels:
            raise ValueError(f"answer {answer.choice!r} is not an option of {task.name}")
        return replace(answer, probabilities=probabilities)
    if task.kind is TaskKind.BINARY:
        yes, no = task.yes_no
        to_label = {"true": yes, "false": no, yes: yes, no: no}
        unknown = [k for k in answer.probabilities if k not in to_label]
        if unknown or (answer.choice is not None and answer.choice not in to_label):
            raise ValueError(f"yes/no answer with unknown keys: {unknown or answer.choice!r}")
        probabilities = {to_label[k]: v for k, v in answer.probabilities.items()}
        choice = to_label[answer.choice] if answer.choice is not None else None
        confidence = answer.confidence if answer.confidence is not None else choice_confidence(probabilities)
        return replace(answer, probabilities=probabilities, choice=choice, confidence=confidence)
    by_text = {desc: str(i) for i, desc in enumerate(task.labels.values())}
    probabilities: dict[str, float] = {}
    for key, p in answer.probabilities.items():
        level = key if key in task.labels else by_text.get(key)
        if level is None:
            try:
                level = str(int(float(key)))
            except ValueError:
                level = None
        if level not in task.labels:
            raise ValueError(f"score level {key!r} is not one of {task.label_names}")
        probabilities[level] = probabilities.get(level, 0.0) + p
    return replace(answer, probabilities=probabilities)


@dataclass
class DecisionResponse:
    answers: dict[str, DecisionAnswer]
    input_tokens: int
    output_tokens: int
    model: str | None
    latency_ms: float
    server_ms: float | None = None


class DecisionClassifier:
    """Base class: names, variants, question building and Prediction assembly.

    Subclasses implement `_send` (the transport) and `is_retryable`.
    """

    family: str = "decision"  # "jev" | "msdecision"
    label: str = "Decision model"
    pricing: Pricing

    def __init__(self, order: str = "canonical", perm: bool = False) -> None:
        if order not in VARIANTS:
            raise ValueError(f"Unknown option order {order!r}: use one of {VARIANTS}")
        if perm and order != "canonical":
            raise ValueError(f"{self.family}-perm already averages over option orders: no @order suffix")
        self.order = order
        self.perm = perm

    @property
    def name(self) -> str:
        base = f"{self.family}-perm" if self.perm else self.family
        return base if self.order == "canonical" else f"{base}@{self.order}"

    def supports(self, task: Task) -> bool:
        if self.perm:
            return task.kind is TaskKind.CHOICE
        # The levels of a Score are an ordered scale: reordering them is not meaningful.
        return self.order == "canonical" or task.kind is TaskKind.CHOICE

    def describe(self) -> dict:
        return {
            "model_family": self.label,
            "option_order": "average of " + ", ".join(PERM_ORDERS) if self.perm else self.order,
            "pricing": self.pricing.__dict__,
        }

    def retry_after(self, exc: BaseException) -> float | None:
        """Seconds to wait suggested by the server (rate limits), if any."""
        return None

    async def _send(self, example: Example, questions: dict[str, dict]) -> DecisionResponse:
        raise NotImplementedError

    def is_retryable(self, exc: BaseException) -> bool:
        raise NotImplementedError

    async def aclose(self) -> None:
        return None

    # --- classification ------------------------------------------------------------------------

    async def classify(self, task: Task, example: Example) -> Prediction:
        if self.perm:
            return await self._classify_perm(task, example)
        labels = task.ordered_labels(self.order, example.id)
        response = await self._send(example, {QUESTION_ID: question_payload(task, labels)})
        answer = normalize_answer(task, response.answers[QUESTION_ID])
        probabilities = answer.probabilities
        if task.kind.categorical:
            pred = answer.choice or max(probabilities, key=probabilities.__getitem__)
            expected = None
        else:
            pred = max(probabilities, key=probabilities.__getitem__)  # most likely level
            expected = answer.score  # probability-weighted mean level
        return self._prediction(
            task,
            example,
            response,
            pred=pred,
            p_pred=probabilities.get(pred),
            confidence=answer.confidence,
            probabilities=probabilities,
            expected_score=expected,
            order=self.order,
        )

    async def _classify_perm(self, task: Task, example: Example) -> Prediction:
        if task.kind is not TaskKind.CHOICE:
            raise ValueError(f"{self.name} only applies to Choice tasks")
        ids = [f"{QUESTION_ID}_{order}" for order in PERM_ORDERS]
        questions = {
            qid: question_payload(task, task.ordered_labels(order, example.id))
            for qid, order in zip(ids, PERM_ORDERS, strict=True)
        }
        response = await self._send(example, questions)
        answers = [normalize_answer(task, response.answers[qid]) for qid in ids]
        per_order = [a.probabilities for a in answers]
        averaged = {label: fmean(p.get(label, 0.0) for p in per_order) for label in task.label_names}
        pred = max(task.label_names, key=averaged.__getitem__)  # ties -> canonical order
        preds = [a.choice or max(a.probabilities, key=a.probabilities.__getitem__) for a in answers]
        return self._prediction(
            task,
            example,
            response,
            pred=pred,
            p_pred=averaged[pred],
            confidence=choice_confidence(averaged),
            probabilities=averaged,
            order="perm",
            extra={
                "orders": list(PERM_ORDERS),
                "preds": preds,
                "p_choice_by_order": [p.get(c) for p, c in zip(per_order, preds, strict=True)],
                "agree": len(set(preds)) == 1,
            },
        )

    def _prediction(self, task: Task, example: Example, response: DecisionResponse, **fields) -> Prediction:
        return Prediction(
            task=task.name,
            system=self.name,
            example_id=example.id,
            gold=example.label,
            latency_ms=response.latency_ms,
            server_ms=response.server_ms,
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
            cost_usd=self.pricing.cost(response.input_tokens, response.output_tokens),
            model=response.model,
            **fields,
        )
