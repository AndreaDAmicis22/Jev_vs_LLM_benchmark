"""Jev (TypeSafe AI System One model) through the official `typesafe-sdk`.

Question building, option-order variants and the permutation average live in `decision.py`, shared
with Microsoft-Decision-1; this module is only the TypeSafe transport.
"""

from __future__ import annotations

import time

from typesafe_sdk import (
    AsyncTypeSafeClient,
    Choice,
    Noul,
    RetryPolicy,
    Score,
    TypeSafeAPIConnectionError,
    TypeSafeAPIError,
    TypeSafeAPITimeoutError,
    TypeSafeInternalServerError,
    TypeSafeRateLimitError,
)

from jev_benchmark.config import JEV_PRICING
from jev_benchmark.systems.decision import (
    PERM_ORDERS,
    QUESTION_ID,
    RETRYABLE_STATUS,
    DecisionAnswer,
    DecisionClassifier,
    DecisionResponse,
    choice_confidence,
    noul_answer,
    question_payload,
)
from jev_benchmark.tasks.base import Example, Task

__all__ = [
    "PERM_ORDERS",
    "QUESTION_ID",
    "JevClassifier",
    "JevPermutationClassifier",
    "build_question",
    "choice_confidence",
]


QUESTION_TYPES = {"choice": Choice, "score": Score, "noul": Noul}


def build_question(task: Task, labels: dict[str, str] | None = None) -> Choice | Score | Noul:
    """SDK question object for `question_payload` (options in presentation order)."""
    return _sdk_question(question_payload(task, labels))


def _sdk_question(q: dict) -> Choice | Score | Noul:
    return QUESTION_TYPES[q["type"]](instructions=q["instructions"], criteria=q["criteria"])


class JevClassifier(DecisionClassifier):
    family = "jev"
    label = "Jev (TypeSafe AI)"
    pricing = JEV_PRICING

    def __init__(
        self,
        api_key: str,
        model: str,
        order: str = "canonical",
        base_url: str | None = None,
        timeout: float = 60.0,
        perm: bool = False,
    ) -> None:
        if not api_key:
            raise RuntimeError(
                "TYPESAFE_API_KEY is not set: add it to .env (keys: https://console.typesafe.ai/keys)"
            )
        super().__init__(order=order, perm=perm)
        self.model = model
        self.base_url = base_url
        # Retries are disabled here: the runner retries, so latency is measured per attempt.
        self._client = AsyncTypeSafeClient(
            api_key=api_key,
            model=model,
            base_url=base_url,
            timeout=timeout,
            retry=RetryPolicy(max_retries=0, timeout=timeout),
        )

    def describe(self) -> dict:
        return {
            **super().describe(),
            "provider": "TypeSafe AI",
            "model": self.model,
            "base_url": self.base_url or "https://api.typesafe.ai",
        }

    def is_retryable(self, exc: BaseException) -> bool:
        if isinstance(
            exc,
            TypeSafeRateLimitError
            | TypeSafeAPITimeoutError
            | TypeSafeAPIConnectionError
            | TypeSafeInternalServerError,
        ):
            return True
        return isinstance(exc, TypeSafeAPIError) and getattr(exc, "status", None) in RETRYABLE_STATUS

    async def _send(self, example: Example, questions: dict[str, dict]) -> DecisionResponse:
        sdk_questions = {qid: _sdk_question(q) for qid, q in questions.items()}
        start = time.perf_counter()
        response = await self._client.system_one(state=example.state, questions=sdk_questions)
        latency_ms = (time.perf_counter() - start) * 1000
        answers = {}
        for qid, a in response.answers.items():
            if getattr(a, "type", None) == "noul":  # only P(yes) on the wire
                answers[qid] = noul_answer(a.noul)
                continue
            probabilities = {str(k): float(v) for k, v in a.probabilities.items()}
            answers[qid] = DecisionAnswer(
                probabilities=probabilities,
                choice=getattr(a, "choice", None),
                confidence=float(a.confidence),
                score=float(a.score) if getattr(a, "score", None) is not None else None,
            )
        return DecisionResponse(
            answers=answers,
            input_tokens=response.usage.input_tokens or 0,
            output_tokens=response.usage.output_tokens or 0,
            model=response.model,
            latency_ms=latency_ms,
            server_ms=_server_time_ms(response),
        )

    async def aclose(self) -> None:
        await self._client.aclose()


class JevPermutationClassifier(JevClassifier):
    """`jev-perm`: one request, the same Choice in three option orders, probabilities averaged."""

    def __init__(self, api_key: str, model: str, base_url: str | None = None, timeout: float = 60.0) -> None:
        super().__init__(api_key, model, base_url=base_url, timeout=timeout, perm=True)


def _server_time_ms(response) -> float | None:
    """Upstream processing time reported by TypeSafe's gateway (`x-envoy-upstream-service-time`)."""
    try:
        value = response.raw_http_response.headers.get("x-envoy-upstream-service-time")
        return float(value) if value is not None else None
    except Exception:  # header or raw response not available in this SDK version
        return None
