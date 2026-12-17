# 05 · Architettura del codice

Questo documento spiega come è organizzato il codice di `src/jev_benchmark/`, come scorrono i dati
dalla preparazione dei dataset al report, e come estendere il benchmark con un nuovo scenario, un
nuovo LLM o un nuovo modello di decisione.

## L'idea in una riga

Il codice è diviso in **cinque strati**, ciascuno con una sola responsabilità e dipendente solo dagli
strati sotto di lui:

| Strato | Domanda a cui risponde | Moduli |
|---|---|---|
| **1. Scenari** | *cosa* si chiede: domanda, opzioni, esempi | `tasks/` |
| **2. Sistemi** | *chi* risponde e *come* lo si chiama | `systems/`, `ratelimit.py` |
| **3. Esecuzione** | come si inviano migliaia di richieste in modo affidabile e riprendibile | `runner.py` |
| **4. Analisi** | come si misurano qualità, latenza, costo, calibrazione, bias | `metrics.py`, `bias.py`, `estimate.py` |
| **5. Presentazione** | come si usano e si mostrano i risultati | `cli.py`, `report.py`, `app/streamlit_app.py`, `slides/presentazione-system-one.html`, `slides/index.html` |

Trasversale a tutti: `config.py` (impostazioni da `.env`, percorsi, listini prezzi).

```mermaid
flowchart TD
    CFG[config.py<br/>.env, percorsi, prezzi, flag DECISION_MODEL]
    subgraph S1 [1 · Scenari]
        TB[tasks/base.py<br/>Task, Example, ordini, campionamento]
        TS[intent_routing · workflow_next_step · output_quality<br/>intent_routing_it · answer_verification<br/>BS: gas_pec_routing · it_ticket_triage<br/>meter_reading_dispute · complaint_urgency]
    end
    subgraph S2 [2 · Sistemi]
        SB[systems/base.py<br/>Prediction, Classifier]
        DEC[systems/decision.py<br/>logica comune modelli di decisione]
        MS[systems/msdecision.py<br/>Microsoft-Decision-1]
        JEV[systems/jev.py<br/>Jev]
        LLM[systems/foundry.py<br/>GPT-5.4 / mini]
        RL[ratelimit.py]
        FAC[systems/__init__.py<br/>nomi, preset, factory]
    end
    RUN[3 · runner.py<br/>concorrenza, retry, JSONL riprendibile]
    subgraph S4 [4 · Analisi]
        MET[metrics.py]
        BIAS[bias.py]
        EST[estimate.py]
    end
    subgraph S5 [5 · Presentazione]
        CLI[cli.py · jevbench]
        REP[report.py]
        APP[app/streamlit_app.py]
    end
    TS --> TB
    DEC --> SB
    MS --> DEC
    MS --> RL
    JEV --> DEC
    LLM --> SB
    FAC --> MS & JEV & LLM
    RUN --> SB
    MET --> RUN
    BIAS --> MET
    EST --> RUN
    CLI --> FAC & RUN & EST & REP
    REP --> MET & BIAS
    APP --> FAC
    S2 -.-> S1
    CFG -.-> S2 & RUN & S4 & S5
```

## Flusso dei dati

```
dataset pubblici ──jevbench prepare──► data/benchmark/<scenario>.jsonl          (Example, versionati)
                                              │
                         jevbench run / benchmark (sistemi × scenari)
                                              ▼
                               results/<run_id>/<scenario>/<sistema>.jsonl      (una Prediction per riga)
                               results/<run_id>/manifest.json                   (versioni, prezzi, commit)
                                              │
                                       jevbench report
                                              ▼
                               reports/<run_id>/report.md · summary.json · figures/*.png
```

Ogni passaggio legge solo file: si può rigenerare il report senza richiamare i modelli, e un run
interrotto riprende dagli esempi mancanti.

## Strato 1 · Scenari (`tasks/`)

