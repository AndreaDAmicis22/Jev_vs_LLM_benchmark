"""Position bias of Choice answers: does the order of the options change the decision?

TypeSafe documents that Jev "tends to favour the first option" of a Choice; Microsoft documents that
Decision-1 scores "can change based on how you phrase or order questions and options" and that about
2 in 100 verdicts change when the same call is repeated. Neither quantifies the order effect. For
every CHOICE scenario the same system is run with the options in canonical, reversed and per-example
shuffled order (`<system>@reversed`, `<system>@shuffled`), plus a second canonical run
(`<system>@repeat`) that measures run-to-run noise, and we measure:

* accuracy in each order and its paired difference from the canonical order (McNemar);
* consistency: share of examples with the same answer in the three orders, compared with the share
  that changes between two identical canonical runs (noise floor): only the excess is position bias;
* over-selection of the first positions: share of answers that pick the option listed first (or in
  the first 10% of the list) compared with the share of correct answers that are listed there. With
  the shuffled order the position of an option is independent of its identity, so any excess is a
  pure position effect;
* for the decision models, the probability mass by position (decile of the list) relative to an even
  spread;
* the confidence of the examples that change answer: if it is low, the cascade threshold already
  sends them to the LLM.

The `-perm` variants (average over three orders in one request) are summarised against the plain
model.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from jev_benchmark import metrics as M
from jev_benchmark.config import DECISION_MODELS
from jev_benchmark.tasks import ORDERS, VARIANTS, Task, TaskKind

BIAS_BASE_SYSTEMS = (*DECISION_MODELS, "gpt-5.4-none")
DECILES = 10


def variant(base: str, order: str) -> str:
    return base if order == "canonical" else f"{base}@{order}"


def load_variants(run_id: str, task: Task, base: str) -> dict[str, pd.DataFrame]:
    frames = {order: M.load_frame(run_id, task, variant(base, order)) for order in VARIANTS}
    return {order: df for order, df in frames.items() if df is not None}


def _positions(task: Task, df: pd.DataFrame, order: str) -> tuple[np.ndarray, np.ndarray]:
    """Position (0-based) of predicted and gold option in the list shown to the system."""
    pred_pos, gold_pos = [], []
    for ex_id, gold, pred in zip(df["example_id"], df["gold"], df["pred"], strict=True):
        names = list(task.ordered_labels(order, ex_id))
        gold_pos.append(names.index(gold))
        pred_pos.append(names.index(pred) if pred in names else -1)  # -1: failed request
    return np.array(pred_pos), np.array(gold_pos)


def _decile_shares(pos: np.ndarray, n_options: int) -> list[float]:
    deciles = np.minimum(pos * DECILES // n_options, DECILES - 1)
    return [float(np.mean(deciles == d)) for d in range(DECILES)]


def _mass_by_decile(task: Task, df: pd.DataFrame, order: str) -> list[float] | None:
    """Mean probability mass on each decile of the list, divided by the decile's share of options."""
    rows = df[df["ok"] & df["probabilities"].notna()]
    if rows.empty:
        return None
    n = len(task.labels)
    width = np.bincount(np.minimum(np.arange(n) * DECILES // n, DECILES - 1), minlength=DECILES) / n
    mass = np.zeros(DECILES)
    for ex_id, probs in zip(rows["example_id"], rows["probabilities"], strict=True):
        for pos, name in enumerate(task.ordered_labels(order, ex_id)):
            mass[min(pos * DECILES // n, DECILES - 1)] += probs.get(name, 0.0)
    mass /= len(rows)
    return [float(m / w) if w else None for m, w in zip(mass, width, strict=True)]


def analyse(task: Task, variants: dict[str, pd.DataFrame]) -> dict:
    n_options = len(task.labels)
    top_k = max(1, round(0.1 * n_options))
    result: dict = {"options": n_options, "top_k": top_k, "orders": {}}
    for order, df in variants.items():
        pred_pos, gold_pos = _positions(task, df, order)
        valid = pred_pos >= 0
        correct = df["correct"].to_numpy(bool)
        result["orders"][order] = {
            "n": len(df),
            "accuracy": float(correct.mean()),
            "accuracy_ci": M.bootstrap_ci(len(df), lambda idx, c=correct: c[idx].mean()),
            "pred_first": float(np.mean(pred_pos[valid] == 0)),
            "gold_first": float(np.mean(gold_pos == 0)),
            "pred_top": float(np.mean(pred_pos[valid] < top_k)),
            "gold_top": float(np.mean(gold_pos < top_k)),
            "pred_deciles": _decile_shares(pred_pos[valid], n_options),
            "gold_deciles": _decile_shares(gold_pos, n_options),
            "mass_deciles": _mass_by_decile(task, df, order),
        }
    if "canonical" not in variants:
        return result
    result["mcnemar_vs_canonical"] = {
        o: M.mcnemar_exact(*_paired_correct(variants[o], variants["canonical"]))
        for o in variants
        if o != "canonical"
    }
    if "repeat" in variants:  # noise floor: two identical calls
        rep = _aligned({o: variants[o] for o in ("canonical", "repeat")})
        changed = rep["canonical"]["pred"].fillna("__error__") != rep["repeat"]["pred"].fillna("__error__")
        result["noise"] = {"n": int(len(changed)), "flip_rate": float(changed.mean())}

    orders = {o: variants[o] for o in ORDERS if o in variants}
    if len(orders) < 2:
        return result
    aligned = _aligned(orders)
    preds = pd.DataFrame({o: a["pred"].fillna("__error__") for o, a in aligned.items()})
    stable = (preds.nunique(axis=1) == 1).to_numpy()
    base = aligned["canonical"]
    result["n_common"] = len(base)
    result["consistency"] = float(stable.mean())
    if "noise" in result:
        # With r = flip rate between two identical calls, noise alone changes at least one of the
        # (len(orders) - 1) other runs with probability ~ 1 - (1 - r)^(k-1): the excess is order effect.
        r = result["noise"]["flip_rate"]
        result["noise"]["expected_inconsistency"] = float(1 - (1 - r) ** (len(orders) - 1))
        result["noise"]["excess_inconsistency"] = float(
            (1 - result["consistency"]) - (1 - (1 - r) ** (len(orders) - 1))
        )
    p = base["p_pred"].astype(float).to_numpy()
    flip = ~stable
    flips: dict = {"n": int(flip.sum())}
    if flip.any() and not np.isnan(p).all():
        has_p = ~np.isnan(p)
        flips |= {
            "median_p_flip": float(np.nanmedian(p[flip])),
            "median_p_stable": float(np.nanmedian(p[stable])) if stable.any() else None,
            "share_flip_p_below_0_5": float(np.mean(p[flip & has_p] < 0.5)) if (flip & has_p).any() else None,
            "auroc_low_p_flags_flip": float(roc_auc_score(flip[has_p], -p[has_p]))
            if 0 < flip[has_p].mean() < 1
            else None,
        }
    result["flips"] = flips
    return result


def _aligned(frames: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    common = sorted(set.intersection(*(set(df["example_id"]) for df in frames.values())))
    return {o: df.set_index("example_id").loc[common] for o, df in frames.items()}


def _paired_correct(a: pd.DataFrame, b: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    al = _aligned({"a": a, "b": b})
    return al["a"]["correct"].to_numpy(bool), al["b"]["correct"].to_numpy(bool)


def perm_summary(run_id: str, task: Task, family: str) -> dict | None:
    """`<family>-perm` (average over 3 orders) vs the single-order model on the same examples."""
    perm, plain = M.load_frame(run_id, task, f"{family}-perm"), M.load_frame(run_id, task, family)
    if perm is None or plain is None:
        return None
    pair = plain[["example_id", "correct"]].merge(perm[["example_id", "correct", "agree"]], on="example_id")
    agree = pair["agree"].fillna(False).to_numpy(bool)
    correct_perm = pair["correct_y"].to_numpy(bool)
    return {
        "n": len(pair),
        "accuracy_plain": float(pair["correct_x"].mean()),
        "accuracy_perm": float(correct_perm.mean()),
        "mcnemar": M.mcnemar_exact(correct_perm, pair["correct_x"].to_numpy(bool)),
        "agreement": float(agree.mean()),
        "accuracy_if_agree": float(correct_perm[agree].mean()) if agree.any() else None,
        "accuracy_if_disagree": float(correct_perm[~agree].mean()) if (~agree).any() else None,
    }


def compute(run_id: str, tasks: list[Task]) -> dict:
    """{task: {"systems": {base: analysis}, "perm": {family: summary}}} for the CHOICE scenarios."""
    out: dict = {}
    for task in tasks:
        if task.kind is not TaskKind.CHOICE:
            continue
        systems = {}
        for base in BIAS_BASE_SYSTEMS:
            variants = load_variants(run_id, task, base)
            if len(variants) >= 2:  # nothing to compare with a single run
                systems[base] = analyse(task, variants)
        perm = {f: s for f in DECISION_MODELS if (s := perm_summary(run_id, task, f)) is not None}
        if systems or perm:
            out[task.name] = {"systems": systems, "perm": perm}
    return out
