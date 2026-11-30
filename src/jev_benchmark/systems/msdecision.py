"""Microsoft-Decision-1 deployed in Microsoft Foundry.

Documented contract (https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision):

* `POST <foundry-resource-endpoint>/providers/microsoft/v1/systemone`, no api-version;
* key authentication with the `api-key` header (Entra ID would use `Authorization: Bearer <token>`);
* body `{"model": <deployment name>, "state": ..., "questions": {...}}` with `choice` / `score` /
  `noul` questions, the same format as TypeSafe's System One API;
* response with the underlying `model`, `answers` keyed by question id and token usage;
* throughput: each unit of deployment capacity allows 1 request and 1,000 tokens per minute; 429 when
  exceeded.

The official page does not spell out every response field name (probabilities, confidence, usage),
so the parser accepts the TypeSafe names and common alternatives and fails loudly otherwise: run
`jevbench check --systems msdecision` once before a benchmark run.
"""

from __future__ import annotations

import json
import time

import httpx

from jev_benchmark.config import MS_DECISION_PRICING
from jev_benchmark.ratelimit import RateLimiter
from jev_benchmark.systems.decision import (
    RETRYABLE_STATUS,
    DecisionAnswer,
    DecisionClassifier,
    DecisionResponse,
    choice_confidence,
)
from jev_benchmark.tasks.base import Example

ROUTE = "/providers/microsoft/v1/systemone"


class DecisionAPIError(Exception):
    def __init__(self, status: int, body: str, retry_after: float | None = None) -> None:
        super().__init__(f"HTTP {status}: {body[:500]}")
        self.status = status
        self.body = body
        self.retry_after = retry_after


def estimate_tokens(body: dict) -> int:
    """Conservative token estimate of a request for the rate limiter (~3 characters per token)."""
    return len(json.dumps(body, ensure_ascii=False)) // 3 + 50


def decision_url(endpoint: str) -> str:
    """Normalise what the portal shows (".../models", trailing slash, full route) to the route URL."""
    base = endpoint.strip().rstrip("/")
    for suffix in (ROUTE, "/models"):
        if base.endswith(suffix):
            base = base[: -len(suffix)].rstrip("/")
    return base + ROUTE


def _retry_after(headers: httpx.Headers) -> float | None:
    for name, scale in (("retry-after-ms", 0.001), ("x-ms-retry-after-ms", 0.001), ("retry-after", 1.0)):
        value = headers.get(name)
        if value:
            try:
                return float(value) * scale
            except ValueError:
                continue
    return None


def _probabilities(raw: dict) -> dict[str, float]:
    """Accept {"option": p}, [{"option"/"label"/"key"/"level": ..., "probability"/"p": ...}]."""
    value = raw.get("probabilities", raw.get("probs", raw.get("distribution")))
    if isinstance(value, dict):
        return {str(k): float(v) for k, v in value.items()}
    if isinstance(value, list):
        out = {}
        for item in value:
            key = next((item[k] for k in ("option", "label", "key", "level", "choice") if k in item), None)
            prob = next((item[k] for k in ("probability", "p", "score") if k in item), None)
            if key is not None and prob is not None:
                out[str(key)] = float(prob)
        if out:
            return out
    raise ValueError(f"answer without a probability distribution: {json.dumps(raw)[:300]}")


def parse_answer(raw: dict) -> DecisionAnswer:
    kind = raw.get("type")
    if kind == "noul":
        p = float(raw["noul"])
        return DecisionAnswer(
            probabilities={"true": p, "false": 1 - p}, choice="true" if p >= 0.5 else "false"
        )
    probabilities = _probabilities(raw)
    confidence = raw.get("confidence")
    return DecisionAnswer(
        probabilities=probabilities,
        choice=raw.get("choice"),
        confidence=float(confidence) if confidence is not None else choice_confidence(probabilities),
        score=float(raw["score"]) if raw.get("score") is not None else None,
    )


def parse_usage(data: dict) -> tuple[int, int]:
    usage = data.get("usage") or {}
    input_tokens = usage.get("input_tokens", usage.get("prompt_tokens"))
    output_tokens = usage.get("output_tokens", usage.get("completion_tokens", 0))
    if input_tokens is None:  # costs must never be guessed
        raise ValueError(f"response without input token usage: {json.dumps(usage)[:200]}")
    return int(input_tokens), int(output_tokens or 0)


class MSDecisionClassifier(DecisionClassifier):
    family = "msdecision"
    label = "Microsoft-Decision-1 (Microsoft Foundry)"
    pricing = MS_DECISION_PRICING

    def __init__(
        self,
        endpoint: str,
        api_key: str,
        deployment: str,
        order: str = "canonical",
        perm: bool = False,
        timeout: float = 60.0,
        transport: httpx.AsyncBaseTransport | None = None,
        requests_per_minute: int | None = None,
        tokens_per_minute: int | None = None,
    ) -> None:
        if not endpoint or not api_key:
            raise RuntimeError("MS_DECISION_ENDPOINT / MS_DECISION_API_KEY are not set in .env")
        super().__init__(order=order, perm=perm)
        self.url = decision_url(endpoint)
        self.deployment = deployment
        # Pace requests under the deployment quota (85% of it) instead of collecting 429 responses.
        self.limiter = RateLimiter(requests_per_minute, tokens_per_minute)
        self._client = httpx.AsyncClient(
            timeout=timeout,
            transport=transport,
            headers={"api-key": api_key, "Content-Type": "application/json", "Accept": "application/json"},
        )

    def describe(self) -> dict:
        return {
            **super().describe(),
            "provider": "Microsoft Foundry",
            "url": self.url,
            "deployment": self.deployment,
            "client_rate_limit": {
                "requests_per_minute": self.limiter.rpm,
                "tokens_per_minute": self.limiter.tpm,
            },
        }

    def is_retryable(self, exc: BaseException) -> bool:
        if isinstance(exc, DecisionAPIError):
            return exc.status in RETRYABLE_STATUS
        return isinstance(exc, httpx.TimeoutException | httpx.TransportError)

    def retry_after(self, exc: BaseException) -> float | None:
        return exc.retry_after if isinstance(exc, DecisionAPIError) else None

    async def _send(self, example: Example, questions: dict[str, dict]) -> DecisionResponse:
        body = {"model": self.deployment, "state": example.state, "questions": questions}
        # Waiting for the limiter happens before the timer starts: latency measures the call only.
        slot = await self.limiter.acquire(estimate_tokens(body))
        start = time.perf_counter()
        response = await self._client.post(self.url, json=body)
        latency_ms = (time.perf_counter() - start) * 1000
        if response.status_code >= 400:
            raise DecisionAPIError(response.status_code, response.text, _retry_after(response.headers))
        data = response.json()
        answers = {qid: parse_answer(raw) for qid, raw in (data.get("answers") or {}).items()}
        missing = set(questions) - set(answers)
        if missing:
            raise ValueError(f"answers missing for {sorted(missing)}: {json.dumps(data)[:300]}")
        input_tokens, output_tokens = parse_usage(data)
        self.limiter.settle(slot, input_tokens + output_tokens)
        server = response.headers.get("x-envoy-upstream-service-time")
        return DecisionResponse(
            answers=answers,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            model=data.get("model") or self.deployment,
            latency_ms=latency_ms,
            server_ms=float(server) if server else None,
        )

    async def aclose(self) -> None:
        await self._client.aclose()
