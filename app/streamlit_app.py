"""Live demo: decision models (Microsoft-Decision-1, Jev) vs GPT-5.4 on Microsoft Foundry, side by side.

Run with:  poetry run streamlit run app/streamlit_app.py
"""

from __future__ import annotations

import asyncio
import json

import pandas as pd
import streamlit as st

from jev_benchmark.config import (
    DECISION_MODEL_LABELS,
    DECISION_MODELS,
    REPORTS_DIR,
    get_settings,
    resolve_decision_model,
)
from jev_benchmark.systems import LLM_SYSTEMS, build_system, main_systems
from jev_benchmark.systems.base import Prediction
from jev_benchmark.tasks import ORDERS, TASKS, Example, Task, TaskKind

st.set_page_config(page_title="Decision model vs GPT-5.4", page_icon="⚖️", layout="wide")

LABELS = {
    "msdecision": "Microsoft-Decision-1",
    "msdecision-perm": "Microsoft-Decision-1 · media su 3 ordini",
    "jev": "Jev",
    "jev-perm": "Jev · media su 3 ordini",
    "gpt-5.4-none": "GPT-5.4 · reasoning none",
    "gpt-5.4-medium": "GPT-5.4 · reasoning medium",
    "gpt-5.4-mini-none": "GPT-5.4 mini · reasoning none",
}
# same colours as the report (colour = model)
COLORS = {
    "msdecision": "#2a78d6",
    "msdecision-perm": "#184f95",
    "jev": "#6250d6",
    "jev-perm": "#3d2f9e",
    "gpt-5.4-none": "#eb6834",
    "gpt-5.4-medium": "#1baf7a",
    "gpt-5.4-mini-none": "#eda100",
}
ORDER_LABELS = {"canonical": "canonico", "reversed": "inverso", "shuffled": "casuale"}

settings = get_settings()
READY = {
    "msdecision": bool(settings.ms_decision_endpoint and settings.ms_decision_api_key.get_secret_value()),
    "jev": bool(settings.typesafe_api_key.get_secret_value()),
}
MISSING = {"msdecision": "`MS_DECISION_ENDPOINT` / `MS_DECISION_API_KEY`", "jev": "`TYPESAFE_API_KEY`"}


def with_order(name: str, order: str) -> str:
    """System name for an option order (the -perm variants already average over orders)."""
    return name if order == "canonical" or name.endswith("-perm") else f"{name}@{order}"


async def classify_all(names: list[str], task: Task, example: Example) -> dict[str, Prediction | str]:
    async def one(name: str) -> Prediction | str:
        try:
            system = build_system(name, settings)
        except Exception as exc:  # noqa: BLE001 - shown to the user
            return f"{type(exc).__name__}: {exc}"
        try:
            return await system.classify(task, example)
        except Exception as exc:  # noqa: BLE001
            return f"{type(exc).__name__}: {exc}"
        finally:
            await system.aclose()

    results = await asyncio.gather(*(one(n) for n in names))
    return dict(zip(names, results, strict=True))


def signal_of(task: Task, pred: Prediction) -> float | None:
    """Same escalation signal used in the benchmark cascade."""
    return pred.p_pred if task.kind is TaskKind.CHOICE else pred.confidence


# --- sidebar --------------------------------------------------------------------------------------
with st.sidebar:
    st.header("Configurazione")
    dm = st.selectbox(
        "Modello di decisione",
        DECISION_MODELS,
        index=DECISION_MODELS.index(resolve_decision_model()),
        format_func=DECISION_MODEL_LABELS.get,
        help="Default: DECISION_MODEL in .env (o la costante DEFAULT_DECISION_MODEL in config.py).",
    )
    task_name = st.selectbox("Scenario", list(TASKS), format_func=lambda n: TASKS[n].title)
    task = TASKS[task_name]
    is_choice = task.kind is TaskKind.CHOICE
    systems = main_systems(dm)  # dm, dm-perm, gpt-5.4-none, gpt-5.4-medium, gpt-5.4-mini-none
    options = systems if is_choice else [s for s in systems if not s.endswith("-perm")]  # perm: Choice only
    default = [dm, "gpt-5.4-mini-none"] if READY[dm] else ["gpt-5.4-mini-none", "gpt-5.4-none"]
    chosen = st.multiselect("Sistemi da confrontare", options, default=default, format_func=LABELS.get)
    order = st.selectbox(
        "Ordine delle opzioni",
        ORDERS if is_choice else ("canonical",),
        format_func=ORDER_LABELS.get,
        help="Riordina le opzioni per vedere se la decisione cambia (bias di posizione). "
        "Non si applica alla scala ordinale di S3.",
    )
    tau = st.slider(
        "Soglia della cascata τ",
        0.0,
        1.0,
        0.80,
        0.01,
        help="Se la probabilità (scenari Choice) o la confidenza (S3) del modello di decisione è sotto τ, la "
        "richiesta passa all'LLM.",
    )
    fallback = st.selectbox("LLM di fallback", LLM_SYSTEMS, format_func=LABELS.get)
    if not READY[dm]:
        st.warning(f"{MISSING[dm]} non impostata in `.env`: {DECISION_MODEL_LABELS[dm]} non è disponibile.")
    deployment = settings.ms_decision_deployment if dm == "msdecision" else settings.jev_model
    st.caption(
        f"{DECISION_MODEL_LABELS[dm]}: `{deployment}` · LLM: deployment Foundry `gpt-5.4`, `gpt-5.4-mini`"
    )

st.title(f"{DECISION_MODEL_LABELS[dm]} vs GPT-5.4 su Microsoft Foundry")
st.caption(f"{task.title} · {len(task.labels)} opzioni · dataset: {task.dataset}")

