# Jev vs LLM generativo su Microsoft Foundry

**Benchmark di classificazione in quattro scenari.** Il PoC valuta se un **modello di decisione**, cioè un
modello che restituisce la classe scelta con probabilità e confidenza invece di generare testo, può
sostituire o affiancare un **LLM generativo** servito da **Microsoft Foundry** con Structured Outputs
(GPT-5.4 e GPT-5.4 mini) nelle decisioni ricorrenti tra opzioni predefinite. Le soluzioni sono confrontate
su **qualità, latenza e costo**, sugli stessi dati e con la stessa definizione del compito.

Il modello di decisione si sceglie con un flag:

| `DECISION_MODEL` | Modello | Dove gira |
|---|---|---|
| `msdecision` (**default**) | [Microsoft-Decision-1](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/use-foundry-models-microsoft-decision) | deployment su Microsoft Foundry, dentro il tenant Azure |
| `jev` | [Jev](https://docs.typesafe.ai) di TypeSafe AI | API esterna TypeSafe (richiede `TYPESAFE_API_KEY`) |

I due modelli hanno lo stesso formato di domande (`choice`, `score`, `noul`) e lo stesso prezzo
($0,042 per milione di token di input, output gratuito). Il flag è `DECISION_MODEL` in `.env`, la
costante `DEFAULT_DECISION_MODEL` in [`config.py`](src/jev_benchmark/config.py) o `--decision-model`
dalla CLI. I risultati dei due modelli non si mescolano mai, perché hanno nomi di sistema distinti.

| Scenario | Dataset | Decisione |
|---|---|---|
| **S1** · Classificazione delle richieste in ingresso | Banking77 | 1 di 77 intent |
| **S2** · Decisione del passo successivo in un workflow | ABCD | 1 di 30 azioni, data la procedura (SOP) e la conversazione |
| **S3** · Valutazione della qualità di un output generato | HelpSteer2 | voto di helpfulness 0-4 (LLM-as-a-judge) |
| **S4** · Classificazione delle richieste **in italiano** | MASSIVE it-IT | 1 di 60 intent, con istruzioni e opzioni in italiano |
| **S5** · Decisioni di un **distributore gas** (suite `gas`) | sintetico, 138 casi scritti a mano | smistamento PEC di reclamo (5 servizi con regole), triage ticket IT (6), contestazione di una lettura (sì/no) |

500 esempi per scenario in S1-S4; S5 è una prova esplorativa a parte, su casi sintetici e anonimizzati. In più, un **test del bias di posizione**: le opzioni vengono riordinate per
verificare se il modello di decisione tende a scegliere quella in cima alla lista. Un run ripetuto con
l'ordine canonico misura il rumore tra chiamate identiche, così da isolare il vero effetto dell'ordine.

| Sistema | Ruolo |
|---|---|
| `msdecision` / `jev` | il modello di decisione selezionato |
| `msdecision-perm` / `jev-perm` | stesso modello con media su 3 ordini delle opzioni nella stessa richiesta (mitigazione del bias) |
| `gpt-5.4-mini-none` | **alternativa economica** su Foundry: il termine di paragone sul costo |
| `gpt-5.4-none` | riferimento di qualità e latenza |
| `gpt-5.4-medium` | tetto di qualità (reasoning medio) |
| `<sistema>@reversed`, `@shuffled`, `@repeat` | opzioni in ordine inverso o casuale, oppure secondo run in ordine canonico (rumore) |

## Risultati

Report completo, generato automaticamente: [reports/main/report.md](reports/main/report.md).
Interpretazione e raccomandazioni: [docs/04-risultati-e-raccomandazioni.md](docs/04-risultati-e-raccomandazioni.md).
Presentazione del progetto (24 slide, da zero fino alle conclusioni, con un esempio per scenario): [slides/index.html](slides/index.html),
si apre con `poetry run jevbench slides` o con un doppio clic sul file.

> **Stato (30/11/2026): benchmark v2 completo** con Microsoft-Decision-1, 4 scenari × 500 esempi, tutte
> le risposte valide. Costo totale del progetto: $23,0 per 17.054 richieste, di cui $0,55 per le 8.006
> richieste a Decision-1. Jev non è stato misurato perché non c'era una chiave API.

| Scenario | Microsoft-Decision-1 | GPT-5.4 mini · none | GPT-5.4 · none | GPT-5.4 · medium |
|---|---|---|---|---|
| S1 · 77 intent | **89,2%** | 86,0% | 87,6% | 88,4% |
| S2 · 30 azioni con SOP | 77,2% | 57,8% | 79,4% | **82,0%** |
| S3 · voto 0-4 (QWK) | 0,594 | 0,564 | 0,541 | **0,597** |
| S4 · 60 intent in italiano | **87,0%** | 81,8% | 83,4% | 83,6% |
| Latenza p50 | **0,20-0,23 s** | 0,96-1,32 s | 1,07-1,16 s | 1,49-2,95 s |
| Costo / 1.000 richieste | **$0,03-0,06** | $0,45-1,03 | $1,15-3,14 | $2,23-7,08 |

**In sintesi:** per decisioni tra opzioni predefinite, Microsoft-Decision-1 ha una qualità pari o
superiore a GPT-5.4 (tranne che sulle procedure complesse, dove il ragionamento `medium` guadagna
4,8 punti). Costa da 9 a 70 volte meno, risponde 5 volte più velocemente e dà probabilità calibrate,
utili per decidere quando passare all'LLM o a un operatore. Non mostra un bias di posizione
misurabile. Si raccomanda di usarlo come primo stadio, con una cascata verso l'LLM sotto soglia.

**S5, decisioni di un distributore gas** (2/12/2026, 138 casi sintetici in italiano,
[reports/gas/report.md](reports/gas/report.md)): tutti i sistemi tra il 98% e il 100%, senza
differenze significative. Decision-1 risponde in 0,22 s contro 1,1-1,9 s e costa $0,02 ogni 1.000
decisioni contro $0,59-2,90; il suo unico errore è il caso più ambiguo, con probabilità 0,68.

## Setup

Prerequisiti: Python 3.11-3.13 e [Poetry](https://python-poetry.org) 2.x.

```bash
poetry install --with demo,dev   # crea il virtualenv in ./.venv (vedi poetry.toml)
cp .env.example .env             # poi inserisci i segreti
```

| Variabile `.env` | Descrizione |
|---|---|
| `AZURE_OPENAI_ENDPOINT` | endpoint della risorsa Foundry, es. `https://<risorsa>.cognitiveservices.azure.com/` |
| `AZURE_OPENAI_API_KEY` | chiave della risorsa (vale per tutti i deployment, incluso `gpt-5.4-mini`) |
| `AZURE_OPENAI_API_VERSION` | `2025-04-01-preview` (Responses API) |
| `AZURE_OPENAI_DEPLOYMENT` | deployment di default, es. `gpt-5.4` |
| `DECISION_MODEL` | `msdecision` (default) o `jev` |
| `MS_DECISION_ENDPOINT` | endpoint della risorsa Foundry di Microsoft-Decision-1, es. `https://<risorsa>.services.ai.azure.com` (il suffisso `/models` mostrato dal portale viene rimosso) |
| `MS_DECISION_API_KEY` | chiave dalla pagina del deployment |
| `MS_DECISION_DEPLOYMENT` | nome del deployment (colonna *Name* in Foundry, es. `Decision-cc-multimodale`) |
| `MS_DECISION_RPM`, `MS_DECISION_TPM` | quota del deployment (richieste e token al minuto) usata per cadenzare le richieste |
| `TYPESAFE_API_KEY` | opzionale, chiave Jev da [console.typesafe.ai/keys](https://console.typesafe.ai/keys) |
| `JEV_MODEL` | versione pinnata di Jev, es. `jev-1.14.0` |
| `TYPESAFE_BASE_URL` | opzionale, gateway compatibile per Jev (es. OpenRouter `https://openrouter.ai/api`) |

`.env` e `.venv/` sono esclusi da git.

## Uso

**Benchmark completo in un comando** (check → sistemi principali → bias di posizione → report; si
ferma senza spendere nulla se il check fallisce, ed è riprendibile):

```bash
poetry run jevbench benchmark --limit 5         # giro di prova su 5 esempi per scenario (riutilizzati dopo)
poetry run jevbench benchmark                   # run completo
```

Comandi singoli:

```bash
poetry run jevbench tasks                       # elenca gli scenari
poetry run jevbench estimate --ms-capacity 50   # stima token, costi e tempi OFFLINE (nessuna chiamata)
poetry run jevbench check --systems all         # prova Choice + Score per sistema: credenziali, deployment, formati
poetry run jevbench run --systems main          # confronto principale (riprende dagli esempi mancanti)
poetry run jevbench run --systems bias          # varianti di ordine e ripetizione per il bias di posizione
poetry run jevbench run --systems main --decision-model jev   # stesse analisi con Jev
poetry run jevbench run --systems msdecision --tasks intent_routing --limit 20 --concurrency 2
poetry run jevbench report                      # metriche, grafici e reports/main/report.md
poetry run jevbench prepare --tasks gas         # S5: scrive i casi sintetici del distributore gas (offline)
poetry run jevbench run --systems msdecision,gpt-5.4-none,gpt-5.4-medium,gpt-5.4-mini-none --tasks gas --run-id gas
poetry run jevbench report --run-id gas         # report S5 in reports/gas/report.md
poetry run jevbench classify "svegliami domani alle sette" --task intent_routing_it
poetry run streamlit run app/streamlit_app.py   # demo interattiva
poetry run jevbench slides                      # presentazione nel browser (--slide 10 per partire da una slide)
```

### Presentazione

[`slides/index.html`](slides/index.html) è un unico file HTML autonomo: niente build, server o
PowerPoint. Si apre con doppio clic o con `poetry run jevbench slides`. Le slide si adattano a qualsiasi
schermo (canvas 16:9). I font arrivano da Google Fonts; offline si usa il font di sistema.

| Tasto | Azione |
|---|---|
| → / spazio / PagGiù | slide successiva |
| ← / PagSu | slide precedente |
| Home / Fine | prima / ultima slide |
| N | note del relatore |
| F | schermo intero |

L'indirizzo riporta il numero di slide (`index.html#10`), così si può condividere un link a una slide
precisa. Da browser, Stampa → Salva come PDF produce una pagina per slide.

Nella stessa cartella c'è anche la versione PowerPoint:
[`slides/Modello di decisione o LLM generativo.pptx`](<slides/Modello di decisione o LLM generativo.pptx>).

Preset di sistemi, calcolati sul modello di decisione scelto:
- `main`: i cinque sistemi del confronto;
- `bias`: varianti `@reversed`, `@shuffled` e `@repeat` del modello di decisione, `@reversed` e
  `@shuffled` di `gpt-5.4-none`;
- `all`.

Gli scenari si scelgono con `--tasks all` (S1-S4), `gas` (S5), `choice` o un elenco di nomi. S5 si
esegue in un run a parte (`--run-id gas`), così il benchmark principale e il suo report restano invariati. Le varianti di ordine e `-perm`
saltano automaticamente S3, che è una scala ordinale.

**Concorrenza e quote.** La concorrenza è scelta per sistema (3 richieste parallele per
Microsoft-Decision-1, 8 per gli altri; `--concurrency` la forza per tutti). Le richieste a Decision-1
sono **cadenzate lato client** sotto l'85% della quota del deployment (`MS_DECISION_RPM`,
`MS_DECISION_TPM` in `.env`, oggi 250 richieste e 250.000 token al minuto), così il run non accumula
errori 429. Se un 429 capita comunque, viene ritentato rispettando il `retry-after` del server. Non
lanciare due run di Decision-1 in parallelo: la quota è condivisa.

### Demo

La demo Streamlit permette di:

- scegliere il modello di decisione (Microsoft-Decision-1 o Jev), uno scenario e un esempio del
  benchmark (con la risposta attesa), oppure scrivere un input libero;
- vedere affiancate le decisioni del modello di decisione, della sua variante a 3 ordini, di GPT-5.4
  mini e di GPT-5.4, con la distribuzione di probabilità, la latenza, il costo per 1.000 richieste e i
  token;
- **riordinare le opzioni** (canonico, inverso, casuale) per vedere dal vivo il bias di posizione;
- simulare la **cascata** modello di decisione → LLM con una soglia τ regolabile;
- consultare i grafici e le tabelle del benchmark.

## Struttura

```
├── src/jev_benchmark/
│   ├── tasks/          # gli scenari: S1-S4 (dataset pubblici) e S5 (suite `gas`, casi sintetici)
│   ├── systems/        # decision.py (logica comune dei modelli di decisione), msdecision.py
│   │                   # (Microsoft-Decision-1), jev.py (typesafe-sdk), foundry.py (GPT, Responses API)
│   ├── runner.py       # esecuzione asincrona, retry, warm-up, output JSONL riprendibile
│   ├── metrics.py      # qualità + IC, McNemar, calibrazione, latenza, costo, cascata
│   ├── bias.py         # bias di posizione: accuratezza per ordine, coerenza, sovra-selezione
│   ├── estimate.py     # stima offline di token e costi
│   ├── report.py       # report Markdown e grafici (tema chiaro e scuro)
│   └── cli.py          # comando `jevbench`
├── app/streamlit_app.py
├── slides/             # presentazione del progetto: index.html (autonomo) e versione .pptx
├── data/benchmark/     # 4 × 500 esempi campionati + 138 casi sintetici S5 (versionati) + README
├── results/<run_id>/   # predizioni per esempio + manifest (versioni, prezzi, commit)
├── reports/<run_id>/   # report.md, summary.json, figures/
├── docs/               # documentazione (vedi sotto)
└── tests/              # test offline: Jev e Decision-1 con trasporto HTTP simulato
```

## Documentazione

- [00 · Il progetto spiegato dall’inizio (Word)](docs/00-panoramica-del-progetto.docx): panoramica non tecnica, i quattro compiti S1-S4 con un esempio ciascuno, come sono stati testati, risultati e glossario. **Da leggere per primo**
- [01 · Jev di TypeSafe AI: cos'è e come si usa](docs/01-jev-typesafe.md): API, SDK, primitive, confidenza, pattern e limiti
- [01b · Microsoft-Decision-1 su Foundry](docs/01b-microsoft-decision-1.md): endpoint, autenticazione, formato, limiti di capacità, differenze con Jev
- [02 · Integrazione con Microsoft Foundry](docs/02-integrazione-foundry.md): baseline GPT-5.4 e mini, architetture modello di decisione + Foundry, mitigazione del bias
- [03 · Metodologia del benchmark](docs/03-metodologia.md): dataset, parità delle condizioni, metriche, bias di posizione, stima dei costi, limiti
- [04 · Risultati e raccomandazioni](docs/04-risultati-e-raccomandazioni.md): quando usare il modello di decisione, l'LLM o entrambi
- [05 · Architettura del codice](docs/05-architettura-codice.md): strati e moduli, flusso dei dati, ciclo di una richiesta, come estendere il benchmark

## Test

```bash
poetry run pytest          # offline: nessuna chiamata agli endpoint dei modelli
poetry run ruff check src tests app
```

## Licenze dei dati

Banking77 (CC BY 4.0), ABCD (MIT), HelpSteer2 (CC BY 4.0) e MASSIVE (CC BY 4.0): dettagli e citazioni
in [data/README.md](data/README.md).
