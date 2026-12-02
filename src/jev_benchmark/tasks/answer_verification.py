"""S5 - Is the assistant's answer correct according to the reference knowledge? (HaluEval QA)

HaluEval (Li et al., EMNLP 2023) pairs every HotpotQA question with the supporting Wikipedia passages
("knowledge"), the right answer and a hallucinated answer written by ChatGPT to be plausible but wrong.
The decision is a yes/no gate of the kind used to guard a RAG assistant before an answer reaches the
user: given the knowledge, the question and ONE answer, is the answer correct and supported?

It is the scenario of the benchmark for the third primitive of the decision models, the yes/no `Noul`
(Microsoft-Decision-1: `noul`): the model returns P(yes); the LLM picks "yes" or "no" with Structured
Outputs, exactly as for a two-option Choice.

Selection, to remove the shortcut the dataset is known for (right answers are short spans, 94% of the
hallucinated ones are full sentences of 5+ words): only questions whose two answers both have at most
4 words, and the final period is dropped from every answer (it ends 49% of the short hallucinated
answers and 1% of the right ones). From that pool, 500 distinct questions, drawn with a fixed seed;
250 are shown with the right answer and 250 with the hallucinated one, so each question appears once.

One harmless question (about a Kinks album, "Schoolboys in Disgrace") is rejected by the default Azure
content filter on every GPT-5.4 deployment (HTTP 400): it is replaced IN PLACE by the next question of
the seeded order, with the same kind of answer shown, so the other 499 examples stay exactly the same.
"""

from __future__ import annotations

import json
import random

from jev_benchmark.config import RAW_DIR
from jev_benchmark.tasks.base import Example, Task, TaskKind, download

HALUEVAL_QA_URL = "https://raw.githubusercontent.com/RUCAIBox/HaluEval/main/data/qa_data.json"
MAX_ANSWER_WORDS = 4
# HaluEval QA rows whose prompt the Azure OpenAI content filter rejects on every GPT-5.4 deployment
# (false positive, see the module docstring and docs/03-metodologia.md).
CONTENT_FILTERED_ROWS = frozenset({8667})

ANSWERS: dict[str, str] = {
    "yes": (
        "The answer is correct according to the knowledge: it gives the entity, date, number or fact "
        "that the knowledge supports as the answer to the question, even if worded differently."
    ),
    "no": (
        "The answer is wrong or unsupported: it gives a different entity, date, number or fact, or a "
        "claim that the knowledge does not support."
    ),
}

TASK = Task(
    name="answer_verification",
    title="S5 - Verifica della risposta di un assistente (sì/no)",
    kind=TaskKind.BINARY,
    instructions=(
        "A virtual assistant answered a user's question. Using only the reference knowledge, is the "
        "assistant's answer correct?"
    ),
    labels=ANSWERS,
    dataset=(
        "HaluEval QA (Li et al., EMNLP 2023, su HotpotQA/Wikipedia), MIT; risposte di massimo 4 parole, "
        "metà giuste e metà allucinate"
    ),
)


def _load() -> list[dict]:
    path = download(HALUEVAL_QA_URL, RAW_DIR / "halueval" / "qa_data.json")
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _clean(answer: str) -> str:
    return answer.strip().rstrip(".").strip()


def prepare(total: int = 500, seed: int = 42) -> list[Example]:
    """`total` distinct questions, half shown with the right answer and half with the hallucinated one."""
    if total % 2:
        raise ValueError("total must be even: half right answers, half hallucinated ones")
    pool = [
        (i, row)
        for i, row in enumerate(_load())
        if all(
            0 < len(_clean(row[k]).split()) <= MAX_ANSWER_WORDS
            for k in ("right_answer", "hallucinated_answer")
        )
    ]
    rng = random.Random(seed)
    rng.shuffle(pool)
    if total > len(pool):
        raise ValueError(f"Cannot sample {total} questions: only {len(pool)} have short answers")
    picked, spares = pool[:total], iter(pool[total:])
    # Replace filtered rows in place: positions, and so the answer shown for every other row, do not move.
    picked = [
        next(r for r in spares if r[0] not in CONTENT_FILTERED_ROWS)
        if i in CONTENT_FILTERED_ROWS
        else (i, row)
        for i, row in picked
    ]
    shown = ["right"] * (total // 2) + ["hallucinated"] * (total // 2)
    rng.shuffle(shown)
    examples = [
        Example(
            id=f"halueval-qa-{i:05d}",  # the id must not reveal the label
            label="yes" if kind == "right" else "no",
            state={
                "knowledge": row["knowledge"],
                "question": row["question"],
                "assistant_answer": _clean(row[f"{kind}_answer"]),
            },
            meta={"split": "qa", "row": i, "shown": kind},
        )
        for (i, row), kind in zip(picked, shown, strict=True)
    ]
    rng.shuffle(examples)
    return examples