tab_live, tab_results = st.tabs(["Prova dal vivo", "Risultati del benchmark"])

# --- live tab -------------------------------------------------------------------------------------
with tab_live:
    examples = task.load()
    mode = st.radio("Input", ["Esempio dal benchmark", "Testo libero"], horizontal=True)
    if mode == "Esempio dal benchmark":
        idx = st.number_input("Esempio n°", 0, len(examples) - 1, 0, 1)
        example = examples[int(idx)]
        gold: str | None = example.label
        for field, value in example.state.items():
            st.text_area(field, value, height=220 if len(value) > 400 else 90, disabled=True)
        st.markdown(f"Risposta attesa (gold): **`{gold}`**")
    else:
        gold = None
        state = {
            field: st.text_area(field, "", height=160, placeholder=f"Inserisci {field}…")
            for field in examples[0].state
        }
        example = Example(id="custom", label=task.label_names[0], state=state)

    presented = task.ordered_labels(order, example.id)
    with st.expander(f"Opzioni e descrizioni, nell'ordine presentato ({ORDER_LABELS[order]})"):
        st.markdown(f"**Domanda:** {task.instructions}")
        st.dataframe(
            pd.DataFrame({"opzione": list(presented), "descrizione": list(presented.values())}),
            width="stretch",
        )

    if st.button("Classifica", type="primary", disabled=not chosen or not all(example.state.values())):
        wanted = chosen + ([dm, fallback] if READY[dm] else [])
        run_names = {name: with_order(name, order) for name in dict.fromkeys(wanted)}
        with st.spinner("Chiamata ai sistemi in parallelo…"):
            by_run = asyncio.run(classify_all(list(run_names.values()), task, example))
        results = {name: by_run[run] for name, run in run_names.items()}

        cols = st.columns(len(chosen))
        for col, name in zip(cols, chosen, strict=True):
            res = results[name]
            with col:
                st.subheader(LABELS[name])
                if isinstance(res, str):
                    st.error(res)
                    continue
                verdict = "" if gold is None else (" ✅" if res.pred == gold else " ❌")
                st.metric("Decisione", f"{res.pred}{verdict}")
                c1, c2, c3 = st.columns(3)
                c1.metric("p(decisione)", "–" if res.p_pred is None else f"{res.p_pred:.2f}")
                c2.metric("Latenza", f"{res.latency_ms:,.0f} ms")
                c3.metric("Costo", f"${res.cost_usd * 1000:.3f}/1k")
                if res.probabilities:
                    top = sorted(res.probabilities.items(), key=lambda kv: -kv[1])[:10]
                    chart = pd.DataFrame(top, columns=["opzione", "probabilità"]).set_index("opzione")
                    st.bar_chart(chart, horizontal=True, color=COLORS[name], height=260)
                agree = (res.extra or {}).get("agree")
                st.caption(
                    f"modello `{res.model}` · token input {res.input_tokens:,}"
                    + (f" (cache {res.cached_tokens:,})" if res.cached_tokens else "")
                    + (f" · reasoning {res.reasoning_tokens:,}" if res.reasoning_tokens else "")
                    + ("" if agree is None else f" · 3 ordini {'concordi' if agree else 'NON concordi'}")
                )

        first, llm = results.get(dm), results.get(fallback)
        name_dm = DECISION_MODEL_LABELS[dm]
        if isinstance(first, Prediction):
            st.divider()
            st.subheader(f"Cascata {name_dm} → LLM")
            signal = signal_of(task, first)
            if signal is not None and signal >= tau:
                st.success(
                    f"{name_dm} è sicuro ({signal:.2f} ≥ τ = {tau:.2f}): si usa **{first.pred}** "
                    f"in {first.latency_ms:,.0f} ms, senza chiamare l'LLM."
                )
            elif isinstance(llm, Prediction):
                total_ms = first.latency_ms + llm.latency_ms
                st.info(
                    f"{name_dm} è incerto ({signal:.2f} < τ = {tau:.2f}): la richiesta passa a "
                    f"{LABELS[fallback]}, che risponde **{llm.pred}**. Latenza totale ≈ {total_ms:,.0f} ms."
                )

# --- results tab ----------------------------------------------------------------------------------
with tab_results:
    summary_path = REPORTS_DIR / "main" / "summary.json"
    if not summary_path.exists():
        st.info("Nessun report: esegui `jevbench run` e poi `jevbench report`.")
    else:
        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        rows = []
        for name, entry in summary["tasks"].items():
            for system, s in entry["systems"].items():
                rows.append(
                    {
                        "scenario": TASKS[name].title,
                        "sistema": LABELS.get(system, system),
                        "accuratezza": s["quality"]["accuracy"],
                        "latenza p50 (ms)": s["latency"]["p50_ms"],
                        "latenza p95 (ms)": s["latency"]["p95_ms"],
                        "USD / 1.000 richieste": s["cost"]["usd_per_1k"],
                    }
                )
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch",
            column_config={
                "accuratezza": st.column_config.NumberColumn(format="percent"),
                "latenza p50 (ms)": st.column_config.NumberColumn(format="%.0f"),
                "latenza p95 (ms)": st.column_config.NumberColumn(format="%.0f"),
                "USD / 1.000 richieste": st.column_config.NumberColumn(format="$%.4f"),
            },
        )
        st.caption(
            f"Run `main`, generato il {summary['generated_at']} · dettagli in `reports/main/report.md`"
        )
        for fig in ("quality", "tradeoff", "latency", "calibration", "selective", "confusion"):
            path = REPORTS_DIR / "main" / "figures" / f"{fig}-light.png"
            if path.exists():
                st.image(str(path), width="stretch")