| File | Contenuto |
|---|---|
| `tasks/base.py` | Le astrazioni comuni. **`Task`**: nome, tipo (`CHOICE`, `ORDINAL` o `BINARY`, cioè le primitive `Choice`, `Score` e `Noul`; per `BINARY` la prima opzione è il sì), `instructions` (la domanda), `labels` (opzioni con descrizione, in ordine), dataset di origine. **`Example`**: `id`, `label` (gold), `state` (i campi di testo che il sistema riceve), `meta`. Contiene anche gli **ordini delle opzioni** (`ordered_labels`: canonico, inverso, casuale per esempio, `repeat`), il **campionamento** (`balanced_quotas`, `stratified_sample`, che crescono come superset del campione precedente) e il `download` dei dataset. |
| `tasks/intent_routing.py` | S1, Banking77: 77 intent con descrizioni, `prepare()` che scarica e campiona. |
| `tasks/workflow_next_step.py` | S2, ABCD: rende la SOP del workflow e la conversazione fino al punto di decisione; campionamento a due fasi (riproduce la v1, poi estende). |
| `tasks/output_quality.py` | S3, HelpSteer2: rubrica di helpfulness 0-4 (`ORDINAL`), conversione del markup multi-turno. |
| `tasks/intent_routing_it.py` | S4, MASSIVE it-IT: 60 intent con istruzioni e descrizioni in italiano. |
| `tasks/answer_verification.py` | S5, HaluEval QA: verifica sì/no (`BINARY`) di una risposta rispetto alla conoscenza; campione con risposte di massimo 4 parole, metà giuste e metà allucinate. |
| `tasks/gas_pec_routing.py`, `tasks/it_ticket_triage.py`, `tasks/meter_reading_dispute.py`, `tasks/complaint_urgency.py` | BS1-BS4, decisioni di un distributore gas su casi sintetici scritti a mano (Choice, Choice, sì/no, Score 0-3): le regole, le opzioni e tutti i casi sono nel modulo, e `prepare()` li restituisce interi (nessun download). |
| `tasks/__init__.py` | Registro degli scenari (`TASKS`) diviso in due suite (`SUITES`: `main` = S1-S5, `business` = BS1-BS4), `BENCHMARK_SIZE = 500`, `resolve_tasks("all" \| "business" \| "choice" \| nomi)`. `all` indica il benchmark principale; i BS si eseguono a parte con `--tasks business --run-id business`, e il report considera solo gli scenari che hanno risultati nel run. |

**Principio chiave, la parità:** un solo oggetto `Task` produce sia la domanda per i modelli di
decisione sia il prompt e lo schema JSON per l'LLM. Nessun sistema riceve istruzioni o opzioni
diverse dagli altri.

## Strato 2 · Sistemi (`systems/`)

### Il contratto comune: `systems/base.py`

- **`Classifier`** (protocollo) è ciò che ogni sistema deve offrire: `classify(task, example) →
  Prediction` (un solo tentativo, solleva in caso di errore), `supports(task)`, `is_retryable(exc)`,
  `describe()`, `aclose()`.
