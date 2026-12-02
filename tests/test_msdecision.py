"""Offline tests of the Microsoft-Decision-1 client with a mocked HTTP transport (no endpoint call)."""

from __future__ import annotations

import json

import httpx
import pytest

from jev_benchmark.config import MS_DECISION_PRICING
from jev_benchmark.systems.decision import PERM_ORDERS, QUESTION_ID, choice_confidence
from jev_benchmark.systems.msdecision import (
    DecisionAPIError,
    MSDecisionClassifier,
    decision_url,
    parse_answer,
    parse_usage,
)
from jev_benchmark.tasks import Example, get_task

ENDPOINT = "https://foundry-test.services.ai.azure.com/models"


def _client(respond, captured: list, **kwargs) -> MSDecisionClassifier:
    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        captured.append({"url": str(request.url), "headers": dict(request.headers), "body": body})
        return respond(body)

    return MSDecisionClassifier(
        ENDPOINT, "test-key", "Microsoft-Decision-1", transport=httpx.MockTransport(handler), **kwargs
    )


def _choice(choice: str, labels: list[str], p_top: float = 0.8) -> dict:
    rest = (1 - p_top) / (len(labels) - 1)
    probs = {name: (p_top if name == choice else rest) for name in labels}
    return {
        "type": "choice",
        "choice": choice,
        "confidence": choice_confidence(probs),
        "probabilities": probs,
    }


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://res.services.ai.azure.com",
        "https://res.services.ai.azure.com/",
        "https://res.services.ai.azure.com/models",
        "https://res.services.ai.azure.com/providers/microsoft/v1/systemone",
    ],
)
def test_decision_url_normalises_portal_urls(endpoint):
    assert decision_url(endpoint) == "https://res.services.ai.azure.com/providers/microsoft/v1/systemone"


async def test_choice_request_and_parsing():
    task = get_task("intent_routing_it")
    example = Example(
        id="massive-it-test-1", label="alarm_set", state={"richiesta_utente": "svegliami alle sette"}
    )
    captured: list = []

    def respond(body):
        return httpx.Response(
            200,
            json={
                "model": "microsoft-decision-1.1",
                "answers": {QUESTION_ID: _choice("alarm_set", task.label_names)},
                "usage": {"input_tokens": 900, "output_tokens": 2},
            },
        )

    clf = _client(respond, captured)
    pred = await clf.classify(task, example)
    await clf.aclose()

    sent = captured[0]
    assert sent["url"] == "https://foundry-test.services.ai.azure.com/providers/microsoft/v1/systemone"
    assert sent["headers"]["api-key"] == "test-key"
    assert "authorization" not in sent["headers"]  # key auth uses api-key, not Bearer
    assert sent["body"]["model"] == "Microsoft-Decision-1"  # deployment name in the body
    assert sent["body"]["state"] == example.state
    question = sent["body"]["questions"][QUESTION_ID]
    assert question == {"type": "choice", "instructions": task.instructions, "criteria": task.labels}

    assert pred.system == "msdecision" and pred.correct
    assert pred.p_pred == pytest.approx(0.8)
    assert pred.model == "microsoft-decision-1.1"
    assert (
        pred.cost_usd == pytest.approx(MS_DECISION_PRICING.cost(900, 2)) == pytest.approx(900 * 0.042 / 1e6)
    )


async def test_score_with_alternative_field_names():
    task = get_task("output_quality")
    example = Example(id="y", label="3", state={"prompt": "hi", "response": "hello"})
    captured: list = []

    def respond(body):
        q = body["questions"][QUESTION_ID]
        assert q["type"] == "score" and q["criteria"] == list(task.labels.values())
        answer = {
            "type": "score",
            "score": 2.7,
            "confidence": 0.4,
            "probabilities": [
                {"level": i, "probability": p} for i, p in enumerate([0.05, 0.05, 0.2, 0.5, 0.2])
            ],
        }
        return httpx.Response(200, json={"answers": {QUESTION_ID: answer}, "usage": {"prompt_tokens": 300}})

    clf = _client(respond, captured)
    pred = await clf.classify(task, example)
    await clf.aclose()
    assert (
        pred.pred == "3"
        and pred.expected_score == pytest.approx(2.7)
        and pred.confidence == pytest.approx(0.4)
    )
    assert pred.input_tokens == 300 and pred.output_tokens == 0
    assert pred.model == "Microsoft-Decision-1"  # falls back to the deployment name


