"""Command line interface: `jevbench --help`."""

from __future__ import annotations

import asyncio
import json
import webbrowser
from collections import Counter
from datetime import datetime
from typing import Annotated

import typer
from rich.console import Console
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn
from rich.table import Table

from jev_benchmark.config import DECISION_MODELS, PROJECT_ROOT, resolve_decision_model
from jev_benchmark.runner import load_predictions, results_path, run_task, write_manifest
from jev_benchmark.systems import DEFAULT_SYSTEMS, build_system, default_concurrency, parse_systems
from jev_benchmark.tasks import BENCHMARK_SIZE, TASKS, Example, get_preparer, get_task, resolve_tasks

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="Decision models (Microsoft-Decision-1, Jev) vs GPT-5.4 on Microsoft Foundry",
)
console = Console()
SLIDES_PATH = PROJECT_ROOT / "slides" / "presentazione-system-one.html"
FULL_SLIDES_PATH = PROJECT_ROOT / "slides" / "index.html"

DecisionOpt = Annotated[
    str | None,
    typer.Option(
        "--decision-model",
        help=f"Decision model used by the presets: {' | '.join(DECISION_MODELS)} "
        "(default: DECISION_MODEL in .env, else msdecision)",
    ),
]


TASKS_HELP = "'all' (S1-S5), 'business' (BS1-BS4, synthetic), 'choice' or comma separated task names"


@app.command()
def prepare(
    tasks: Annotated[str, typer.Option(help=TASKS_HELP)] = "all",
    size: Annotated[
        int, typer.Option(help="Examples per scenario (the synthetic BS sets are always whole)")
    ] = (BENCHMARK_SIZE),
    seed: Annotated[int, typer.Option(help="Sampling seed")] = 42,
) -> None:
    """Download the public datasets and write the sampled benchmark sets to data/benchmark/.

    Offline with respect to the models: only the public datasets are downloaded.
    """
    for task in resolve_tasks(tasks):
        examples = get_preparer(task.name)(total=size, seed=seed)
        path = task.save(examples)
        dist = Counter(ex.label for ex in examples)
        splits = Counter(ex.meta.get("split") for ex in examples)
        console.print(
            f"[green]OK[/] {task.name}: {len(examples)} examples, {len(dist)} classes "
            f"(min {min(dist.values())}, max {max(dist.values())} per class), splits {dict(splits)} -> {path}"
        )


# Probes of `check`: one Choice question (S1), one yes/no question (S5) and, where supported, one Score
# question (S3), so that the three answer formats are verified before a long run.
PROBES = [
    (
        "intent_routing",
        Example(
            id="check-choice",
            label="card_arrival",
            state={"customer_message": "My new card still hasn't arrived"},
        ),
    ),
    (
        "answer_verification",
        Example(
            id="check-noul",
            label="yes",
            state={
                "knowledge": "Paris is the capital and largest city of France.",
                "question": "What is the capital of France?",
                "assistant_answer": "Paris",
            },
        ),
    ),
    (
        "output_quality",
        Example(
            id="check-score",
            label="4",
            state={"prompt": "What is the capital of France?", "response": "The capital of France is Paris."},
        ),
    ),
]


async def _check_systems(names: list[str]) -> bool:
    """Send the probes to every system; True only if every probe of every system succeeds."""
    all_ok = True
    for name in names:
        try:
            system = build_system(name)
        except Exception as exc:  # noqa: BLE001
            console.print(f"[red]FAIL[/] {name}: {exc}")
            all_ok = False
            continue
        try:
            for task_name, example in PROBES:
                task = get_task(task_name)
                if not system.supports(task):
                    continue
                try:
                    pred = await system.classify(task, example)
                    note = system.describe().get("logprobs_note")
                    console.print(
                        f"[green]OK[/] {name} | {task.kind}: pred={pred.pred} p={_fmt(pred.p_pred)} "
                        f"latency={pred.latency_ms:.0f} ms tokens={pred.input_tokens} model={pred.model}"
                        + (f" [yellow](logprobs {note})[/]" if note else "")
                    )
                except Exception as exc:  # noqa: BLE001
                    console.print(f"[red]FAIL[/] {name} | {task.kind}: {type(exc).__name__}: {exc}")
                    all_ok = False
        finally:
            await system.aclose()
    return all_ok