- **`Prediction`** è il record salvato per ogni richiesta: risposta (`pred`), probabilità
  (`p_pred`, `probabilities`, `confidence`, `expected_score`), latenza (`latency_ms` del tentativo
  riuscito, `total_ms`, `server_ms`), token e costo, modello servito, ordine delle opzioni, `extra`
  (es. l'accordo tra ordini) ed eventuale `error`.

### I modelli di decisione: una base comune e due trasporti

```
DecisionClassifier (decision.py)        ← nomi, varianti, costruzione domande, media su 3 ordini,
   │                                       validazione delle risposte, assemblaggio della Prediction
   ├── MSDecisionClassifier (msdecision.py)  ← solo trasporto: httpx, api-key, rate limiter, parser
   └── JevClassifier (jev.py)                ← solo trasporto: typesafe-sdk
```

`DecisionClassifier` segue il pattern *template method*: `classify()` fa tutto il lavoro comune e
chiama `_send(example, questions)`, l'unico metodo che i due backend implementano. Il formato delle
domande è identico per Microsoft-Decision-1 e Jev (`question_payload`), così le due implementazioni
differiscono solo per endpoint, autenticazione e parsing della risposta. `normalize_answer` verifica
che ogni risposta riguardi davvero le opzioni inviate e, se non è riconducibile, fa fallire la
richiesta in modo esplicito.

### L'LLM: `systems/foundry.py`

`FoundryLLMClassifier` chiama un deployment Foundry (GPT-5.4 o GPT-5.4 mini) con la Responses API:
- costruisce il system prompt e lo schema strict con `enum` dallo stesso `Task`
  (`build_system_prompt`, `build_response_format`);
- gestisce `reasoning.effort`;
- ricava la probabilità della risposta dai logprobs (`_value_span`, `_tokens_in_span`,
  `_level_distribution`), con fallback automatico se il deployment li rifiuta;
- calcola il costo con il listino del deployment (`config.llm_pricing`).

### Nomi dei sistemi e factory: `systems/__init__.py`

Un sistema si identifica con una stringa, interpretata da `build_system(name)`:

| Nome | Sistema creato |
|---|---|
| `msdecision`, `jev` | modello di decisione |
| `msdecision-perm`, `jev-perm` | stesso modello, media su 3 ordini nella stessa richiesta |
| `gpt-5.4-none`, `gpt-5.4-medium`, `gpt-5.4-mini-none` | LLM: `<deployment>-<reasoning effort>` |
| `<nome>@reversed` · `@shuffled` · `@repeat` | variante per il bias di posizione |

Nello stesso file:
- **preset** (`main`, `bias`, `all`), calcolati sul modello di decisione scelto con il flag
  `DECISION_MODEL`;
- `default_concurrency` (3 per Decision-1, 8 per gli altri);
- `is_decision_system`.

### `ratelimit.py`

`RateLimiter` cadenza le richieste in una finestra mobile di 60 secondi, sotto l'85% delle richieste
e dei token al minuto del deployment. Lo usa `MSDecisionClassifier`, perché Decision-1 ha una quota
fissa per unità di capacità. L'attesa avviene prima che parta il cronometro della latenza.

## Strato 3 · Esecuzione (`runner.py`)

- `run_task(system, task, examples, out_path, concurrency)`:
  - salta gli esempi già riusciti in `out_path` (riprendibile);
  - fa una richiesta di warm-up non misurata;
  - invia le altre con un semaforo di concorrenza;
  - aggiunge ogni `Prediction` al file JSONL appena arriva.
- `_attempts`: i **retry stanno qui, non negli SDK**, così la latenza registrata è quella del singolo
  tentativo. Il backoff è esponenziale e rispetta il `retry-after` suggerito dal server (`retry_after`
  del sistema). Gli errori non ritentabili vengono registrati come `Prediction` con `error`, senza
  interrompere il run.
- `load_predictions` (in caso di duplicati vince l'ultima riga) e `write_manifest`.

## Strato 4 · Analisi

| Modulo | Cosa calcola |
|---|---|
| `metrics.py` | `load_frame` (predizioni allineate agli esempi, come DataFrame); qualità con IC bootstrap (`quality`: accuratezza, macro-F1, QWK, MAE, Spearman, gate ≥ 3); `mcnemar_exact`; `calibration` (ECE, Brier, AUROC); `selective_curve`; `latency`; `cost`; cascata (`default_signal`, `paired`, `cascade_at`, `cascade_sweep`, `cascade_operating_point` con cross-fitting) |
| `bias.py` | bias di posizione: `load_variants` carica le varianti d'ordine di un sistema, `analyse` misura accuratezza per ordine, coerenza, sovra-selezione delle prime posizioni, massa di probabilità per decile, rumore tra chiamate identiche (`@repeat`) e incoerenza oltre il rumore; `perm_summary` confronta la variante `-perm` con il modello base |
| `estimate.py` | stima **offline** di token, costo e tempi: ricostruisce i prompt reali, conta i token con `o200k_base`, modella la prompt cache di Azure, calibra sui risultati già misurati (`_reference`) e calcola il tempo minimo imposto dalla capacità di Decision-1 (`ms_decision_minutes`) |

Tutte le funzioni di analisi sono pure: leggono DataFrame e restituiscono numeri o dizionari. Per
questo si testano con dati sintetici.

## Strato 5 · Presentazione

| Modulo | Ruolo |
|---|---|
| `cli.py` | il comando `jevbench` (Typer): `prepare`, `tasks`, `estimate`, `check` (prove Choice e Score), `run`, `benchmark` (check → main → bias → report, si ferma se il check fallisce), `report`, `classify`, `monitor` (avanzamento live di un run), `slides` (apre la presentazione). Le funzioni `_check_systems` e `_run_systems` sono condivise tra `check`/`run` e `benchmark` |
| `report.py` | `compute(run_id)` costruisce il `summary` usando metrics e bias; le funzioni `fig_*` disegnano i grafici in tema chiaro e scuro (colore fisso per sistema); `render_markdown` scrive il report; `build_report` orchestra il tutto |
| `app/streamlit_app.py` | la demo: confronto dal vivo tra sistemi, selettore del modello di decisione e dell'ordine delle opzioni, simulazione della cascata, scheda con i risultati del benchmark |

## Ciclo di vita di una richiesta

```
jevbench run
  └─ _run_systems ─ build_system("msdecision") ─► MSDecisionClassifier
       └─ run_task (semaforo, x3)
            └─ _attempts (retry, backoff, retry-after)
                 └─ DecisionClassifier.classify(task, example)
                      ├─ task.ordered_labels(order, example.id)   # ordine delle opzioni
                      ├─ question_payload(task, labels)           # stessa domanda per tutti
                      ├─ MSDecisionClassifier._send(...)
                      │    ├─ RateLimiter.acquire(token stimati)  # sotto la quota
                      │    ├─ POST /providers/microsoft/v1/systemone (api-key)
                      │    └─ parse_answer / parse_usage
                      ├─ normalize_answer(task, answer)           # risposta valida o errore
                      └─ Prediction(pred, probabilità, latenza, token, costo)
            └─ riga JSONL in results/<run_id>/<scenario>/msdecision.jsonl
```

## Come estendere

**Un nuovo scenario**
1. Crea `tasks/<nome>.py` con un `TASK = Task(...)` (domanda, opzioni con descrizione, tipo) e una
   funzione `prepare(total, seed) -> list[Example]`.
2. Registralo in `tasks/__init__.py`, nella suite giusta di `SUITES` (`main` o `business`, o una nuova).
3. `jevbench prepare --tasks <nome>` genera `data/benchmark/<nome>.jsonl`.
4. Aggiungi il titolo breve in `report.SHORT_TITLES` e i conteggi attesi in `tests/test_tasks.py`.

Tutti i sistemi lo supportano senza modifiche.

**Un nuovo deployment LLM su Foundry** (es. `gpt-5.5`)
1. Aggiungi il listino in `config.LLM_PRICING`. Senza prezzo il run si blocca, per non produrre costi
   inventati.
2. Usa il sistema `gpt-5.5-none` (o un altro livello di reasoning). Per includerlo nei preset,
   aggiungilo a `systems.LLM_SYSTEMS`.

**Un nuovo modello di decisione** con lo stesso formato `choice`/`score`
1. Crea `systems/<nome>.py` con una sottoclasse di `DecisionClassifier` che imposti `family`, `label`
   e `pricing` e implementi `_send`, `is_retryable` e `aclose`.
2. Aggiungi `<nome>` a `config.DECISION_MODELS` e il suo listino in `config.py`.
3. Aggiungi il ramo corrispondente in `systems.build_system`, il provider e il listino nella stima
   (`estimate.PROVIDERS`, `SystemSpec.pricing`) e le etichette e i colori in `report.py` e nella demo.

Varianti d'ordine, media su 3 ordini, bias, cascata e stima funzionano senza altre modifiche.

**Una nuova metrica o un nuovo grafico**
- La funzione di calcolo va in `metrics.py`, oppure in `bias.py` per le analisi d'ordine.
- In `report.compute` si aggiunge il risultato al `summary`; in `report.render_markdown` la tabella, e
  una `fig_*` richiamata da `build_report` per il grafico.

## Test (`tests/`)

Tutti offline: nessuna chiamata agli endpoint dei modelli.

| File | Copre |
|---|---|
| `test_tasks.py` | set di benchmark (dimensioni, bilanciamento, superset della v1), ordini delle opzioni, campionamento |
| `test_jev.py` | integrazione Jev attraverso il vero SDK con trasporto HTTP simulato |
| `test_msdecision.py` | client Decision-1 con trasporto simulato: URL, header, parsing, varianti, 429 |
| `test_foundry.py`, `test_systems.py` | prompt e schema dell'LLM, logprobs, fallback, factory, preset, prezzi |
| `test_metrics.py`, `test_bias_estimate.py` | metriche, cascata, bias con controllo del rumore, stima di costi e tempi, retry-after |
| `test_ratelimit_validation.py` | rate limiter (orologio simulato), validazione delle risposte, concorrenza di default |
| `test_cli_benchmark.py` | il comando `benchmark` end-to-end con sistemi finti e cartelle temporanee |

## Scelte di progetto, in breve

| Scelta | Perché |
|---|---|
| Un unico `Task` per tutti i sistemi | parità delle condizioni garantita dal codice, non dalla disciplina |
| Retry nel runner, disattivati negli SDK | la latenza misura il singolo tentativo; il comportamento sugli errori è uniforme tra i provider |
| Risultati in JSONL, una riga per richiesta | run riprendibili, nessuna richiesta pagata due volte, report rigenerabile offline |
| Campioni che crescono come superset | estendere il benchmark non invalida i risultati già pagati |
| Logica comune ai modelli di decisione | Microsoft-Decision-1 e Jev si confrontano con lo stesso codice e cambiano solo nel trasporto |
| Fallire in modo esplicito su formati inattesi | meglio un errore visibile al `check` che risultati sbagliati in silenzio |
| Stima e rate limit lato client | si conosce costo e durata prima di spendere, e il run resta pulito |
