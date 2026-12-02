# Risultati del benchmark · run `gas`

> Generato da `jevbench report` il 2026-12-02T15:16:38+00:00 (UTC). Modelli effettivamente serviti: `gpt-5.4-2026-03-05`, `gpt-5.4-mini-2026-03-17`, `microsoft-decision-1`.
> Metodologia, limiti e interpretazione: [docs/03-metodologia.md](../../docs/03-metodologia.md) e [docs/04-risultati-e-raccomandazioni.md](../../docs/04-risultati-e-raccomandazioni.md).

## Sintesi

| Scenario | Sistema | Accuratezza [IC 95%] | Metrica secondaria | Latenza p50 (ms) | Latenza p95 (ms) | Costo / 1.000 richieste |
|---|---|---|---|---|---|---|
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 | 100.0% [100.0–100.0] | macro-F1 1.000 | 262 | 416 | $0.042 |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,599 | 2,177 | $3.17 |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning medium | 100.0% [100.0–100.0] | macro-F1 1.000 | 2,621 | 4,749 | $4.62 |
| S5a · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | 98.0% [94.0–100.0] | macro-F1 0.980 | 1,262 | 1,661 | $0.968 |
| S5b · Triage ticket IT | Microsoft-Decision-1 | 97.9% [93.8–100.0] | macro-F1 0.979 | 208 | 297 | $0.016 |
| S5b · Triage ticket IT | GPT-5.4 · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,367 | 2,565 | $1.60 |
| S5b · Triage ticket IT | GPT-5.4 · reasoning medium | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,395 | 2,490 | $2.26 |
| S5b · Triage ticket IT | GPT-5.4 mini · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 998 | 2,151 | $0.479 |
| S5c · Contestazione lettura | Microsoft-Decision-1 | 100.0% [100.0–100.0] | macro-F1 1.000 | 176 | 245 | $0.00900 |
| S5c · Contestazione lettura | GPT-5.4 · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,200 | 2,725 | $1.10 |
| S5c · Contestazione lettura | GPT-5.4 · reasoning medium | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,584 | 1,976 | $1.81 |
| S5c · Contestazione lettura | GPT-5.4 mini · reasoning none | 100.0% [100.0–100.0] | macro-F1 1.000 | 1,108 | 1,874 | $0.331 |

## Qualità

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/quality-dark.png"><img alt="Accuratezza per scenario" src="figures/quality-light.png"></picture>

### S5a - Smistamento dei reclami PEC di un distributore gas

Dataset: Sintetico: 50 PEC scritte a mano sul modello di un processo reale di un distributore gas (regole semplificate e anonimizzate, nessun dato reale). Opzioni: 5.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 50 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning none | 50 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning medium | 50 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 mini · reasoning none | 50 | 0 | 98.0% | [94.0–100.0] | 0.980 | [0.927–1.000] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 1 | 0 | 1 |

### S5b - Triage dei ticket del service desk IT

Dataset: Sintetico: 48 messaggi scritti a mano sul modello dell'assistente IT interno di una utility (nessun dato reale). Opzioni: 6.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 48 | 0 | 97.9% | [93.8–100.0] | 0.979 | [0.924–1.000] |
| GPT-5.4 · reasoning none | 48 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning medium | 48 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 mini · reasoning none | 48 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 0 | 1 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 0 | 1 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 0 | 1 | 1 |

### S5c - Il reclamo contesta una lettura del contatore?

Dataset: Sintetico: 40 reclami scritti a mano sul modello di un agente reale di gestione dei reclami (nessun dato reale). Opzioni: 2.

| Sistema | n | errori API | Accuratezza | IC 95% | Macro-F1 | IC 95% |
|---|---|---|---|---|---|---|
| Microsoft-Decision-1 | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning none | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 · reasoning medium | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |
| GPT-5.4 mini · reasoning none | 40 | 0 | 100.0% | [100.0–100.0] | 1.000 | [1.000–1.000] |

Test di McNemar esatto (stessi esempi):

| Confronto | Solo Microsoft-Decision-1 corretto | Solo l'altro sistema corretto | p-value |
|---|---|---|---|
| Microsoft-Decision-1 vs GPT-5.4 · reasoning none | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 · reasoning medium | 0 | 0 | 1 |
| Microsoft-Decision-1 vs GPT-5.4 mini · reasoning none | 0 | 0 | 1 |

## Latenza

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/latency-dark.png"><img alt="Distribuzione della latenza" src="figures/latency-light.png"></picture>