async def _run_systems(
    names: list[str], task_list: list, run_id: str, limit: int | None, concurrency: int | None
) -> dict[str, dict]:
    described = {}
    for name in names:
        system = build_system(name)
        workers = concurrency or default_concurrency(name)
        try:
            for task in task_list:
                if not system.supports(task):  # e.g. option-order variants on the ordinal S3
                    continue
                examples = task.load(limit)
                out = results_path(run_id, task.name, name)
                with _progress() as progress:
                    bar = progress.add_task(f"{name} | {task.name} (x{workers})", total=len(examples))
                    wanted = {ex.id for ex in examples}  # with --limit, count only those examples
                    already = sum(p.ok and p.example_id in wanted for p in load_predictions(out))
                    progress.update(bar, completed=already)
                    preds = await run_task(
                        system,
                        task,
                        examples,
                        out,
                        concurrency=workers,
                        on_progress=lambda p, b=bar: progress.advance(b),
                    )
                _print_quick_stats(name, task.name, [p for p in preds if p.example_id in wanted])
        finally:
            described[name] = {**system.describe(), "concurrency": workers}  # after the run: fallbacks
            await system.aclose()
    return described


@app.command()
def check(
    systems: Annotated[str, typer.Option(help="Systems or presets (main, bias, all)")] = DEFAULT_SYSTEMS,
    decision_model: DecisionOpt = None,
) -> None:
    """Send a Choice, a yes/no and a Score probe to every system: credentials, deployments, answer
    formats (~$0.02)."""
    ok = asyncio.run(_check_systems(parse_systems(systems, decision_model)))
    if not ok:
        raise typer.Exit(code=1)


@app.command()
def run(
    systems: Annotated[str, typer.Option(help="Systems or presets (main, bias, all)")] = DEFAULT_SYSTEMS,
    tasks: Annotated[str, typer.Option(help=TASKS_HELP)] = "all",
    run_id: Annotated[str, typer.Option(help="Results folder name under results/")] = "main",
    limit: Annotated[int | None, typer.Option(help="Only the first N examples per task")] = None,
    concurrency: Annotated[
        int | None,
        typer.Option(
            help="Parallel requests for every system (default: 3 for Microsoft-Decision-1, 8 otherwise)"
        ),
    ] = None,
    decision_model: DecisionOpt = None,
) -> None:
    """Run the benchmark (resumable: already answered examples are skipped).

    Calls the paid endpoints: check the expected spend first with `jevbench estimate`. Microsoft-Decision-1
    requests are paced under the deployment quota (MS_DECISION_RPM / MS_DECISION_TPM).
    """
    task_list = resolve_tasks(tasks)
    names = parse_systems(systems, decision_model)
    described = asyncio.run(_run_systems(names, task_list, run_id, limit, concurrency))
    write_manifest(
        run_id,
        described,
        task_list,
        {
            "limit": limit,
            "concurrency": concurrency,
            "decision_model": resolve_decision_model(decision_model),
        },
    )