@pytest.mark.parametrize(("p_yes", "gold", "pred"), [(0.83, "yes", "yes"), (0.2, "yes", "no")])
async def test_noul_request_and_parsing(p_yes, gold, pred):
    task = get_task("answer_verification")
    example = Example(id="q", label=gold, state={"knowledge": "k", "question": "q", "assistant_answer": "a"})
    captured: list = []

    def respond(body):
        return httpx.Response(
            200,
            json={"answers": {QUESTION_ID: {"type": "noul", "noul": p_yes}}, "usage": {"input_tokens": 120}},
        )

    clf = _client(respond, captured)
    result = await clf.classify(task, example)
    await clf.aclose()
    question = captured[0]["body"]["questions"][QUESTION_ID]
    assert question == {
        "type": "noul",
        "instructions": task.instructions,
        "criteria": {"true": task.labels["yes"], "false": task.labels["no"]},
    }
    assert result.pred == pred and result.correct is (pred == gold)
    assert result.probabilities == pytest.approx({"yes": p_yes, "no": 1 - p_yes})
    assert result.p_pred == pytest.approx(max(p_yes, 1 - p_yes))
    assert result.confidence == pytest.approx(abs(2 * p_yes - 1))


def test_noul_has_no_option_order_variants():
    task = get_task("answer_verification")
    assert _client(lambda b: None, []).supports(task)
    assert not _client(lambda b: None, [], order="reversed").supports(task)
    assert not _client(lambda b: None, [], perm=True).supports(task)


async def test_permutation_variant_sends_three_orders_in_one_request():
    task = get_task("workflow_next_step")
    labels = task.label_names
    example = Example(
        id="abcd-x", label="pull-up-account", state={"procedure": "p", "conversation_so_far": "c"}
    )
    picks = {"canonical": "pull-up-account", "reversed": "pull-up-account", "shuffled": "verify-identity"}

    def respond(body):
        answers = {qid: _choice(picks[qid.split("_", 1)[1]], labels) for qid in body["questions"]}
        return httpx.Response(200, json={"answers": answers, "usage": {"input_tokens": 3000}})

    captured: list = []
    clf = _client(respond, captured, perm=True)
    pred = await clf.classify(task, example)
    await clf.aclose()
    assert len(captured) == 1
    questions = captured[0]["body"]["questions"]
    assert set(questions) == {f"{QUESTION_ID}_{o}" for o in PERM_ORDERS}
    assert list(questions[f"{QUESTION_ID}_reversed"]["criteria"]) == labels[::-1]
    assert pred.system == "msdecision-perm" and pred.pred == "pull-up-account"
    assert pred.extra["agree"] is False


async def test_rate_limit_is_retryable_with_server_hint():
    clf = _client(
        lambda body: httpx.Response(429, headers={"retry-after": "7"}, text="Too many requests"), []
    )
    task = get_task("intent_routing")
    with pytest.raises(DecisionAPIError) as info:
        await clf.classify(task, Example(id="x", label="card_arrival", state={"customer_message": "?"}))
    await clf.aclose()
    assert clf.is_retryable(info.value) and clf.retry_after(info.value) == 7.0
    assert not clf.is_retryable(DecisionAPIError(401, "unauthorized"))
    assert clf.retry_after(DecisionAPIError(429, "x", retry_after=None)) is None


def test_parsers_fail_loudly_on_unknown_shapes():
    with pytest.raises(ValueError, match="probability distribution"):
        parse_answer({"type": "choice", "choice": "a"})
    with pytest.raises(ValueError, match="input token usage"):
        parse_usage({"usage": {}})
    noul = parse_answer({"type": "noul", "noul": 0.9})
    assert noul.choice == "true" and noul.probabilities["false"] == pytest.approx(0.1)


def test_missing_settings_are_reported():
    with pytest.raises(RuntimeError, match="MS_DECISION"):
        MSDecisionClassifier("", "", "Microsoft-Decision-1")