| Scenario | Sistema | Media | p50 | p90 | p95 | p99 | Server p50 |
|---|---|---|---|---|---|---|---|
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 | 281 | 262 | 410 | 416 | 422 | – |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning none | 1,797 | 1,599 | 2,024 | 2,177 | 7,152 | – |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning medium | 2,921 | 2,621 | 3,512 | 4,749 | 9,729 | – |
| S5a · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | 1,252 | 1,262 | 1,501 | 1,661 | 2,328 | – |
| S5b · Triage ticket IT | Microsoft-Decision-1 | 217 | 208 | 275 | 297 | 315 | – |
| S5b · Triage ticket IT | GPT-5.4 · reasoning none | 1,457 | 1,367 | 1,908 | 2,565 | 3,237 | – |
| S5b · Triage ticket IT | GPT-5.4 · reasoning medium | 1,610 | 1,395 | 1,942 | 2,490 | 5,313 | – |
| S5b · Triage ticket IT | GPT-5.4 mini · reasoning none | 1,314 | 998 | 1,416 | 2,151 | 7,800 | – |
| S5c · Contestazione lettura | Microsoft-Decision-1 | 187 | 176 | 225 | 245 | 259 | – |
| S5c · Contestazione lettura | GPT-5.4 · reasoning none | 1,572 | 1,200 | 2,282 | 2,725 | 6,730 | – |
| S5c · Contestazione lettura | GPT-5.4 · reasoning medium | 1,588 | 1,584 | 1,858 | 1,976 | 2,207 | – |
| S5c · Contestazione lettura | GPT-5.4 mini · reasoning none | 1,174 | 1,108 | 1,809 | 1,874 | 2,046 | – |

Latenze in millisecondi, misurate lato client sul tentativo andato a buon fine (connessioni già aperte da una richiesta di warm-up). *Server p50* è il tempo di elaborazione dichiarato dal gateway TypeSafe (`x-envoy-upstream-service-time`); Azure non espone un equivalente.

## Costo

| Scenario | Sistema | USD / 1.000 richieste | Token input medi | Input in cache | Token output medi | di cui reasoning | Costo del run |
|---|---|---|---|---|---|---|---|
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 | $0.042 | 997 | 0% | 1 | 0 | $0.00209 |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning none | $3.17 | 1,150 | 2% | 23 | 0 | $0.159 |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning medium | $4.62 | 1,150 | 2% | 120 | 95 | $0.231 |
| S5a · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | $0.968 | 1,150 | 0% | 24 | 0 | $0.048 |
| S5b · Triage ticket IT | Microsoft-Decision-1 | $0.016 | 387 | 0% | 1 | 0 | $0.00078 |
| S5b · Triage ticket IT | GPT-5.4 · reasoning none | $1.60 | 506 | 0% | 22 | 0 | $0.077 |
| S5b · Triage ticket IT | GPT-5.4 · reasoning medium | $2.26 | 506 | 0% | 66 | 42 | $0.109 |
| S5b · Triage ticket IT | GPT-5.4 mini · reasoning none | $0.479 | 506 | 0% | 22 | 0 | $0.023 |
| S5c · Contestazione lettura | Microsoft-Decision-1 | $0.00900 | 214 | 0% | 1 | 0 | $0.00036 |
| S5c · Contestazione lettura | GPT-5.4 · reasoning none | $1.10 | 312 | 0% | 22 | 0 | $0.044 |
| S5c · Contestazione lettura | GPT-5.4 · reasoning medium | $1.81 | 312 | 0% | 69 | 45 | $0.072 |
| S5c · Contestazione lettura | GPT-5.4 mini · reasoning none | $0.331 | 312 | 0% | 22 | 0 | $0.013 |