@app.command()
def monitor(
    run_id: Annotated[str, typer.Option(help="Results folder name under results/")] = "main",
    decision_model: DecisionOpt = None,
    refresh: Annotated[float, typer.Option(help="Seconds between updates")] = 2.0,
    tasks: Annotated[str, typer.Option(help=TASKS_HELP)] = "all",
) -> None:
    """Live view of a running benchmark (read-only: it only reads the result files). Ctrl+C to exit."""
    import time

    from rich.console import Group
    from rich.live import Live

    from jev_benchmark import estimate as est

    task_list = resolve_tasks(tasks)
    plan = [
        (name, task)
        for name in parse_systems("all", decision_model)
        for task in task_list
        if est.parse_system(name).supports(task)
    ]
    cache: dict = {}  # path -> (mtime, size, ok ids, error ids, last records)

    def read(path):
        try:
            stat = path.stat()
        except FileNotFoundError:
            return set(), set(), []
        key = (stat.st_mtime, stat.st_size)
        if path in cache and cache[path][0] == key:
            return cache[path][1:]
        ok, err, last = set(), set(), []
        with path.open(encoding="utf-8") as fh:
            for line in fh:
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue  # line being written
                (err if rec.get("error") else ok).add(rec["example_id"])
                last.append(rec)
        err -= ok  # retried successfully
        cache[path] = (key, ok, err, last[-5:])
        return ok, err, last[-5:]

    def render():
        table = Table(title=f"Benchmark · run '{run_id}' · {time.strftime('%H:%M:%S')}", expand=True)
        for col in ("sistema", "scenario", "avanzamento", "fatte", "errori"):
            table.add_column(col, justify="right" if col in ("fatte", "errori") else "left")
        done_total = goal_total = 0
        recent = []
        for name, task in plan:
            goal = len(task.load())
            ok, err, last = read(results_path(run_id, task.name, name))
            ok = {i for i in ok}  # noqa: C416
            done_total += min(len(ok), goal)
            goal_total += goal
            recent += [(r, name) for r in last]
            if len(ok) >= goal and not err:
                continue  # completed rows are hidden to keep the view short
            filled = int(30 * min(len(ok), goal) / goal)
            table.add_row(
                name,
                task.name,
                "█" * filled + "░" * (30 - filled),
                f"{len(ok)}/{goal}",
                f"[red]{len(err)}[/]" if err else "0",
            )
        pct = done_total / goal_total if goal_total else 0
        header = (
            f"[bold]Totale: {done_total:,}/{goal_total:,} ({pct:.1%})[/]  "
            + "█" * int(50 * pct)
            + "░" * (50 - int(50 * pct))
        )
        live = Table(title="Ultime richieste", expand=True)
        for col in ("ora", "sistema", "scenario", "atteso → risposta", "p", "latenza"):
            live.add_column(col)
        for rec, name in sorted(recent, key=lambda x: x[0].get("timestamp", ""))[-8:]:
            mark = (
                "[red]errore[/]"
                if rec.get("error")
                else ("✅" if rec.get("pred") == rec.get("gold") else "❌")
            )
            p = rec.get("p_pred")
            try:  # timestamps are stored in UTC: show local time
                when = datetime.fromisoformat(rec["timestamp"]).astimezone().strftime("%H:%M:%S")
            except (KeyError, ValueError):
                when = "-"
            live.add_row(
                when,
                name,
                rec.get("task", ""),
                f"{rec.get('gold')} → {rec.get('pred')} {mark}",
                "-" if p is None else f"{p:.2f}",
                "-" if rec.get("latency_ms") is None else f"{rec['latency_ms']:.0f} ms",
            )
        return Group(header, table, live)

    with Live(render(), console=console, refresh_per_second=4) as view:
        try:
            while True:
                time.sleep(refresh)
                view.update(render())
        except KeyboardInterrupt:
            pass


@app.command()
def benchmark(
    run_id: Annotated[str, typer.Option(help="Results folder name under results/")] = "main",
    decision_model: DecisionOpt = None,
    limit: Annotated[
        int | None, typer.Option(help="Only the first N examples per scenario (smoke test; reused later)")
    ] = None,
) -> None:
    """The whole benchmark in one go: check -> main systems -> position-bias variants -> report.

    Stops before spending anything if a system fails the check. Resumable: re-running it only sends
    the requests still missing, so a smoke test with --limit is reused by the full run.
    """
    dm = resolve_decision_model(decision_model)
    all_systems = parse_systems("all", dm)
    console.rule(f"1/4 check ({dm})")
    if not asyncio.run(_check_systems(all_systems)):
        console.print("[red]Check failed: nothing was run. Fix the configuration and try again.[/]")
        raise typer.Exit(code=1)
    task_list = resolve_tasks("all")
    for step, preset in (("2/4", "main"), ("3/4", "bias")):
        console.rule(f"{step} run --systems {preset}")
        names = parse_systems(preset, dm)
        described = asyncio.run(_run_systems(names, task_list, run_id, limit, None))
        write_manifest(run_id, described, task_list, {"preset": preset, "decision_model": dm, "limit": limit})
    console.rule("4/4 report")
    from jev_benchmark.report import build_report

    console.print(f"[green]OK[/] report written to {build_report(run_id)}")


