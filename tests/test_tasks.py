"""Invariants of the versioned benchmark sets and of the scenario definitions."""

from __future__ import annotations

from collections import Counter

import pytest

from jev_benchmark.runner import load_predictions, results_path
from jev_benchmark.tasks import BENCHMARK_SIZE, SUITES, TASKS, TaskKind, get_preparer, resolve_tasks
from jev_benchmark.tasks.answer_verification import CONTENT_FILTERED_ROWS as FILTERED_QA_ROWS
from jev_benchmark.tasks.answer_verification import MAX_ANSWER_WORDS
from jev_benchmark.tasks.base import balanced_quotas, render_state_text, stratified_sample
from jev_benchmark.tasks.gas_pec_routing import BILLING, DISASTERS
from jev_benchmark.tasks.output_quality import CONTENT_FILTERED_ROWS, render_prompt

MAIN = [m.TASK.name for m in SUITES["main"]]
BUSINESS = [m.TASK.name for m in SUITES["business"]]

# Items dropped from S3 and S5 because the Azure content filter blocks them: their old predictions are
# kept in the results as evidence, and the metrics ignore them (they align to the current set).
EXCLUDED_IDS = {f"helpsteer2-val-{row:04d}" for row in CONTENT_FILTERED_ROWS} | {
    f"halueval-qa-{row:05d}" for row in FILTERED_QA_ROWS
}

N_OPTIONS = {
    "intent_routing": 77,
    "workflow_next_step": 30,
    "output_quality": 5,
    "intent_routing_it": 60,
    "answer_verification": 2,
    "gas_pec_routing": 5,
    "it_ticket_triage": 6,
    "meter_reading_dispute": 2,
    "complaint_urgency": 4,
}
# Synthetic business sets: every case written by hand, the same number per option.
BUSINESS_SIZE = {
    "gas_pec_routing": 50,
    "it_ticket_triage": 48,
    "meter_reading_dispute": 40,
    "complaint_urgency": 40,
}


@pytest.mark.parametrize("name", list(TASKS))
def test_benchmark_set_is_valid(name):
    task = TASKS[name]
    assert len(task.labels) == N_OPTIONS[name]
    assert all(desc.strip() for desc in task.labels.values())
    examples = task.load()
    assert len(examples) == BUSINESS_SIZE.get(name, BENCHMARK_SIZE)
    assert len({ex.id for ex in examples}) == len(examples)
    assert {ex.label for ex in examples} <= set(task.labels)
    assert all(ex.state and all(v.strip() for v in ex.state.values()) for ex in examples)


@pytest.mark.parametrize("name", ["intent_routing", "workflow_next_step"])
def test_balanced_when_every_class_has_enough_examples(name):
    counts = Counter(ex.label for ex in TASKS[name].load())
    assert set(counts) == set(TASKS[name].labels)
    assert max(counts.values()) - min(counts.values()) <= 1


def test_quasi_balanced_when_classes_are_rare():
    # HelpSteer2 validation has only 78 pairs at level 0 and 93 at level 1 (2 content-filtered):
    # all usable ones taken, others ~110
    examples = TASKS["output_quality"].load()
    counts = Counter(ex.label for ex in examples)
    assert counts["0"] == 78 and counts["1"] == 91
    assert {counts["2"], counts["3"], counts["4"]} <= {110, 111}
    assert not EXCLUDED_IDS & {ex.id for ex in examples}
    it = Counter(ex.label for ex in TASKS["intent_routing_it"].load())
    assert max(it.values()) - min(c for c in it.values() if c >= 8) <= 1  # rare intents are capped


@pytest.mark.parametrize("name", list(TASKS))
def test_saved_results_match_the_current_benchmark_examples(name):
    """Results of earlier runs stay valid only if their examples are still in the set, unchanged."""
    examples = {ex.id: ex for ex in TASKS[name].load()}
    folder = results_path("business" if name in BUSINESS else "main", name, "x").parent
    for path in folder.glob("*.jsonl") if folder.exists() else []:
        for pred in load_predictions(path):
            if pred.example_id in EXCLUDED_IDS:
                continue
            assert pred.example_id in examples, f"{path.name}: {pred.example_id} not in the benchmark set"
            assert pred.gold == examples[pred.example_id].label


def test_ordered_labels():
    task = TASKS["workflow_next_step"]
    canonical = list(task.ordered_labels("canonical", "x"))
    assert canonical == task.label_names
    assert list(task.ordered_labels("reversed", "x")) == canonical[::-1]
    shuffled_a = list(task.ordered_labels("shuffled", "example-a"))
    assert sorted(shuffled_a) == sorted(canonical) and shuffled_a != canonical
    assert shuffled_a == list(task.ordered_labels("shuffled", "example-a"))  # reproducible
    assert shuffled_a != list(task.ordered_labels("shuffled", "example-b"))  # per-example permutation
    assert task.ordered_labels("reversed", "x")[canonical[0]] == task.labels[canonical[0]]
    with pytest.raises(ValueError):
        task.ordered_labels("alphabetical", "x")


def test_balanced_quotas():
    assert balanced_quotas({"a": 10, "b": 10, "c": 10}, 9, seed=0) == {"a": 3, "b": 3, "c": 3}
    q = balanced_quotas({"a": 1, "b": 10, "c": 10}, 9, seed=0)
    assert q["a"] == 1 and q["b"] + q["c"] == 8 and abs(q["b"] - q["c"]) <= 1
    with pytest.raises(ValueError):
        balanced_quotas({"a": 1}, 2, seed=0)