Prezzi applicati: Microsoft-Decision-1 0.042 $/M token input, output gratuito ([fonte](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-microsoft-decision-1-in-microsoft-foundry-for-decision-and-classific/4562742)); Jev 0.042 $/M token input, output gratuito ([fonte](https://docs.typesafe.ai/models.md)); GPT-5.4 2.5 $/M input, 0.25 $/M input in cache, 15.0 $/M output ([fonte](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-gpt-5-4-in-microsoft-foundry/4499785)); GPT-5.4 mini 0.75 $/M input, 0.075 $/M in cache, 4.5 $/M output ([fonte](https://www.azurespeed.com/AzureAiModelPricing/Models/openai-gpt-5-4-mini)). I token dei modelli di decisione e di GPT-5.4 sono contati da tokenizer diversi.

## Calibrazione e confidenza

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/calibration-dark.png"><img alt="Calibrazione" src="figures/calibration-light.png"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/selective-dark.png"><img alt="Accuratezza vs copertura" src="figures/selective-light.png"></picture>

| Scenario | Sistema | ECE ↓ | Brier ↓ | AUROC giusto/sbagliato ↑ | Risposte con p ≥ 0,99 |
|---|---|---|---|---|---|
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 | 0.022 | 0.002 | – | 60% |
| S5a · Smistamento PEC reclami | GPT-5.4 · reasoning none | 0.000 | 0.000 | – | 100% |
| S5a · Smistamento PEC reclami | GPT-5.4 mini · reasoning none | 0.073 | 0.050 | 0.918 | 72% |
| S5b · Triage ticket IT | Microsoft-Decision-1 | 0.029 | 0.014 | 0.979 | 88% |
| S5b · Triage ticket IT | GPT-5.4 · reasoning none | 0.000 | 0.000 | – | 100% |
| S5b · Triage ticket IT | GPT-5.4 mini · reasoning none | 0.001 | 0.000 | – | 98% |
| S5c · Contestazione lettura | Microsoft-Decision-1 | 0.000 | 0.000 | – | 100% |
| S5c · Contestazione lettura | GPT-5.4 · reasoning none | 0.000 | 0.000 | – | 100% |
| S5c · Contestazione lettura | GPT-5.4 mini · reasoning none | 0.000 | 0.000 | – | 100% |

La probabilità usata è quella assegnata alla risposta scelta: per i modelli di decisione la `probabilities[choice]`, per GPT-5.4 senza reasoning la probabilità della sequenza di token della label (logprobs). Con reasoning attivo l'API non restituisce logprobs.

## Combinazione: cascata Microsoft-Decision-1 → LLM

<picture><source media="(prefers-color-scheme: dark)" srcset="figures/tradeoff-dark.png"><img alt="Accuratezza vs costo" src="figures/tradeoff-light.png"></picture>

Microsoft-Decision-1 risponde a tutte le richieste; quelle con probabilità (scenari Choice) o confidenza (S3) sotto la soglia τ vengono inoltrate all'LLM. Per la variante *media su 3 ordini* viene inoltrata anche ogni richiesta su cui i tre ordini delle opzioni non concordano. Il punto operativo è la soglia più bassa che raggiunge l'accuratezza dell'LLM da solo (o -2 punti), scelta con *2-fold cross-fitting* (si sceglie τ su metà degli esempi e si misura sull'altra metà).

| Scenario | Cascata | Obiettivo | τ (fold 1, 2) | Inoltrate all'LLM | Accuratezza | USD / 1.000 richieste | Latenza media ms |
|---|---|---|---|---|---|---|---|
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $3.17) | 281 (LLM 1,797) |
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $3.17) | 281 (LLM 1,797) |
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $4.62) | 281 (LLM 2,921) |
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.042 (LLM $4.62) | 281 (LLM 2,921) |
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 98.0%) | $0.042 (LLM $0.968) | 281 (LLM 1,252) |
| S5a · Smistamento PEC reclami | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 98.0%) | $0.042 (LLM $0.968) | 281 (LLM 1,252) |
| S5b · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $1.60) | 217 (LLM 1,457) |
| S5b · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $1.60) | 217 (LLM 1,457) |
| S5b · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $2.26) | 217 (LLM 1,610) |
| S5b · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $2.26) | 217 (LLM 1,610) |
| S5b · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $0.479) | 217 (LLM 1,314) |
| S5b · Triage ticket IT | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.893, 0.000 | 0% | 97.9% (LLM 100.0%) | $0.016 (LLM $0.479) | 217 (LLM 1,314) |
| S5c · Contestazione lettura | Microsoft-Decision-1 → GPT-5.4 · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00900 (LLM $1.10) | 187 (LLM 1,572) |
| S5c · Contestazione lettura | Microsoft-Decision-1 → GPT-5.4 · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00900 (LLM $1.10) | 187 (LLM 1,572) |
| S5c · Contestazione lettura | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00900 (LLM $1.81) | 187 (LLM 1,588) |
| S5c · Contestazione lettura | Microsoft-Decision-1 → GPT-5.4 · reasoning medium | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00900 (LLM $1.81) | 187 (LLM 1,588) |
| S5c · Contestazione lettura | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | parità con LLM | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00900 (LLM $0.331) | 187 (LLM 1,174) |
| S5c · Contestazione lettura | Microsoft-Decision-1 → GPT-5.4 mini · reasoning none | LLM - 2 punti | 0.000, 0.000 | 0% | 100.0% (LLM 100.0%) | $0.00900 (LLM $0.331) | 187 (LLM 1,174) |