@app.command()
def classify(
    text: Annotated[str, typer.Argument(help="Text, or a JSON object with the task state fields")],
    task: Annotated[str, typer.Option(help="Task name")] = "intent_routing",
    systems: Annotated[
        str | None, typer.Option(help="Comma separated systems (default: decision model, gpt-5.4-mini-none)")
    ] = None,
) -> None:
    """Classify one input with several systems side by side (quick demo)."""
    systems = systems or f"{resolve_decision_model()},gpt-5.4-mini-none"
    spec = get_task(task)
    try:
        state = json.loads(text)
        assert isinstance(state, dict)
    except (json.JSONDecodeError, AssertionError):
        # single-field scenarios: use the field name of the benchmark examples
        state = {next(iter(spec.load(limit=1)[0].state)): text}
    example = Example(id="adhoc", label=spec.label_names[0], state=state)

    async def _classify() -> None:
        table = Table(title=f"{spec.title}")
        for col in ("system", "decision", "p(decision)", "top-3", "latency ms", "cost USD"):
            table.add_column(col)
        for name in parse_systems(systems):
            system = build_system(name)
            try:
                pred = await system.classify(spec, example)
            finally:
                await system.aclose()
            top = sorted((pred.probabilities or {}).items(), key=lambda kv: -kv[1])[:3]
            table.add_row(
                name,
                str(pred.pred),
                _fmt(pred.p_pred),
                ", ".join(f"{k} {v:.2f}" for k, v in top) or "-",
                f"{pred.latency_ms:.0f}",
                f"{pred.cost_usd:.6f}",
            )
        console.print(table)

    asyncio.run(_classify())


def _fmt(value: float | None) -> str:
    return "-" if value is None else f"{value:.3f}"