def test_stratified_sample_grows_as_a_superset():
    items = [(i, "abc"[i % 3]) for i in range(60)]
    small = stratified_sample(items, key=lambda x: x[1], per_class=3, seed=42)
    large = stratified_sample(items, key=lambda x: x[1], per_class={"a": 7, "b": 6, "c": 6}, seed=42)
    assert set(small) <= set(large) and len(large) == 19


def test_stratified_sample_exclusion_replaces_only_the_excluded_items():
    items = [(i, "abc"[i % 3]) for i in range(60)]
    base = stratified_sample(items, key=lambda x: x[1], per_class=5, seed=42)
    dropped = {base[0], base[1]}
    redrawn = stratified_sample(
        items, key=lambda x: x[1], per_class=5, seed=42, exclude=lambda x: x in dropped
    )
    assert len(redrawn) == 15 and not dropped & set(redrawn)
    assert set(base) - dropped <= set(redrawn)


@pytest.mark.parametrize("name", ["output_quality", "complaint_urgency"])
def test_ordinal_levels_are_consecutive_integers(name):
    task = TASKS[name]
    assert task.kind is TaskKind.ORDINAL
    assert task.label_names == [str(i) for i in range(len(task.labels))]


@pytest.mark.parametrize("name", ["answer_verification", "meter_reading_dispute"])
def test_yes_no_tasks_list_yes_first(name):
    task = TASKS[name]
    assert task.kind is TaskKind.BINARY and task.kind.categorical
    assert task.yes_no == tuple(task.label_names) and task.label_names[0] in ("yes", "si")


def test_answer_verification_set_is_balanced_and_length_controlled():
    examples = TASKS["answer_verification"].load()
    assert Counter(ex.label for ex in examples) == {"yes": 250, "no": 250}
    assert len({ex.meta["row"] for ex in examples}) == 500  # every question appears once
    assert all(set(ex.state) == {"knowledge", "question", "assistant_answer"} for ex in examples)
    answers = [ex.state["assistant_answer"] for ex in examples]
    assert all(len(a.split()) <= MAX_ANSWER_WORDS and not a.endswith(".") for a in answers)
    assert all(str(ex.meta["row"]) in ex.id and ex.meta["shown"] not in ex.id for ex in examples)
    assert not EXCLUDED_IDS & {ex.id for ex in examples}


def test_workflow_examples():
    examples = TASKS["workflow_next_step"].load()
    assert all(ex.state["procedure"].startswith("Workflow: ") for ex in examples)
    assert max(Counter(ex.meta["convo_id"] for ex in examples).values()) == 1  # one point per conversation


def test_italian_scenario_is_in_italian():
    task = TASKS["intent_routing_it"]
    examples = task.load()
    assert all(set(ex.state) == {"richiesta_utente"} for ex in examples)
    assert "assistente virtuale" in task.instructions
    assert sum(ex.meta["split"] == "test" for ex in examples) > 450  # dev only fills rare intents


def test_render_state_text():
    assert render_state_text({"a": "x", "b": "y"}) == "<a>\nx\n</a>\n\n<b>\ny\n</b>"


def test_render_prompt_multiturn():
    raw = "hello\n<extra_id_1>Assistant\nhi!\n<extra_id_1>User\nthanks"
    assert render_prompt(raw) == "User: hello\n\nAssistant: hi!\n\nUser: thanks"
    assert render_prompt("single turn") == "single turn"


def test_repeat_variant_uses_the_canonical_order():
    task = TASKS["intent_routing"]
    assert list(task.ordered_labels("repeat", "x")) == task.label_names


def test_suites_keep_the_main_benchmark_separate():
    assert [t.name for t in resolve_tasks("all")] == MAIN
    assert [t.name for t in resolve_tasks("business")] == BUSINESS
    assert all(t.name in MAIN and t.kind is TaskKind.CHOICE for t in resolve_tasks("choice"))
    for suite in (MAIN, BUSINESS):  # each suite covers the three primitives
        assert {TASKS[n].kind for n in suite} == set(TaskKind)


@pytest.mark.parametrize("name", BUSINESS)
def test_synthetic_sets_are_balanced_and_match_their_source(name):
    examples = TASKS[name].load()
    counts = Counter(ex.label for ex in examples)
    assert set(counts) == set(TASKS[name].labels) and len(set(counts.values())) == 1
    assert examples == get_preparer(name)()  # the versioned file is exactly what `prepare` writes
    assert all(ex.meta["split"] == "sintetico" for ex in examples)


def test_pec_routing_gold_follows_the_rules():
    """Spot checks of the rule order on the synthetic PEC set."""
    examples = TASKS["gas_pec_routing"].load()
    for ex in examples:
        text = f"{ex.state['oggetto']} {ex.state['testo']}"
        if "188/2012" in text:
            assert ex.label == "revisione_manuale"
        if ex.label == "fatturazione_venditore":
            assert BILLING in ex.state["destinatari"]
        if ex.label == "calamita_naturali":
            assert DISASTERS in ex.state["destinatari"]
    # a customer writing to the inboxes reserved to sales companies stays a customer complaint
    customers = [ex for ex in examples if ex.label == "reclamo_cliente"]
    assert any(ex.state["destinatari"] == BILLING for ex in customers)
    assert any(ex.state["destinatari"] == DISASTERS for ex in customers)