def _progress() -> Progress:
    return Progress(
        TextColumn("{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    )


def _print_quick_stats(system: str, task: str, preds: list) -> None:
    ok = [p for p in preds if p.ok]
    if not ok:
        console.print(f"[red]{system} | {task}: no successful predictions[/]")
        return
    acc = sum(p.correct for p in ok) / len(ok)
    lat = sorted(p.latency_ms for p in ok)
    errors = len(preds) - len(ok)
    console.print(
        f"  {system} | {task}: n={len(ok)} acc={acc:.3f} p50={lat[len(lat) // 2]:.0f} ms "
        f"cost=${sum(p.cost_usd for p in ok):.4f}" + (f" [red]errors={errors}[/]" if errors else "")
    )


@app.command()
def estimate(
    systems: Annotated[str, typer.Option(help="Systems or presets (main, bias, all)")] = "all",
    tasks: Annotated[str, typer.Option(help=TASKS_HELP)] = "all",
    run_id: Annotated[str, typer.Option(help="Results already in this run are not counted")] = "main",
    include_done: Annotated[bool, typer.Option(help="Also count examples already answered")] = False,
    decision_model: DecisionOpt = None,
    ms_capacity: Annotated[
        list[int] | None,
        typer.Option(help="Capacity units of the Microsoft-Decision-1 deployment (repeatable)"),
    ] = None,
) -> None:
    """Estimate tokens and cost of a run OFFLINE: no model endpoint is called."""
    from jev_benchmark import estimate as est

    count = est.token_counter()
    rows = est.estimate(
        parse_systems(systems, decision_model), resolve_tasks(tasks), run_id, include_done, count
    )
    scope = "tutti gli esempi" if include_done else "solo esempi da eseguire"
    table = Table(title=f"Stima dei costi (run '{run_id}', {scope})")
    for col in (
        "sistema",
        "scenario",
        "richieste",
        "token input/req",
        "di cui cache",
        "token output/req",
        "USD",
    ):
        table.add_column(col, justify="left" if col in ("sistema", "scenario") else "right")
    for r in rows:
        table.add_row(
            r.system,
            r.task,
            f"{r.pending:,}",
            f"{r.input_tokens:,.0f}",
            f"{r.cached_tokens:,.0f}",
            f"{r.output_tokens:,.0f} ({r.output_basis})",
            f"${r.usd:,.4f}",
        )
    console.print(table)
    by_provider: dict[str, float] = {}
    for r in rows:
        by_provider[r.provider] = by_provider.get(r.provider, 0.0) + r.usd
    for provider, usd in by_provider.items():
        n = sum(r.pending for r in rows if r.provider == provider)
        console.print(f"  [bold]{provider}[/]: ${usd:,.2f}  ({n:,} richieste)")
    console.print(f"  [bold]Totale[/]: ${sum(by_provider.values()):,.2f}")
    capacities = ms_capacity or [10, 50, 300]
    if est.ms_decision_minutes(rows, capacities[0]) is not None:
        console.print(
            "\nMicrosoft-Decision-1: ogni unità di capacità del deployment consente 1 richiesta e 1.000 "
            "token al minuto. Tempo minimo per completare le richieste stimate:"
        )
        for cap in capacities:
            minutes = est.ms_decision_minutes(rows, cap)
            console.print(
                f"  capacità {cap:>4}: ~{minutes / 60:,.1f} ore"
                if minutes >= 120
                else f"  capacità {cap:>4}: ~{minutes:,.0f} minuti"
            )
    checks = est.calibration(run_id, resolve_tasks(tasks), count)
    if checks:
        console.print(
            "\nVerifica del conteggio token sui risultati già misurati (input medio per richiesta):"
        )
        for c in checks:
            delta = c["estimated_input"] / c["measured_input"] - 1
            console.print(
                f"  {c['system']} | {c['task']}: stimati {c['estimated_input']:,.0f}, "
                f"misurati {c['measured_input']:,.0f} ({delta:+.1%}, n={c['n']})"
            )
    console.print(
        "[dim]Stima indicativa: token dei modelli di decisione contati con il tokenizer GPT (o200k_base); "
        "output dei modelli con reasoning molto variabile. "
        "Nessuna chiamata agli endpoint è stata effettuata.[/]"
    )


@app.command()
def report(
    run_id: Annotated[str, typer.Option(help="Results folder name under results/")] = "main",
) -> None:
    """Compute metrics and write reports/<run_id>/report.md with figures."""
    from jev_benchmark.report import build_report  # matplotlib is imported only when needed

    path = build_report(run_id)
    console.print(f"[green]OK[/] report written to {path}")


@app.command()
def slides(
    slide: Annotated[int, typer.Option(help="Slide to open (1-based)")] = 1,
    full: Annotated[
        bool, typer.Option("--full", help="Open the extended deck (slides/index.html, 25 slides)")
    ] = False,
    no_browser: Annotated[bool, typer.Option("--no-browser", help="Only print the file URL")] = False,
) -> None:
    """Open the project presentation in the default browser.

    By default the 24-slide deck (slides/presentazione-system-one.html); --full opens the extended one.
    A single self-contained HTML file: arrows or space to move, N for speaker notes, F for full screen.
    """
    path = FULL_SLIDES_PATH if full else SLIDES_PATH
    url = f"{path.resolve().as_uri()}#{max(slide, 1)}"
    if not path.exists():
        console.print(f"[red]Missing[/] {path}")
        raise typer.Exit(1)
    console.print(f"Slides: {url}")
    if not no_browser:
        webbrowser.open(url)


@app.command(name="tasks")
def list_tasks() -> None:
    """List the benchmark scenarios."""
    for task in TASKS.values():
        console.print(
            f"[bold]{task.name}[/] - {task.title} ({task.kind}, {len(task.labels)} options) - {task.dataset}"
        )


if __name__ == "__main__":
    app()
